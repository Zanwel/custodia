"""Salida a Internet de los agentes: destinos permitidos, proxy y pasarela de Context7."""

import contextlib
import json
import socket
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from core import net, sandbox
from core.common import DEFAULT, Fault, context7_secret, validate


class Upstream(BaseHTTPRequestHandler):
    """MCP remoto simulado que devuelve un flujo SSE y registra las cabeceras recibidas."""

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.seen.append((dict(self.headers), json.loads(body)))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Mcp-Session-Id", "sesion-remota")
        self.send_header("Set-Cookie", "no=pasar")
        self.end_headers()
        self.wfile.write(b'event: message\ndata: {"jsonrpc":"2.0","id":1,"result":{}}\n\n')


def unix_request(path, raw):
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(5)
        s.connect(path)
        s.sendall(raw)
        out = b""
        while chunk := s.recv(65536):
            out += chunk
        return out


class Destinations(unittest.TestCase):
    def test_private_rejected(self):
        for host, port in [
            ("127.0.0.1", 443),
            ("localhost", 443),
            ("10.1.2.3", 443),
            ("192.168.1.1", 80),
            ("172.20.0.1", 443),
            ("169.254.169.254", 80),
            ("[::1]", 443),
            ("[::ffff:127.0.0.1]", 443),
            ("0.0.0.0", 443),
            ("8.8.8.8", 22),
            ("bad host", 443),
        ]:
            with self.subTest(host=host, port=port), self.assertRaises(Fault):
                net.public(host, port)

    def test_public_literal(self):
        self.assertEqual(net.public("8.8.8.8", 443)[1][0], "8.8.8.8")

    def test_mixed_answers_rejected(self):
        # Un nombre que también apunta al equipo se rechaza entero.
        answers = [
            (socket.AF_INET, 1, 6, "", ("8.8.8.8", 443)),
            (socket.AF_INET, 1, 6, "", ("127.0.0.1", 443)),
        ]
        with patch("core.net.socket.getaddrinfo", return_value=answers), self.assertRaises(Fault):
            net.public("ejemplo.org", 443)


class Services(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.upstream = ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
        self.upstream.seen = []
        threading.Thread(target=self.upstream.serve_forever, daemon=True).start()
        self.addCleanup(self.upstream.server_close)
        self.addCleanup(self.upstream.shutdown)
        url = f"http://127.0.0.1:{self.upstream.server_port}/mcp"
        stack = net.services(self.dir, self.dir / "net.log", {"CONTEXT7_API_KEY": "clave"}, url)
        self.enterContext(stack)

    def test_proxy_denies_local(self):
        port = self.upstream.server_port
        for raw in (
            f"CONNECT 127.0.0.1:{port} HTTP/1.1\r\nHost: x\r\n\r\n".encode(),
            b"CONNECT 127.0.0.1:443 HTTP/1.1\r\nHost: x\r\n\r\n",
            f"GET http://127.0.0.1:{port}/mcp HTTP/1.1\r\nHost: x\r\n\r\n".encode(),
            b"GET /relativo HTTP/1.1\r\nHost: x\r\n\r\n",
        ):
            with self.subTest(raw=raw[:30]):
                self.assertTrue(unix_request(str(self.dir / "net"), raw).startswith(b"HTTP/1.1 403"))
        self.assertEqual(self.upstream.seen, [])
        self.assertIn("denegado", (self.dir / "net.log").read_text())

    def test_context7_injects_secret(self):
        body = json.dumps(dict(jsonrpc="2.0", id=1, method="initialize")).encode()
        head = (
            "POST /mcp HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\n"
            "Accept: application/json, text/event-stream\r\nCONTEXT7_API_KEY: del-agente\r\n"
            f"Cookie: a=b\r\nContent-Length: {len(body)}\r\n\r\n"
        ).encode()
        out = unix_request(str(self.dir / "context7"), head + body)
        self.assertIn(b"200", out.split(b"\r\n")[0])
        self.assertIn(b"Mcp-Session-Id: sesion-remota", out)
        self.assertNotIn(b"Set-Cookie", out)
        self.assertIn(b'"result":{}', out)
        headers, payload = self.upstream.seen[0]
        self.assertEqual(payload["method"], "initialize")
        self.assertEqual(headers.get("CONTEXT7_API_KEY"), "clave")
        self.assertNotIn("Cookie", headers)
        bad = unix_request(str(self.dir / "context7"), b"GET /otra HTTP/1.1\r\nHost: x\r\n\r\n")
        self.assertIn(b"403", bad.split(b"\r\n")[0])


class Profile(unittest.TestCase):
    def test_online_profile(self):
        conf = dict(DEFAULT, vision=True)
        prof = sandbox.profile(conf)
        rules = {(r["action"], r["effect"]) for r in prof["permissions"]}
        self.assertIn(("context7_*", "allow"), rules)
        self.assertIn(("webfetch", "allow"), rules)
        self.assertIn(("execute", "deny"), rules)
        server = prof["mcp"]["servers"]["context7"]
        self.assertEqual(server["url"], "http://127.0.0.1:18533/mcp")
        self.assertNotIn("headers", server)
        self.assertEqual(prof["compaction"], dict(auto=True))
        model = next(iter(prof["providers"]["ninfer"]["models"].values()))
        self.assertEqual(model["capabilities"]["input"], ["text", "image"])

    def test_sessions_always_get_the_proxy(self):
        """SPEC-027: una sesión validada arranca el proxy. Solo una prueba puede quitarlo en memoria."""
        for conf, expected in ((validate(DEFAULT), 1), (dict(DEFAULT, internet=False), 0)):
            with (self.subTest(expected=expected), tempfile.TemporaryDirectory() as d,
                  patch("core.sandbox.gateway", return_value=contextlib.nullcontext(Path(d))),
                  patch("core.sandbox.net.services", return_value=contextlib.nullcontext()) as services,
                  patch("core.sandbox.isolated", return_value=["true"]), patch("core.sandbox.run"),
                  patch("core.sandbox.context7_secret", return_value={})):
                conf = dict(conf, rotate=1000)
                sandbox.invoke(Path(d), Path(d) / "x.jsonl", conf, "Encargo", "T001", threading.Event())
                self.assertEqual(services.call_count, expected)

    def test_offline_profile(self):
        prof = sandbox.profile(dict(DEFAULT, internet=False))
        self.assertNotIn("mcp", prof)
        self.assertIn(dict(action="webfetch", resource="*", effect="deny"), prof["permissions"])

    def test_secret_sources(self):
        with tempfile.TemporaryDirectory() as d:
            prof = Path(d) / "opencode.json"
            servers = dict(context7=dict(headers={"CONTEXT7_API_KEY": "{env:C7}", "X\nY": "z"}))
            prof.write_text(json.dumps(dict(mcp=dict(servers=servers))))
            with patch("core.common.PROFILE", prof), patch.dict("os.environ", {"C7": "de-entorno"}, clear=True):
                self.assertEqual(context7_secret(), {"CONTEXT7_API_KEY": "de-entorno"})
            with patch("core.common.PROFILE", prof), patch.dict("os.environ", {}, clear=True):
                self.assertEqual(context7_secret(), {})


if __name__ == "__main__":
    unittest.main()
