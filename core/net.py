"""Salida a Internet de los agentes sin acceso al equipo ni a la red local.

El agente vive en un espacio de red propio sin interfaces externas. Dentro solo hay
reenvíos de loopback hacia sockets Unix de esta carpeta temporal:

- un proxy HTTP y CONNECT que acepta destinos públicos en los puertos 80 y 443;
- una pasarela de Context7 que añade la credencial del usuario fuera del entorno aislado.

Cada destino se resuelve aquí, se valida y se conecta a la dirección comprobada, de modo
que un nombre que cambie de dirección no puede alcanzar 127.0.0.1 ni la red privada.
"""

import contextlib
import http.client
import http.server
import ipaddress
import re
import select
import socket
import socketserver
import ssl
import threading
import time
from urllib.parse import urlsplit

from .common import Fault

PORTS = {80, 443}
HOST = re.compile(r"(?=.{1,253}$)[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?|\[[0-9A-Fa-f:.]+\]")
CONTEXT7 = "https://mcp.context7.com/mcp"
FORWARD = ("accept", "content-type", "mcp-session-id", "mcp-protocol-version", "last-event-id")
RETURN = ("content-type", "mcp-session-id", "mcp-protocol-version", "cache-control")


def public(host, port):
    """Dirección pública validada para host:port. Rechaza loopback, privadas y reservadas."""
    if port not in PORTS:
        raise Fault(f"Puerto {port} no permitido")
    if not HOST.fullmatch(host or ""):
        raise Fault("Nombre de destino no válido")
    try:
        infos = socket.getaddrinfo(host.strip("[]"), port, type=socket.SOCK_STREAM)
    except OSError:
        raise Fault("No se pudo resolver " + host)
    found = []
    for family, _, _, _, address in infos:
        ip = ipaddress.ip_address(address[0].split("%")[0])
        mapped = getattr(ip, "ipv4_mapped", None)
        # Si alguna respuesta apunta al equipo o a la red local se rechaza el nombre entero.
        if not ip.is_global or ip.is_multicast or (mapped and not mapped.is_global):
            raise Fault(f"{host} no es un destino público")
        found.append((family, address))
    if not found:
        raise Fault("Sin direcciones para " + host)
    return found[0]


def connect(host, port):
    family, address = public(host, port)
    s = socket.socket(family, socket.SOCK_STREAM)
    s.settimeout(15)
    try:
        s.connect(address)
    except OSError:
        s.close()
        raise Fault(f"No se pudo conectar con {host}:{port}")
    s.settimeout(None)
    return s


def splice(a, b, idle=300):
    peers = [a, b]
    while True:
        ready, _, _ = select.select(peers, [], [], idle)
        if not ready:
            return
        for peer in ready:
            try:
                buf = peer.recv(65536)
            except OSError:
                return
            if not buf:
                return
            peers[1 - peers.index(peer)].sendall(buf)


class Egress(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True

    def __init__(self, path, journal):
        self.journal = journal
        self.slots = threading.BoundedSemaphore(48)
        self.mu = threading.Lock()
        super().__init__(path, Proxy)

    def note(self, method, host, port, verdict):
        with self.mu:
            with open(self.journal, "a") as out:
                print(time.strftime("%H:%M:%S"), method, f"{host}:{port}", verdict, file=out)


class Proxy(socketserver.StreamRequestHandler):
    # Sin búfer: el cuerpo que siga a las cabeceras queda en el socket para splice().
    rbufsize = 0

    def deny(self, reason):
        body = ("Custodia · destino no permitido · " + reason + "\n").encode()
        self.wfile.write(
            b"HTTP/1.1 403 Forbidden\r\nContent-Type: text/plain; charset=utf-8\r\n"
            + b"Connection: close\r\nContent-Length: "
            + str(len(body)).encode()
            + b"\r\n\r\n"
            + body
        )

    def handle(self):
        if not self.server.slots.acquire(timeout=10):
            return
        try:
            self.request.settimeout(30)
            line = self.rfile.readline(8192).decode("latin-1")
            head = []
            while len(head) < 100:
                row = self.rfile.readline(8192)
                if row in (b"\r\n", b"\n", b""):
                    break
                head.append(row.decode("latin-1"))
            parts = line.split()
            if len(parts) != 3:
                return
            method, target, version = parts
            if method == "CONNECT":
                host, _, port = target.rpartition(":")
                url = None
            else:
                url = urlsplit(target)
                if url.scheme != "http" or not url.hostname:
                    return self.deny("solo se admiten URL http absolutas y CONNECT")
                host, port = url.hostname, url.port or 80
            try:
                port = int(port)
                upstream = connect(host, port)
            except (ValueError, Fault) as e:
                self.server.note(method, host, port, "denegado")
                return self.deny(str(e))
            self.server.note(method, host, port, "permitido")
            with upstream:
                self.request.settimeout(None)
                if url is None:
                    self.wfile.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
                else:
                    path = (url.path or "/") + ("?" + url.query if url.query else "")
                    rows = [r for r in head if not re.match(r"(?i)(proxy-|connection:|keep-alive:)", r)]
                    upstream.sendall(
                        f"{method} {path} {version}\r\n{''.join(rows)}Connection: close\r\n\r\n".encode("latin-1")
                    )
                splice(self.request, upstream)
        except OSError:
            pass
        finally:
            self.server.slots.release()


class Context7(http.server.BaseHTTPRequestHandler):
    """Pasarela MCP: un único servidor remoto y la credencial añadida aquí, nunca en el agente."""

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.forward(None)

    def do_DELETE(self):
        self.forward(None)

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self.send_error(400)
        if not 0 < n <= 4 * 1024 * 1024 or self.headers.get("Transfer-Encoding"):
            return self.send_error(413)
        self.forward(self.rfile.read(n))

    def forward(self, body):
        if urlsplit(self.path).path != "/mcp":
            return self.send_error(403)
        up = urlsplit(self.server.upstream)
        kind = http.client.HTTPSConnection if up.scheme == "https" else http.client.HTTPConnection
        extra = dict(context=ssl.create_default_context()) if up.scheme == "https" else {}
        conn = kind(up.hostname, up.port, timeout=120, **extra)
        headers = {k: v for k, v in self.headers.items() if k.lower() in FORWARD}
        headers.update(self.server.secret)
        try:
            conn.request(self.command, up.path, body=body, headers=headers)
            response = conn.getresponse()
            self.send_response(response.status)
            for k, v in response.getheaders():
                if k.lower() in RETURN:
                    self.send_header(k, v)
            self.send_header("Connection", "close")
            self.end_headers()
            while buf := response.read1(65536):
                self.wfile.write(buf)
                self.wfile.flush()
        except (OSError, http.client.HTTPException):
            self.close_connection = True
        finally:
            conn.close()


class Tunnel(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True


@contextlib.contextmanager
def services(folder, journal, secret, upstream=None):
    """Arranca el proxy y la pasarela de Context7 en folder/net y folder/context7."""
    egress = Egress(str(folder / "net"), journal)
    docs = Tunnel(str(folder / "context7"), Context7)
    docs.secret = dict(secret)
    docs.upstream = upstream or CONTEXT7
    for server in (egress, docs):
        threading.Thread(target=server.serve_forever, kwargs=dict(poll_interval=0.2), daemon=True).start()
    try:
        yield
    finally:
        for server in (egress, docs):
            server.shutdown()
            server.server_close()
