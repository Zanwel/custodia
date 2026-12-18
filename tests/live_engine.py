"""Condiciones de las pruebas opcionales. Una muestra libre no reserva el motor."""

import http.client
import re
from contextlib import ExitStack, contextmanager
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

from core import common, legacy, providers

LIMIT = 512 * 1024
ACTIVE = "llamacpp:requests_processing"
QUEUED = "llamacpp:requests_deferred"
LABEL = r'[a-zA-Z_]\w*\s*=\s*"(?:[^"\\]|\\["\\n])*"'
LABELS = rf'\{{(?:\s*{LABEL}(?:\s*,\s*{LABEL})*(?:\s*,)?)?\s*\}}'
SAMPLE = re.compile(
    rf'(?:{LABELS})?\s+([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(?:\s+-?\d+)?', re.ASCII
)


class Unavailable(common.Fault):
    """La prueba no puede reservar otro turno."""


@contextmanager
def reservation(*, previous=True):
    """Conservar todos los bloqueos del entorno hasta cerrar la prueba."""
    with ExitStack() as locks:
        try:
            common.DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
            locks.enter_context(common.lock(common.DATA / "server.lock"))
            locks.enter_context(common.lock(common.ROOT, False))
            if previous:
                for repo in legacy.find(common.ROOT):
                    locks.enter_context(common.lock(repo / ".watch/lock", False))
        except (common.Occupied, OSError) as exc:
            raise Unavailable("Bloqueo local no disponible. Comprueba el panel y los supervisores.") from exc
        yield


def occupancy(text):
    """True si hay trabajo, False con ceros explícitos y None si falta evidencia."""
    active = invalid = False
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith((ACTIVE, QUEUED)):
            continue
        name = ACTIVE if line.startswith(ACTIVE) else QUEUED
        rest = line[len(name):]
        if re.match(r"[a-zA-Z0-9_:]", rest):
            continue  # Otra métrica con el mismo prefijo.
        sample = SAMPLE.fullmatch(rest)
        if not sample:
            invalid = True
            continue
        try:
            value = Decimal(sample[1])
            if value < 0 or value != value.to_integral_value():
                invalid = True
            elif value > 0:
                return True
            elif name == ACTIVE:
                active = True
        except InvalidOperation:
            invalid = True
    return False if active and not invalid else None


def valid_framing(response):
    """Una longitud ambigua podría ocultar la cola tras un cero de actividad."""
    headers = response.headers
    lengths = headers.get_all("Content-Length", [])
    encodings = headers.get_all("Transfer-Encoding", [])
    if headers.defects or (lengths and encodings):
        return False
    if encodings:
        return len(encodings) == 1 and encodings[0].lower() == "chunked" and response.chunked
    if lengths:
        return (len(lengths) == 1 and re.fullmatch(r"[0-9]+", lengths[0].strip()) is not None
                and response.length is not None and response.length <= LIMIT)
    return response.will_close


def read_chunks(stream):
    """Exigir el final completo. HTTPResponse.read admite un cero cortado antes del CRLF."""
    data = bytearray()
    overhead = 0
    while True:
        line = stream.readline(128)
        overhead += len(line) + 2
        if overhead > LIMIT or not re.fullmatch(rb"[0-9a-fA-F]+\r\n", line):
            return None
        size = int(line, 16)
        if size > LIMIT - len(data):
            return None
        chunk = stream.read(size)
        if len(chunk) != size or stream.read(2) != b"\r\n":
            return None
        if not size:
            return bytes(data)
        data.extend(chunk)


def busy(endpoint):
    local = providers.local_url(endpoint)
    if not local:
        return None
    conn = http.client.HTTPConnection("127.0.0.1", urlparse(local).port, timeout=0.8)
    try:
        conn.request("GET", "/metrics")
        with conn.getresponse() as response:
            if response.status != 200 or not valid_framing(response):
                return None
            body = read_chunks(response.fp) if response.chunked else response.read(LIMIT + 1)
            if body is None or len(body) > LIMIT or response.length not in (0, None):
                return None
            return occupancy(body.decode("utf-8"))
    except (OSError, http.client.HTTPException, ValueError):
        return None
    finally:
        conn.close()


def available(conf):
    if not providers.local_url(conf["endpoint"]):
        raise Unavailable("El motor configurado no es local.")
    try:
        status = common.health(conf)
    except (KeyError, IndexError, TypeError, ValueError, AttributeError, OSError, OverflowError,
            RecursionError, common.Fault):
        status = {"ok": False}
    if not status["ok"]:
        raise Unavailable("El motor local no está disponible o no admite el modelo y la ventana configurados.")
    occupied = busy(conf["endpoint"])
    if occupied is None:
        raise Unavailable("Ocupación desconocida. Comprueba las métricas de actividad del motor.")
    if occupied:
        raise Unavailable("Motor ocupado. Espera a que termine el trabajo pendiente.")
    return status
