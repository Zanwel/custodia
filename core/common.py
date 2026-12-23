"""Contratos comunes. Cada instancia administra exclusivamente una carpeta de trabajo."""

import contextlib
import fcntl
import http.client
import json
import os
import re
import selectors
import shutil
import stat
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("CUSTODIA_ROOT", BASE.parent)).expanduser().resolve()
DATA = Path(os.environ.get("CUSTODIA_DATA", BASE / ".local")).expanduser().resolve()
PROFILE = Path.home() / ".config/opencode/opencode.json"
WINDOW_RANGE = (8192, 2000000)
VERSION = "3.3.1"


class Fault(Exception):
    """Incidencia recuperable que se puede mostrar en el panel."""


class Occupied(Fault):
    """Otro proceso mantiene el bloqueo exclusivo."""


def now():
    return round(time.time() * 1000)


def save(file, obj):
    file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=file.parent, delete=False) as out:
        json.dump(obj, out, ensure_ascii=False, indent=2)
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, file)
    parent = os.open(file.parent, os.O_RDONLY)
    try:
        os.fsync(parent)
    finally:
        os.close(parent)


def read(file, fallback=None):
    if not file.is_file():
        return fallback
    return json.loads(file.read_text())


def flag(value, default):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if value in ("1", "true", "on"):
        return True
    if value in ("0", "false", "off", ""):
        return False
    raise Fault("Valor de opción no válido.")


def token_count(value, low, high):
    if isinstance(value, str) and value.isdecimal():
        value = int(value)
    if type(value) is int and low <= value <= high:
        return value
    return None


POLICY = ("parallel", "after_block", "escalate", "reasoning_policy")
ESCALATE = ("", "claude", "codex")


def validate(data):
    from .providers import EFFORTS, local_url

    model = str(data.get("model", "")).strip()
    if not re.fullmatch(r"[a-zA-Z0-9._-]+(?:/[a-zA-Z0-9._:@-]+)+", model):
        raise Fault("Usa proveedor/modelo.")
    url = local_url(str(data.get("endpoint", "")).rstrip("/"))
    if not url:
        raise Fault("Se requiere un servidor local: http://127.0.0.1:puerto/v1.")
    size = token_count(data.get("window"), *WINDOW_RANGE)
    if size is None:
        raise Fault("Ventana fuera del intervalo 8.192–2.000.000.")
    # Las configuraciones antiguas solo guardaban la ventana.
    raw = data.get("output")
    output = token_count(min(32768, size // 4) if raw in (None, "") else raw, 1, size - 1)
    if output is None:
        raise Fault("La salida máxima debe ser positiva e inferior a la ventana de contexto.")
    parallel = token_count(data.get("parallel", 1), 1, 4)
    if parallel is None:
        raise Fault("Proyectos locales simultáneos: entre 1 y 4.")
    after = data.get("after_block", "next")
    if after not in ("next", "stop"):
        raise Fault("Política de cola no válida.")
    escalate = data.get("escalate", "") or ""
    if escalate not in ESCALATE:
        raise Fault("Supervisor de escalado no válido.")
    policy = data.get("reasoning_policy", "configured")
    if policy not in ("configured", "adaptive"):
        raise Fault("Política de razonamiento no válida.")
    effort = data.get("reasoning_effort", "auto")
    if effort != "auto" and effort not in EFFORTS:
        raise Fault("Nivel de razonamiento no válido.")
    # OpenCode compacta antes de agotar la ventana. El relevo es la red de seguridad.
    return dict(
        model=model,
        endpoint=url,
        window=size,
        output=output,
        reasoning_policy=policy,
        reasoning_effort=effort,
        rotate=size * 90 // 100,
        vision=flag(data.get("vision"), False),
        parallel=parallel,
        after_block=after,
        escalate=escalate,
        auto=flag(data.get("auto"), False),
    )


DEFAULT = validate(
    dict(model="ninfer/qwen4-35b-a3b", endpoint="http://127.0.0.1:18080/v1", window=262144, output=32768)
)


def detected():
    """Modelo predeterminado del perfil de OpenCode, con la ventana que anuncia el servidor."""
    from .providers import discover

    found = discover(probe=False)
    pick = next((c for c in found if c.get("default")), found[0] if found else None)
    if not pick:
        return dict(DEFAULT)
    from .providers import models

    served = next(
        (m for m in models(pick["endpoint"], 1.2) or [] if m["id"] == pick["model"].split("/", 1)[1]), None
    )
    window = (served or {}).get("context") or pick.get("window") or (
        DEFAULT["window"] if pick["model"] == DEFAULT["model"] else 200000
    )
    return dict(
        model=pick["model"],
        endpoint=pick["endpoint"],
        window=window,
        output=pick.get("output"),
        reasoning_levels=pick.get("reasoning_levels", []),
        vision=pick.get("vision") or (served or {}).get("vision", False),
        source="servidor" if served and served.get("context") else "perfil de OpenCode",
    )


def configured(data, *, loading=False):
    """Resuelve el modelo antes de aplicar sus opciones, incluso con el formulario automático."""
    from .providers import profile_levels

    auto = flag(data.get("auto"), "model" not in data)
    effort = data.get("reasoning_effort", "auto")
    if auto:
        found = detected()
        if loading and any(data.get(k, found[k]) != found[k] for k in ("model", "endpoint")):
            effort = "auto"
        policy = {k: data[k] for k in POLICY if k in data}
        conf = validate(dict(found, **policy, auto=True, reasoning_effort=effort))
        conf["source"] = found.get("source", "perfil de OpenCode")
        levels = found.get("reasoning_levels", [])
    else:
        conf = validate(dict(data, auto=False))
        conf["source"] = "personalizada"
        levels = profile_levels(conf["model"], conf["endpoint"])
    if levels and effort != "auto" and effort not in levels:
        if not loading and conf["reasoning_policy"] != "adaptive":
            raise Fault("El perfil de este modelo no ofrece ese nivel de razonamiento.")
        conf["reasoning_effort"] = "auto"
    conf["reasoning_levels"] = levels
    return conf


def settings():
    """Configuración efectiva. En modo automático se recalcula del perfil y del servidor."""
    stored = read(DATA / "motor.json", {}) if (DATA / "motor.json").exists() else {}
    stored = stored if isinstance(stored, dict) else {}
    try:
        return configured(stored, loading=True)
    except (ValueError, TypeError, KeyError, AttributeError, OSError, Fault):
        policy = {k: stored[k] for k in POLICY if k in stored and k != "reasoning_policy"}
        conf = dict(DEFAULT, **validate(dict(DEFAULT, **policy)))
        conf["source"] = "predeterminada"
        return conf


def context7_secret():
    """Cabeceras de Context7 del entorno o del perfil personal. Solo viven en memoria."""
    key = os.environ.get("CONTEXT7_API_KEY")
    if key:
        return {"CONTEXT7_API_KEY": key}
    try:
        headers = read(PROFILE, {})["mcp"]["servers"]["context7"].get("headers") or {}
        items = headers.items()
    except (ValueError, TypeError, KeyError, AttributeError, OSError):
        return {}
    out = {}
    for k, v in items:
        if not isinstance(k, str) or not isinstance(v, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", k):
            continue
        ref = re.fullmatch(r"\{env:([A-Za-z_][A-Za-z0-9_]*)\}", v)
        if ref:
            v = os.environ.get(ref[1], "")
        if v and not re.search(r"[\r\n]", v):
            out[k] = v
    return out


def health(conf):
    start = time.monotonic()
    conn = http.client.HTTPConnection("127.0.0.1", urlparse(conf["endpoint"]).port, timeout=1.8)
    try:
        conn.request("GET", "/v1/models")
        response = conn.getresponse()
        if response.status != 200:
            raise Fault("HTTP " + str(response.status))
        entries = json.loads(response.read(1048576))["data"]
        model = next((m for m in entries if m.get("id") == conf["model"].split("/", 1)[1]), None)
        if not model:
            raise Fault("El modelo configurado no figura en /models")
        limit = model.get("context_length") or model.get("context_window")
        if limit and int(limit) < conf["window"]:
            raise Fault(f"El servidor admite {limit} tokens. Ajusta la ventana.")
        return dict(ok=True, ms=round(1000 * (time.monotonic() - start)), checked=now(), detail="Conectado")
    except (
        Fault,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OSError,
        http.client.HTTPException,
    ) as e:
        return dict(
            ok=False,
            checked=now(),
            detail=str(e) if isinstance(e, Fault) else "Sin conexión con el motor local",
        )
    finally:
        conn.close()


@contextlib.contextmanager
def lock(path, create=True, *, shared=False):
    mode = os.O_RDWR | os.O_CREAT if create else os.O_RDONLY
    fd = os.open(path, mode | os.O_NOFOLLOW, 0o600)
    try:
        try:
            operation = fcntl.LOCK_SH if shared else fcntl.LOCK_EX
            fcntl.flock(fd, operation | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Occupied("El recurso ya está en uso")
        yield
    finally:
        os.close(fd)


def _git_command(args):
    # Sin credenciales, reglas globales ni ganchos del anfitrión.
    env = dict(
        PATH="/usr/bin:/bin",
        LANG="C.UTF-8",
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL="/dev/null",
        GIT_TERMINAL_PROMPT="0",
        GIT_ALLOW_PROTOCOL="file",
    )
    command = [
        "git",
        "-c", "core.hooksPath=/dev/null",
        "-c", "user.name=Custodia",
        "-c", "user.email=custodia@localhost",
        "-c", "commit.gpgsign=false",
        *args,
    ]
    return command, env


def git(folder, *args, timeout=90, raw=False):
    command, env = _git_command(args)
    cp = subprocess.run(command, cwd=folder, env=env, capture_output=True, timeout=timeout)
    if cp.returncode:
        raise Fault(cp.stderr.decode(errors="replace")[-350:] or "Git falló")
    return cp.stdout if raw else cp.stdout.decode(errors="replace").strip()


def git_read_limited(folder, *args, deadline, limit, stop, stdin=subprocess.DEVNULL):
    """Lee una consulta de Git con un plazo absoluto y un máximo de bytes."""
    command, env = _git_command(args)
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="")
    error = "Consulta de Git incompleta"

    def wait_time():
        remaining = deadline - time.monotonic()
        if stop.is_set() or remaining <= 0:
            raise Fault(error)
        return min(remaining, 0.1)

    wait_time()
    with subprocess.Popen(command, cwd=folder, env=env, stdin=stdin,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        try:
            output = bytearray()
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                while True:
                    if not selector.select(wait_time()):
                        continue
                    chunk = os.read(process.stdout.fileno(), min(65536, limit - len(output) + 1))
                    if not chunk:
                        break
                    output.extend(chunk)
                    if len(output) > limit:
                        raise Fault(error)
            while process.poll() is None:
                try:
                    process.wait(wait_time())
                except subprocess.TimeoutExpired:
                    continue
            wait_time()
            if process.returncode:
                raise Fault(error)
            return bytes(output)
        finally:
            if process.poll() is None:
                process.kill()


AGENTS = ("claude", "codex", "opencode")


def places(name, home):
    """Carpetas de usuario donde buscar un agente o Node cuando no están en el PATH del servicio."""
    nvm = [
        p for p in (home / ".nvm/versions/node").glob("v*")
        # Una versión enlazada podría llevar a cualquier carpeta, y el aislamiento la montaría entera.
        if re.fullmatch(r"v\d+(\.\d+)*", p.name) and not p.is_symlink()
    ]
    nvm.sort(key=lambda p: [int(n) for n in p.name[1:].split(".")], reverse=True)
    own = [home / ".local/bin", home / ".opencode/bin", home / ".npm-global/bin"] if name in AGENTS else []
    return own + [p / "bin" for p in nvm]


def private(path):
    """Recorre la ruta y sus enlaces: solo el usuario, su grupo principal o root pueden cambiar algún tramo."""
    def allowed(info, sticky=False):
        # En una carpeta con el bit adhesivo, como /tmp, nadie puede sustituir lo que es de otro.
        shared = info.st_mode & 0o002 or (info.st_mode & 0o020 and info.st_gid != os.getgid())
        return info.st_uid in (0, os.getuid()) and (not shared or sticky and info.st_mode & stat.S_ISVTX)

    here, rest, links = Path("/"), list(reversed(path.absolute().parts[1:])), 0
    while rest:
        name = rest.pop()
        if name == "..":
            here = here.parent
            continue
        # La carpeta que contiene el ejecutable, o un enlace hacia él, no admite la excepción.
        item, info = here / name, (here / name).lstat()
        if not allowed(here.stat(), sticky=bool(rest)):
            return False
        if stat.S_ISLNK(info.st_mode):
            links += 1
            target = Path(os.readlink(item))
            if info.st_uid not in (0, os.getuid()) or links > 40:
                return False
            here = Path("/") if target.is_absolute() else here
            rest += reversed([x for x in target.parts if x != "/"])
        else:
            here = item
    return allowed(here.stat())


def trusted(path):
    try:
        real = path.resolve(strict=True)
        return real.is_file() and os.access(real, os.X_OK) and private(path)
    except (OSError, RuntimeError):
        return False


def tool(name, home=None):
    """Ruta de un ejecutable. El servicio puede tener un PATH más corto que la terminal del usuario."""
    if found := shutil.which(name):
        return found
    if name != "node" and name not in AGENTS:
        return None
    for folder in places(name, home or Path.home()):
        path = folder / name
        # El aislamiento monta la carpeta que contiene bin/node: debe ser la de esa versión y ninguna más amplia.
        if trusted(path) and (name != "node" or path.resolve().parents[1] == folder.parent.resolve()):
            return str(path)
    return None


def dependencies():
    return {name: bool(tool(name)) for name in ("opencode", "bwrap", "git", "python3", "node", "claude", "codex")}
