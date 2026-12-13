"""Interfaz local. API de acciones cerrada, sin shell ni rutas arbitrarias del anfitrión."""

import json
import mimetypes
import os
import secrets
import signal
import subprocess
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from .common import BASE, DATA, ROOT, VERSION, Fault, lock, read
from .office import Office

WEB = BASE / "web"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, code=200, media="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", media + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def valid(self, write=False):
        host = self.headers.get("Host", "")
        if host not in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"):
            return False
        if self.headers.get("Sec-Fetch-Site") not in (None, "none", "same-origin"):
            return False
        if self.headers.get("Origin") not in (None, "http://" + host):
            return False
        if write and (
            not secrets.compare_digest(
                self.headers.get("X-Custodia", "").encode(), self.server.token.encode()
            )
            or self.headers.get_content_type() != "application/json"
        ):
            return False
        return True

    def do_GET(self):
        try:
            if not self.valid():
                return self.send({}, 403)
            url = urlsplit(self.path)
            path = url.path
            o = self.server.office
            if path == "/api/state":
                report = read(o.data / "live.json")
                queue_test = read(o.data / "live-queue.json")
                panel_test = read(o.data / "live-panel.json")
                return self.send(
                    dict(
                        o.snapshot(),
                        token=self.server.token,
                        version=VERSION,
                        validation=dict(
                            at=report["at"], sessions=len(report["sessions"]), model=report["model"]
                        )
                        if report
                        else None,
                        queueTest=len(queue_test["sessions"]) if queue_test else None,
                        panelTest=len(panel_test["sessions"]) if panel_test else None,
                    )
                )
            if path == "/api/session":
                return self.send(o.feed(parse_qs(url.query).get("id", [""])[0]))
            if path == "/api/telemetry":
                return self.send(o.telemetry())
            if path == "/api/ping":
                return self.send(dict(app="custodia", version=VERSION, pid=os.getpid(), update_lock=True))
            if path == "/":
                path = "/index.html"
            if path not in ("/index.html", "/app.js", "/style.css", "/logo.svg", "/costa.svg"):
                return self.send({}, 404)
            return self.send((WEB / path[1:]).read_bytes(), media=mimetypes.guess_type(path)[0])
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Fault as e:
            self.send(dict(error=str(e)), 400)
        except Exception:
            traceback.print_exc()
            self.send(dict(error="No se pudo leer el estado local."), 500)

    def do_POST(self):
        try:
            if self.path != "/api/action" or not self.valid(True):
                return self.send({}, 403)
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1800000:
                return self.send({}, 413)
            d = json.loads(self.rfile.read(size))
            if not isinstance(d, dict):
                raise Fault("Datos no válidos.")
            self.send(dict(result=self.server.office.change(d)))
        except (Fault, ValueError, KeyError, TypeError) as e:
            self.send(
                dict(error=str(e) if isinstance(e, Fault) else "Comprueba los datos del formulario."), 400
            )
        except (OSError, subprocess.SubprocessError) as e:
            self.send(dict(error="No se pudo completar la operación local. " + str(e)[:160]), 409)
        except Exception:
            traceback.print_exc()
            self.send(dict(error="Error al guardar. Consulta el registro local."), 500)


class LocalServer(ThreadingHTTPServer):
    request_queue_size = 30

    def __init__(self, office, port):
        super().__init__(("127.0.0.1", port), Handler)
        self.office = office
        self.token = secrets.token_urlsafe(32)

    def get_request(self):
        conn, address = super().get_request()
        conn.settimeout(30)
        return conn, address


def serve(port):
    if not ROOT.is_dir():
        raise Fault("No existe la raíz de proyectos")
    DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
    with lock(DATA / "server.lock"), lock(ROOT, False):
        office = Office()
        with LocalServer(office, port) as server:

            def shutdown(*_):
                office.stop.set()
                threading.Thread(target=server.shutdown, daemon=True).start()

            signal.signal(signal.SIGTERM, shutdown)
            signal.signal(signal.SIGINT, shutdown)
            office.start()
            print(f"Custodia {VERSION} · http://127.0.0.1:{server.server_port} · {ROOT}", flush=True)
            try:
                server.serve_forever(0.3)
            finally:
                office.close()
