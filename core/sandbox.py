"""Un proceso en espacio de nombres propio, una sola pasarela de inferencia local.

La red del agente es privada. Salen por /relay la inferencia, el proxy público y Context7.
"""

import contextlib
import http.client
import http.server
import json
import os
import re
import selectors
import shutil
import signal
import socket
import socketserver
import stat
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

from . import net, reasoning
from .common import BASE, Fault, context7_secret, save, tool
from .stream import check_report, clean, command_exit, failure_list, last_line, parse, review_evidence
from .telemetry import KINDS, Speed, Stream, valid_metric

COMPACTIONS = 4
# Campos opcionales de llama.cpp y NInfer. Un servidor que no los admita recibe la petición sin ellos.
PROGRESS_FIELDS = ("timings_per_token", "return_progress")
# Una sesión más larga se releva con notas: evita horas de trabajo estéril dentro de una misma sesión.
SESSION_CAP = 2 * 3600
WAIT_CAP = 4 * 3600  # espera máxima de un trabajo en segundo plano de OpenCode
CHECK_IDLE = 900  # una comprobación sin salida ni CPU
CHECK_SILENCE = 3600  # una comprobación sin salida nueva
CHECK_CAP = 8 * 3600  # duración total de una comprobación
CAPTURES = "/tmp/custodia-capturas"  # capturas de diagnóstico de cada ejecución, dentro del aislamiento
X11 = BASE / ".local/x11"
DISPLAY = """
mkdir -m 1777 /tmp/.X11-unix
export DISPLAY=:112 XAUTHORITY=/tmp/auth
touch "$XAUTHORITY"
xauth add "$DISPLAY" . "$(mcookie)"
export LD_LIBRARY_PATH=/x11/lib/x86_64-linux-gnu:/usr/lib/wsl/lib
/x11/bin/Xvfb "$DISPLAY" -auth "$XAUTHORITY" -nolisten tcp -screen 0 1920x1080x24 -noreset >/tmp/display.log 2>&1 &
for attempt in $(seq 100); do
    test -S /tmp/.X11-unix/X112 && break
    kill -0 $! || { cat /tmp/display.log; exit 1; }
    sleep .05
done
test -S /tmp/.X11-unix/X112
if [ -c /dev/dxg ]; then export GALLIUM_DRIVER=d3d12; fi
exec "$@"
"""


def display_ready():
    return (X11 / "usr/bin/Xvfb").is_file() and (X11 / "usr/bin/xkbcomp").is_file()


class Tunnel(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True

    def __init__(self, *args):
        self.one = threading.Lock()
        self.mu = threading.Lock()
        self.closing = False
        self.rejects = False
        self.peers = set()
        super().__init__(*args)

    @contextlib.contextmanager
    def track(self, peer):
        with self.mu:
            if self.closing or (self.stop and self.stop.is_set()):
                raise ConnectionAbortedError()
            self.peers.add(peer)
        try:
            yield
        finally:
            with self.mu:
                self.peers.discard(peer)

    def plain(self, found=None):
        """Recuerda si el servidor rechaza los campos opcionales, hasta que cambie el motor."""
        if found:
            self.rejects = True
            if self.meter:
                self.meter.plain = self.period
        return self.rejects or bool(self.meter and self.meter.plain == self.period)

    def interrupt(self):
        # Cerrar el cliente de OpenCode no interrumpe por sí solo un prefill sin respuesta.
        with self.mu:
            self.closing = True
            for peer in self.peers:
                with contextlib.suppress(OSError):
                    peer.shutdown(socket.SHUT_RDWR)

    def service_actions(self):
        if self.stop and self.stop.is_set() and not self.closing:
            self.interrupt()


class Gateway(http.server.BaseHTTPRequestHandler):
    def handle(self):
        self.request.settimeout(45)
        # Turno único: la compactación en segundo plano espera a la petición en curso.
        if not self.server.one.acquire(timeout=900):
            return
        try:
            with self.server.track(self.request):
                super().handle()
        except ConnectionError:
            self.close_connection = True
        finally:
            self.server.one.release()

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != "/v1/models":
            return self.send_error(403)
        self.forward(None)

    def do_POST(self):
        if self.path != "/v1/chat/completions" or self.headers.get("Transfer-Encoding"):
            return self.send_error(403)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 64 * 1024 * 1024:
                return self.send_error(413)
            data = self.rfile.read(n)
            body = json.loads(data)
            if body.get("model") != self.server.model:
                return self.send_error(403)
            if self.server.effort != "auto":
                body["reasoning_effort"] = self.server.effort
                data = json.dumps(body, ensure_ascii=False).encode()
            # El servidor puede adjuntar los tiempos y el progreso de esta petición mientras trabaja.
            extra = {k: True for k in PROGRESS_FIELDS if k not in body}
            richer = None
            if extra and body.get("stream") is True and self.server.plain() is not True:
                richer = json.dumps(dict(body, **extra), ensure_ascii=False).encode()
        except (ValueError, TypeError, AttributeError):
            return self.send_error(400)
        self.forward(data, reasoning.agent_request(body), richer)

    @contextlib.contextmanager
    def reply(self, data):
        """Una petición al motor. El socket queda registrado para poder interrumpirla."""
        conn = http.client.HTTPConnection("127.0.0.1", self.server.port, timeout=3)
        try:
            conn.connect()
            conn.sock.settimeout(890)
            # HTTPConnection puede soltar el socket al recibir Connection: close.
            with self.server.track(conn.sock):
                conn.request(self.command, self.path, body=data, headers={"Content-Type": "application/json"})
                with conn.getresponse() as response:
                    yield response
        finally:
            conn.close()

    @contextlib.contextmanager
    def answer(self, data, richer):
        """Prueba con los campos opcionales y repite sin ellos si el servidor rechaza la petición."""
        if richer:
            with self.reply(richer) as response:
                if response.status not in (400, 422):
                    yield response
                    return
                response.read(65536)
        with self.reply(data) as response:
            if richer and response.status == 200:
                self.server.plain(True)
            yield response

    def forward(self, data, interactive=False, richer=None):
        meter = self.server.meter
        activity = self.server.activity
        trace = activity.reasoning
        if trace and data is not None and not interactive:
            trace.auxiliary = True
        reading = reasoning.Request(trace) if interactive and trace else None
        measure = bool(data is not None and activity.turn and activity.turn.enabled)
        probe = (Stream(meter, activity.observe, self.server.period, reading, measure=measure, progress=activity.progress,
                        writing=activity.speed.generating)
                 if data is not None else None)
        if probe and meter:
            meter.begin(probe.period, probe)
        activity.request(measure, reading=probe is not None)
        try:
            with self.answer(data, richer) as response:
                error_body = bytearray()
                check_error = self.server.check_effort and data is not None and response.status in (400, 422)
                if reading and (response.status != 200 or response.headers.get_content_type() != "text/event-stream"):
                    reading.invalid = True
                self.send_response(response.status)
                self.send_header("Content-Type", response.getheader("Content-Type", "application/json"))
                self.send_header("Connection", "close")
                self.end_headers()
                while buf := response.read1(65536):
                    self.server.activity.byte()
                    if check_error and len(error_body) < 65536:
                        error_body.extend(buf[:65536 - len(error_body)])
                    if probe and (probe.feed(buf) or probe.output_limit()):
                        self.server.interrupt()
                        return
                    self.wfile.write(buf)
                if probe and response.length in (None, 0) and probe.output_limit(end=True):
                    self.server.interrupt()
                    return
                if check_error and reasoning.rejected_parameter(response.status, error_body):
                    self.server.activity.rejected_effort = True
        except (OSError, http.client.HTTPException):
            self.close_connection = True
        finally:
            interval = probe.measured_interval() if measure else None
            activity.done()
            if reading:
                reading.close()
            if probe:
                stats = probe.stats()
                if meter:
                    meter.end(stats, probe.period, probe)
                activity.count(stats, interval)


class Activity:
    """Señales de vida de una sesión para el vigilante y la telemetría."""

    def __init__(self, period=None, turn=None):
        self.period = period
        self.turn = turn
        self.reasoning = None
        self.rejected_effort = False
        self.mu = threading.Lock()
        self.flight = 0
        self.since = 0.0
        self.last_byte = 0.0
        self.last_request = time.monotonic()
        self.tokens_in = 0
        self.tokens_out = 0
        self.requests = 0
        self.measured = 0
        self.state = "arrancando"
        self.speed = Speed()
        self.reported = False  # la petición abierta ya dio una medición
        self.generating = 0
        self.processing = 0
        self.cached = 0
        self.speeds = {}

    def request(self, measure=False, reading=True):
        with self.mu:
            self.flight += 1
            self.since = time.monotonic()
            self.last_request = self.since
            self.reported = False
            if reading:
                self.speed.begin()
            if measure and not self.turn.sealed:
                self.turn.pending += 1

    def byte(self):
        self.last_byte = time.monotonic()

    def done(self):
        with self.mu:
            self.flight = max(0, self.flight - 1)
            self.last_request = time.monotonic()
            self.speed.finish({})

    def progress(self, data):
        with self.mu:
            self.speed.progress(data)
            self.reported = True

    def observe(self, timings):
        """Solo datos de la petición de esta sesión, nunca los contadores globales del motor."""
        with self.mu:
            self.speed.observe(timings)
            self.reported = True
            if valid_metric(timings.get("predicted_n")):
                self.generating = timings["predicted_n"]
            if valid_metric(timings.get("prompt_n")):
                self.processing = timings["prompt_n"]

    def telemetry(self):
        with self.mu:
            speed = self.speed.read()
            if speed["phase"] or any(speed[k] is not None for k in KINDS):
                speed["streaming"] = bool(self.flight and self.reported)
            else:
                speed = None
            return dict(speed=speed, reasoning_stats=self.reasoning.summary() if self.reasoning else None,
                        tokens_out=self.tokens_out + self.generating,
                        tokens_in=self.tokens_in + self.processing, requests=self.requests)

    def add_totals(self, stats):
        """Acumula las peticiones cerradas en la vista del proyecto o al cerrar la sesión."""
        if self.reasoning:
            totals = stats.setdefault("reasoning", {})
            for key, value in self.reasoning.summary().items():
                totals[key] = totals.get(key, 0) + value
        with self.mu:
            if not self.requests:
                return
            totals = stats.setdefault("inference", {})
            totals["requests"] = totals.get("requests", 0) + self.requests
            totals["cached"] = totals.get("cached", 0) + self.cached
            for kind, rates in self.speeds.items():
                saved = totals.setdefault(kind, dict(count=0, total=0, peak=0))
                saved["count"] += rates["count"]
                saved["total"] += rates["total"]
                saved["peak"] = max(saved["peak"], rates["peak"])
                if rates["ms"]:
                    saved["tokens"] = saved.get("tokens", 0) + rates["tokens"]
                    saved["ms"] = saved.get("ms", 0) + round(rates["ms"])

    @contextlib.contextmanager
    def measure_agent(self):
        with self.turn.measure("agent"):
            try:
                yield
            finally:
                with self.mu:
                    self.turn.sealed = True

    def measurement(self, end):
        with self.mu:
            return self.turn.close(end)

    def count(self, stats, interval=None):
        with self.mu:
            if interval is not None and not self.turn.sealed:
                self.turn.complete_request(stats, interval)
            self.speed.finish(stats)
            self.generating = self.processing = 0
            self.requests += 1
            self.measured += int(stats.get("completion") is not None)
            cached = stats.get("cached") or 0
            self.cached += cached
            self.tokens_in += max(0, (stats.get("prompt") or 0) - cached)
            self.tokens_out += stats.get("completion") or 0
            # Los fragmentos SSE repiten los datos de la misma petición. Solo cuenta el final.
            for kind in KINDS:
                value = stats.get(kind)
                if valid_metric(value):
                    summary = self.speeds.setdefault(kind, dict(count=0, total=0, peak=0, tokens=0, ms=0))
                    summary["count"] += 1
                    summary["total"] += value
                    summary["peak"] = max(summary["peak"], value)
                    summary["tokens"] += stats.get(kind + "_tokens") or 0
                    summary["ms"] += stats.get(kind + "_ms") or 0


@contextlib.contextmanager
def gateway(temp, conf, meter=None, activity=None, stop=None):
    folder = temp / "relay"
    folder.mkdir(exist_ok=True)
    with Tunnel(str(folder / "local"), Gateway) as api:
        api.port = urlparse(conf["endpoint"]).port
        api.model = conf["model"].split("/", 1)[1]
        api.effort = conf.get("reasoning_effort", "auto")
        api.check_effort = conf.get("reasoning_policy") == "adaptive" and api.effort != "auto"
        api.stop = stop
        api.meter = meter
        api.activity = activity or Activity()
        api.period = api.activity.period
        if api.period is None and meter:
            api.period = meter.period
        threading.Thread(target=api.serve_forever, kwargs=dict(poll_interval=0.1), daemon=True).start()
        try:
            yield folder
        finally:
            api.interrupt()
            api.shutdown()
            # El turno termina después de registrar los últimos tokens de la petición.
            if api.one.acquire(timeout=4):
                api.one.release()


def profile(conf):
    owner, model = conf["model"].split("/", 1)
    permissions = [
        dict(action=key, resource="*", effect="allow")
        for key in ("read", "edit", "write", "glob", "grep", "shell")
    ]
    # El modelo local siempre sale por el proxy. Solo las pruebas aportan internet=False en memoria.
    online = conf.get("internet", True)
    if online:
        permissions += [
            dict(action="webfetch", resource="*", effect="allow"),
            dict(action="context7_*", resource="*", effect="allow"),
        ]
    permissions.extend(
        dict(action=key, resource="*", effect="deny")
        for key in ("question", "subagent", "websearch", "external_directory", "execute")
        + (() if online else ("webfetch",))
    )
    # OpenCode aplica la última regla que coincide: estas van al final. Las capturas solo se leen, con read,
    # glob y grep. OpenCode evalúa write y edit como «edit». Se deniegan las dos por si una versión las separa.
    permissions += [
        dict(action=key, resource=CAPTURES + "/*", effect=effect)
        for key, effect in (("external_directory", "allow"), ("edit", "deny"), ("write", "deny"))
    ]
    extra = {}
    if online:
        extra["mcp"] = dict(
            servers=dict(
                context7=dict(
                    type="remote", url="http://127.0.0.1:18533/mcp", oauth=False, codemode=False
                )
            )
        )
    return dict(
        **extra,
        compaction=dict(auto=True),
        model=conf["model"],
        permissions=permissions,
        automations=False,
        update="disable",
        subagent_depth=0,
        agents={"title": {"model": conf["model"]}},
        providers={
            owner: dict(
                name=owner,
                package="@opencode/ai/providers/openai-compatible",
                settings=dict(baseURL="http://127.0.0.1:18531/v1"),
                models={
                    model: dict(
                        name=model,
                        capabilities=dict(
                            tools=True,
                            input=["text", "image"] if conf.get("vision") else ["text"],
                            output=["text"],
                        ),
                        limit=dict(context=conf["window"], output=conf["output"]),
                    )
                },
            )
        },
    )


# Opciones que prevalecen sobre la configuración de OpenCode del proyecto. Custodia guarda el avance en sus commits
# y no usa las instantáneas: cada copia de revisión recortada crearía otro almacén.
FORCED = dict(snapshots=False)

HOME = Path.home()
# Configuración de los agentes en solo lectura: Custodia nunca la cambia.
FROZEN = dict(
    claude=("settings.json", "settings.local.json", "CLAUDE.md", "keybindings.json"),
    codex=("config.toml", "hooks.json", "AGENTS.md"),
)
# Credenciales que el agente debe poder renovar.
CREDENTIALS = dict(claude=(".credentials.json",), codex=("auth.json", ".credentials.json"))
# Herramientas propias del agente, visibles en solo lectura.
TOOLS = ("plugins", "skills", "agents", "commands", "output-styles", "packages")


def agent_mounts(agent, home):
    """Montajes para Claude Code o Codex, sin el historial de otros proyectos.

    Claude: su carpeta se monta (renueva credenciales con escrituras atómicas) y todo lo que no está en
    la lista blanca se tapa con carpetas privadas del proyecto. Codex: CODEX_HOME privado por proyecto
    con las credenciales, la configuración y las herramientas montadas una a una.
    """
    command, env = [], dict(DISABLE_AUTOUPDATER="1", CLAUDE_CODE_DISABLE_TERMINAL_TITLE="1")
    binary = tool(agent)
    if not binary:
        raise Fault(f"{agent} no está instalado.")
    real = Path(binary).resolve()
    folder = HOME / (".claude" if agent == "claude" else ".codex")
    if not folder.is_dir() or folder.is_symlink():
        raise Fault(f"No se encuentra la sesión de {agent}. Inicia sesión una vez con {agent}.")
    target = "/home/local/" + folder.name
    private = home / (folder.name + "-private")
    private.mkdir(mode=0o700, exist_ok=True)
    (home / folder.name).mkdir(mode=0o700, exist_ok=True)

    def plain(f):
        return (f.is_file() or f.is_dir()) and not f.is_symlink()

    if agent == "claude":
        command += ["--bind", str(folder), target]
        keep = set(FROZEN[agent]) | set(CREDENTIALS[agent]) | set(TOOLS) | {"cache"}
        for f in sorted(folder.iterdir()):
            if f.name in keep:
                continue
            mine = private / f.name
            if f.is_dir() and not f.is_symlink():
                mine.mkdir(mode=0o700, exist_ok=True)
                command += ["--bind", str(mine), f"{target}/{f.name}"]
            elif f.is_file() and not f.is_symlink():
                if not mine.exists():
                    mine.touch(mode=0o600)
                command += ["--bind", str(mine), f"{target}/{f.name}"]
            else:
                command += ["--ro-bind", "/dev/null", f"{target}/{f.name}"]
        for name in FROZEN[agent]:
            if plain(folder / name):
                command += ["--ro-bind", str(folder / name), f"{target}/{name}"]
        for name in TOOLS:
            if (folder / name).is_dir() and not (folder / name).is_symlink():
                command += ["--ro-bind", str(folder / name), f"{target}/{name}"]
        # .claude.json guarda la lista de tus proyectos: el agente recibe una copia sin ella.
        state = HOME / ".claude.json"
        dest = home / ".claude.json"
        try:
            dest.unlink(missing_ok=True)
            if state.is_file() and not state.is_symlink():
                data = json.loads(state.read_text())
                if not isinstance(data, dict):
                    raise ValueError()
                data.pop("projects", None)
                data.pop("githubRepoPaths", None)
                save(dest, data)
        except (OSError, ValueError, RecursionError):
            raise Fault("No se pudo preparar el perfil privado de Claude Code. Revisa su configuración.") from None
        command += ["--ro-bind", str(real), "/tools/claude"]
    else:
        command += ["--bind", str(private), target]
        for name in CREDENTIALS[agent]:
            if (folder / name).is_file() and not (folder / name).is_symlink():
                command += ["--bind", str(folder / name), f"{target}/{name}"]
        for name in FROZEN[agent] + TOOLS:
            if plain(folder / name):
                command += ["--ro-bind", str(folder / name), f"{target}/{name}"]
        env["CODEX_HOME"] = target
        node = Path(tool("node") or "/usr/bin/node").resolve().parents[1]
        if node not in real.parents:
            package = next((q for q in real.parents if q.name == "codex" and q.parent.name == "@openai"), None)
            if not package:
                raise Fault("No se reconoce la instalación de Codex.")
            command += ["--ro-bind", str(package), "/tools/codex-pkg", "--symlink", "codex-pkg/bin/codex.js", "/tools/codex"]
    return command, env


def isolated(
    work, temp, args, conf=None, home=None, cache=None, writable_cache=False, display=False, agent=None
):
    """Orden de Bubblewrap. home persiste entre sesiones del mismo papel; cache entre papeles.

    agent: None para comprobaciones sin red; "opencode" (predeterminado si hay conf), "claude" o "codex".
    """
    if work.is_symlink() or not (work / ".git").is_dir() or (work / ".git").is_symlink():
        raise Fault("El repositorio gestionado no es válido.")
    if agent is None and conf:
        agent = "opencode"
    if home is None:
        home = temp / "home"
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    command = [
        "bwrap",
        "--die-with-parent",
        "--unshare-pid",
        "--unshare-ipc",
        "--unshare-uts",
        "--unshare-net",
        "--new-session",
        "--clearenv",
        "--ro-bind",
        "/usr",
        "/usr",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
        "--bind",
        str(home),
        "/home/local",
        "--bind",
        str(work),
        "/work",
        "--ro-bind",
        str(work / ".git"),
        "/work/.git",
        "--chdir",
        "/work",
    ]
    if cache is not None:
        cache.mkdir(mode=0o700, parents=True, exist_ok=True)
        (home / ".cache").mkdir(exist_ok=True)
        command += ["--bind" if writable_cache else "--ro-bind", str(cache), "/home/local/.cache"]
    for d in ("lib", "lib64", "bin", "sbin"):
        command += ["--symlink", "usr/" + d, "/" + d]
    for name in ("localtime", "fonts", "ld.so.cache", "ssl", "alternatives", "os-release", "hosts", "nsswitch.conf", "ca-certificates"):
        path = Path("/etc") / name
        if path.exists():
            command += ["--ro-bind", str(path.resolve()), str(path)]
    if tool("node"):
        node = Path(tool("node")).resolve().parents[1]
        if node != Path("/usr") and (node / "bin/node").exists() and node != Path("/"):
            command += ["--ro-bind", str(node), "/node"]
    env = dict(
        PATH="/tools:/node/bin:/usr/bin:/bin",
        HOME="/home/local",
        USER="local",
        LANG="C.UTF-8",
        TERM="dumb",
        CI="1",
        GIT_CONFIG_NOSYSTEM="1",
    )
    if agent and (temp / "relay/net").exists():
        proxy = "http://127.0.0.1:18532"
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
            env[k] = proxy
        for k in ("NO_PROXY", "no_proxy"):
            env[k] = "127.0.0.1,localhost,::1"
        env["NODE_USE_ENV_PROXY"] = "1"
    if agent == "opencode":
        if not tool("opencode"):
            raise Fault("OpenCode no está instalado.")
        save(home / ".config/opencode/opencode.json", profile(conf))
        env["OPENCODE_CONFIG_CONTENT"] = json.dumps(FORCED)
        command += ["--ro-bind", tool("opencode"), "/tools/opencode"]
    elif agent in ("claude", "codex"):
        extra, more = agent_mounts(agent, home)
        command += extra
        env.update(more)
    if agent:
        command += [
            "--ro-bind",
            str(BASE / "core/bridge.py"),
            "/tools/bridge.py",
            "--ro-bind",
            str(temp / "relay"),
            "/relay",
        ]
        args = ["python3", "-I", "/tools/bridge.py", *args]
    env["CUSTODIA_SCREENSHOTS_DIR"] = CAPTURES
    command += ["--dir", env["CUSTODIA_SCREENSHOTS_DIR"]]
    for k, v in env.items():
        command += ["--setenv", k, v]
    if display:
        # Pantalla virtual propia, sin TCP, y la GPU de WSL para WebGL si existe.
        if not display_ready():
            raise Fault("Falta la pantalla virtual. Prepárala con ./custodia display")
        command += [
            "--ro-bind", str(X11 / "usr"), "/x11",
            "--overlay-src", str(X11 / "usr/bin"), "--overlay-src", "/usr/bin", "--ro-overlay", "/usr/bin",
        ]
        for dev in ("/dev/dxg", "/dev/dri"):
            if Path(dev).exists():
                command += ["--dev-bind", dev, dev]
        args = ["/bin/bash", "-ec", DISPLAY, "display", *args]
    return command + ["--", *args]


class Stop(Exception):
    pass


class Rotate(Exception):
    pass


class Incomplete(Fault):
    pass


class ReceiptFormat(Incomplete):
    def __init__(self, note, outcome):
        super().__init__(note)
        self.outcome = outcome


class CheckFailed(Fault):
    """El comando de comprobación terminó con un resultado negativo. `tests` son las pruebas que fallaron."""

    def __init__(self, summary="", tests=()):
        listed = failure_list(tests, summary)
        super().__init__(f"{summary}\n{listed}" if listed else summary)
        self.summary, self.tests = summary, tests


class Overrun(Fault):
    """La comprobación superó el límite sin salida nueva o el total: es demasiado larga o no informa de su avance."""


class CheckUnfinished(Fault):
    """El comando de comprobación se ejecutó, pero no dio un resultado. `overrun` indica un corte por `Overrun`."""

    def __init__(self, note="", overrun=False):
        super().__init__(note)
        self.overrun = overrun


class Reply:
    def __init__(self, rotation, outcomes=("OK", "FAIL", "YIELD"), trace=None):
        self.trace = trace
        self.outcomes = outcomes
        self.fresh = False
        self.edits = 0
        self.text = ""
        self.rotation = rotation
        self.finished = False
        self.commands = 0
        self.command_sessions = set()
        self.tools = 0
        self.passed = 0
        self.failed = 0
        self.streak = 0
        self.previous = None
        self.session = None
        self.size = 0
        self.compactions = 0
        self.started = time.monotonic()
        self.waiting = None
        self.delivered = False

    def wait(self, line):
        """OpenCode espera trabajos en segundo plano. Con el recibo ya emitido no se amplía ningún límite."""
        jobs = json.loads(line).get("jobs")
        if not isinstance(jobs, list) or not jobs:
            return
        if self.waiting is None:
            self.delivered = self.finished and bool(re.search(r"^CUS\|", self.text, re.M))
            if not self.delivered:
                self.waiting = time.monotonic()

    def feed(self, line):
        row = parse(line)
        if not row:
            return
        if row["type"] == "background_wait":
            self.wait(line)
            return
        self.delivered = False
        if self.waiting is not None:
            # La espera no cuenta como trabajo para el relevo de la sesión.
            self.started += time.monotonic() - self.waiting
            self.waiting = None
        self.session = row["session"] or self.session
        kind = row["type"]
        if self.trace:
            self.trace.event(row)
        if kind in ("error", "session.error"):
            try:
                error = json.loads(line).get("error") or {}
            except (ValueError, AttributeError):
                error = {}
            detail = str(error.get("type") or "") if isinstance(error, dict) else ""
            if detail.startswith("compaction"):
                raise Rotate("La compactación de contexto falló")
            raise Fault("OpenCode ha devuelto un error de inferencia" + (" · " + clean(detail, 80) if detail else "."))
        if kind == "step_start":
            self.text = ""
            self.finished = False
        if kind in ("text", "text-delta", "message"):
            # No usar el extracto de la pantalla. El recibo cierra el texto original.
            event = json.loads(line)
            self.text = (self.text + str((event.get("part") or event).get("text", "")))[-4096:]
        if kind == "tool_use":
            self.tools += 1
            self.finished = False
            part = json.loads(line).get("part") or {}
            state = part.get("state", {})
            tool = part.get("tool") or part.get("name")
            if tool in ("shell", "bash") and state.get("status") == "completed":
                self.commands += 1
                self.command_sessions.add(row["session"])
                code = command_exit(state)
                if code is not None:
                    self.passed += code == 0
                    self.failed += code != 0
            if tool in ("edit", "write", "patch", "apply_patch"):
                self.edits += 1
            stamp = json.dumps(state.get("input") or row["text"], sort_keys=True)
            self.streak = self.streak + 1 if stamp == self.previous else 1
            self.fresh = self.streak == 1
            self.previous = stamp
            if self.streak >= 8:
                raise Fault("La misma acción se repitió ocho veces. Cambia de enfoque.")
        if kind == "step_finish":
            self.finished = row["reason"] == "stop"
            # OpenCode no anuncia una compactación correcta: el contexto se reduce de golpe.
            if row["size"] and self.size and row["size"] < self.size * 0.6 and self.size > 4096:
                self.compactions += 1
                if self.compactions >= COMPACTIONS:
                    raise Rotate(f"{self.compactions} compactaciones en la misma sesión")
            if row["size"]:
                self.size = row["size"]
            if not self.finished and row["size"] >= self.rotation:
                raise Rotate(f"Relevo de contexto · {row['size']} tokens")
            if not self.finished and time.monotonic() - self.started > SESSION_CAP:
                raise Rotate(f"Sesión de más de {SESSION_CAP // 60} min sin entregar · relevo con notas")

    def progress(self):
        """Una acción distinta de la anterior cuenta como progreso para el vigilante."""
        fresh, self.fresh = self.fresh, False
        return fresh

    def result(self, key):
        last = self.text.strip().split("\n")[-1]
        match = re.fullmatch(
            r"CUS\|" + re.escape(key) + r"\|(" + "|".join(self.outcomes) + r")\|(.{3,2048})",
            last,
        )
        if not self.finished or not match:
            candidate = None
            if self.finished and self.text.count("CUS|") == 1:
                candidate = re.search(r"CUS\|" + re.escape(key) + r"\|(OK|DONE)\|\S", self.text)
            if candidate and candidate[1] in self.outcomes:
                raise ReceiptFormat("Emite el recibo favorable en una sola línea, sin prefijo y con evidencia breve.",
                                    candidate[1])
            if self.finished and "CUS|" in last and not last.startswith("CUS|"):
                raise Incomplete("El recibo debe empezar en una línea nueva, sin texto delante.")
            if self.finished and len(last) > 2048:
                raise Incomplete("El texto final es demasiado largo. Resume la evidencia en 900 caracteres.")
            raise Incomplete("OpenCode cerró sin un recibo válido.")
        if "CUS|" in match[2]:
            raise Incomplete("Envía un único recibo.")
        return match[1], clean(match[2], 2048)


def cpu_ticks(root):
    """Tiempo de CPU de las herramientas: el proceso, sus descendientes y los hijos ya terminados, según /proc.

    Omite el consumo del propio OpenCode, que tiene picos aunque sus herramientas estén paradas.
    """
    children, ticks = {}, {}
    for entry in os.scandir("/proc"):
        if not entry.name.isdigit():
            continue
        try:
            with open(f"/proc/{entry.name}/stat", "rb") as f:
                raw = f.read().decode(errors="replace")
        except OSError:
            continue
        rest = raw[raw.rfind(")") + 2 :].split()
        pid = int(entry.name)
        children.setdefault(int(rest[1]), []).append(pid)
        name = raw[raw.find("(") + 1 : raw.rfind(")")]
        ticks[pid] = 0 if name.startswith("opencode") else sum(map(int, rest[11:15]))
    total, todo = 0, [root]
    while todo:
        pid = todo.pop()
        total += ticks.get(pid, 0)
        todo.extend(children.get(pid, []))
    return total


class Watchdog:
    """Distingue razonamiento, herramienta lenta, cuelgue y falta de progreso.

    - generando: llegan tokens del servidor de inferencia;
    - prefill: hay una petición en curso que aún no devuelve tokens;
    - herramienta: no hay petición, pero los procesos de las herramientas consumen CPU;
    - sin actividad: nada de lo anterior durante `idle` segundos.
    """

    def __init__(self, pid, activity, idle, tool_cap=3600, prefill_cap=1800, wait_cap=WAIT_CAP):
        self.pid = pid
        self.activity = activity
        self.idle = idle
        self.tool_cap = tool_cap
        self.prefill_cap = prefill_cap
        self.wait_cap = wait_cap
        self.waiting = self.delivered = False
        self.resumed = float("-inf")  # Ninguna espera ha terminado: 0 es un instante válido del reloj.
        self.cpu = 0
        self.cpu_mark = time.monotonic()
        self.next_cpu = 0

    def follow(self, reply):
        """Copia del lector si la sesión espera un trabajo. Los agentes de nube no lo indican."""
        waiting = getattr(reply, "waiting", None) is not None
        if self.waiting and not waiting:
            self.resumed = time.monotonic()
        self.waiting = waiting
        self.delivered = getattr(reply, "delivered", False)

    def check(self, last_event):
        """Corta la sesión parada. Devuelve True si el tiempo es de una herramienta que trabaja."""
        now = time.monotonic()
        if now >= self.next_cpu:
            ticks = cpu_ticks(self.pid)
            if ticks > self.cpu + 5:
                self.cpu_mark = now
            self.cpu = ticks
            self.next_cpu = now + 10
        a = self.activity
        if a is not None:
            if now - a.last_byte < 8:
                a.state = "generando"
                return False
            if a.flight:
                a.state = "prefill"
                if now - a.since > self.prefill_cap:
                    raise Fault("El servidor de inferencia no devuelve tokens desde hace 30 min.")
                return False
            if now - self.cpu_mark < 30:
                a.state = "herramienta"
                # Tras una espera larga, la siguiente petición puede tardar un instante.
                quiet = now - max(a.last_request, self.resumed)
                if self.waiting and quiet > self.wait_cap:
                    raise Fault("Un trabajo en segundo plano lleva más de 4 h sin terminar.")
                if not self.waiting and quiet > self.tool_cap:
                    raise Fault("Una herramienta lleva más de 60 min sin devolver el control.")
                return not self.delivered
            a.state = "esperando"
        if now - max(last_event, self.cpu_mark, a.last_byte if a else 0) > self.idle:
            raise Fault("Sin actividad: ni el modelo ni las herramientas avanzan.")
        return False


def run(cmd, log, stop, reply=None, idle=900, stagnant=2400, activity=None, failure=None, total=None):
    if stop.is_set():
        raise Stop()
    # Prioridad baja: un agente que lance un proceso desbocado no deja el equipo sin respuesta.
    if shutil.which("nice"):
        cmd = ["nice", "-n", "10", *cmd]
    with log.open("wb") as out, selectors.DefaultSelector() as selector:
        p = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )
        dog = Watchdog(p.pid, activity, idle)
        try:
            selector.register(p.stdout, selectors.EVENT_READ)
            begin = mark = last = tick = time.monotonic()
            buf = b""
            while True:
                if stop.is_set():
                    raise Stop()
                trace = activity.reasoning if activity else None
                if trace and (trace.interrupted.is_set() or trace.output_interrupted.is_set()):
                    raise Stop()
                working = dog.check(last)
                before, tick = tick, time.monotonic()
                if working:
                    # El trabajo de una herramienta no gasta el margen sin acciones nuevas.
                    mark = min(tick, mark + tick - before)
                if total is not None and tick - begin > total:
                    raise Overrun(f"La comprobación supera el límite de {total / 3600:g} h.")
                if tick - mark > stagnant:
                    limit = f"{stagnant / 60:g} min."
                    if reply:
                        raise Fault("No hay progreso verificable: ninguna acción nueva en " + limit)
                    raise Overrun(f"La comprobación lleva {limit[:-1]} sin salida nueva.")
                if not selector.select(0.15):
                    continue
                block = os.read(p.stdout.fileno(), 65536)
                if not block:
                    break
                last = time.monotonic()
                out.write(block)
                out.flush()
                if reply:
                    rows = (buf + block).split(b"\n")
                    buf = rows.pop()
                    if len(buf) > 48 * 1024 * 1024:
                        raise Fault("Evento demasiado grande")
                    for row in rows:
                        reply.feed(row)
                        if reply.progress():
                            mark = last
                    dog.follow(reply)
                else:
                    mark = last
            if buf and reply:
                reply.feed(buf)
            code = p.wait(timeout=10)
            if stop.is_set():
                raise Stop()
            if code != 0 and reply:
                raise Fault(failure or f"OpenCode terminó con código {code}. Consulta el registro de la sesión.")
            return code
        finally:
            if p.poll() is None:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            p.stdout.close()


def invoke(
    work, log, conf, prompt, key, stop, home=None, cache=None, session=None, display=False,
    meter=None, activity=None, outcomes=("OK", "FAIL", "YIELD"), receipt_repair=None,
):
    """Una sesión de OpenCode. Devuelve el resultado y la sesión para poder continuarla.

    result: uno de outcomes del recibo; ROTATE si hace falta contexto nuevo; SILENT si el
    agente terminó sin recibo; RETRY ante un fallo técnico; STOP si Custodia se detiene.
    REFOCUS identifica un relevo adaptativo reservado por la pasarela.
    """
    args = ["opencode", "run", "--standalone", "--format", "json", "--title", "Custodia " + key]
    if session:
        args += ["--session", session]
    args += ["--model", conf["model"], prompt]
    activity = activity or Activity()
    trace = activity.reasoning
    reply = Reply(conf["rotate"], outcomes, trace)
    repaired = False
    repair_kind = None
    with tempfile.TemporaryDirectory(prefix="cus-") as name, contextlib.ExitStack() as stack:
        temp = Path(name)
        if activity.turn and activity.turn.enabled:
            stack.callback(lambda: setattr(activity.turn, "tools", reply.tools))
        relay = stack.enter_context(gateway(temp, conf, meter, activity, stop))
        if conf.get("internet", True):
            stack.enter_context(net.services(relay, log.with_suffix(".net.log"), context7_secret()))
        try:
            run(isolated(work, temp, args, conf, home, cache, True, display), log, stop, reply, activity=activity)
            result, note = reply.result(key)
            repaired = bool(result == receipt_repair and session and reply.session == session and not reply.tools)
            if result in ("OK", "DONE") and not (reply.commands or repaired):
                result, note = "SILENT", "Emitiste el recibo sin ejecutar comandos en la sesión. Ejecuta las pruebas."
        except Stop:
            result, note = "STOP", "Sesión pausada"
        except Rotate as e:
            result, note = "ROTATE", str(e)
        except ReceiptFormat as e:
            result, note = "SILENT", str(e)
            if reply.session and (reply.session in reply.command_sessions or (
                session == reply.session and e.outcome == receipt_repair and not reply.tools
            )):
                repair_kind = e.outcome
        except Incomplete as e:
            result, note = "SILENT", str(e)
        except Fault as e:
            result, note = "RETRY", str(e)
    if trace and trace.interrupted.is_set():
        result, note = "REFOCUS", "Relevo por generación prolongada"
    if trace and trace.output_interrupted.is_set() and result not in ("OK", "DONE", "FAIL", "YIELD"):
        result, note = trace.output_result, "Límite de salida sin acciones durante QA"
    if stop.is_set():
        result, note = "STOP", "Sesión pausada"
    return dict(
        result=result,
        note=note,
        session=reply.session or session,
        compactions=reply.compactions,
        tokens_in=activity.tokens_in,
        tokens_out=activity.tokens_out,
        context=reply.size,
        edits=reply.edits,
        repaired=repaired,
        repair_kind=repair_kind,
        evidence=review_evidence(reply.commands, reply.passed, reply.failed),
    )


def check(work, log, command, stop, cache=None, display=False):
    with tempfile.TemporaryDirectory(prefix="cus-check-") as name:
        temp = Path(name)
        status = temp / "home/check.status"
        # El marcador distingue la salida del comando de un error al preparar Bubblewrap o Xvfb. Se escribe
        # antes de empezar, porque el comando puede acabar con todo el aislamiento sin dejar su código.
        script = ('echo started > /home/local/check.status\n/bin/bash -euo pipefail -c "$1"\ncode=$?\n'
                  'printf "%s\\n" "$code" > /home/local/check.status\nexit "$code"')
        args = ["/bin/bash", "-c", script, "check", command]
        try:
            code = run(isolated(work, temp, args, cache=cache, display=display), log, stop,
                       idle=CHECK_IDLE, stagnant=CHECK_SILENCE, total=CHECK_CAP)
        except (Fault, subprocess.SubprocessError) as e:
            # Un corte por `Overrun` llega tras 60 minutos de actividad: el comando empezó aunque haya borrado la marca.
            overrun = isinstance(e, Overrun)
            if not (overrun or check_mark(status)):
                raise
            line = last_line(log) if overrun else ""
            raise CheckUnfinished(f"{e} Última línea: {line}" if line else str(e), overrun) from e
        mark = check_mark(status)
        if mark == f"{code}\n".encode() and 0 <= code < 124:
            if code:
                raise CheckFailed(*check_report(log, code))
            return
        raise (CheckUnfinished if mark else Fault)("Comprobación inconclusa · " + check_report(log, code)[0])


def check_mark(path):
    """Contenido del marcador de `check`. Está vacío si el comando no llegó a ejecutarse."""
    with contextlib.suppress(OSError):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as src:
            if stat.S_ISREG(os.fstat(fd).st_mode):
                return src.read(16)
    return b""
