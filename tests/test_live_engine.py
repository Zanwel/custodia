"""Regresiones de las tres entradas con un motor de loopback sin inferencia."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import live
import live_engine as engine
import live_queue

from core import common

IDLE = b"llamacpp:requests_processing 0\n"
BUSY = b"llamacpp:requests_processing 1\n"
WAITING = b"llamacpp:requests_deferred 1\n"
ENTRIES = (
    ("./custodia", "live"),
    ("./custodia", "live-queue"),
    (sys.executable, "tests/live_review.py", "--local"),
)


class Samples(unittest.TestCase):
    def test_explicit_activity_and_optional_queue(self):
        for value in ("0", "0.0", "0e+00", "+0"):
            text = f'# HELP prueba\n{engine.ACTIVE}{{id="a"}} {value} 123\n{engine.QUEUED} 0'
            self.assertIs(engine.occupancy(text), False)
        self.assertIs(engine.occupancy(IDLE.decode()), False)
        for text in (BUSY, WAITING, WAITING + IDLE, BUSY + IDLE, IDLE + WAITING,
                     b'llamacpp:requests_processing{id="a"} 1.0e0\n' + IDLE,
                     b"llamacpp:requests_processing NaN\n" + WAITING):
            self.assertIs(engine.occupancy(text.decode()), True)

    def test_missing_and_invalid_are_not_zero(self):
        for text in ("", "# TYPE llamacpp:requests_processing gauge", engine.QUEUED + " 0",
                     engine.ACTIVE + "_total 0", engine.ACTIVE + " 0#incompleto"):
            self.assertIsNone(engine.occupancy(text))
        for value in ("-1", "0.1", "1e-500", "1.0000000000000001", "NaN", "inf", "1x", "", "0 texto"):
            for name in (engine.ACTIVE, engine.QUEUED):
                with self.subTest(value=value, name=name):
                    self.assertIsNone(engine.occupancy(IDLE.decode() + name + " " + value))

    def test_transport_timeout_and_nonlocal_address(self):
        with patch("live_engine.http.client.HTTPConnection") as conn:
            self.assertIsNone(engine.busy("http://externo.example:80/v1"))
            conn.assert_not_called()
            conn.return_value.getresponse.side_effect = TimeoutError
            self.assertIsNone(engine.busy("http://127.0.0.1:12345/v1"))
            conn.assert_called_once_with("127.0.0.1", 12345, timeout=0.8)
            conn.return_value.close.assert_called_once()


class Engine(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.server.calls.append((self.command, self.path))
        status, body, extra = 200, self.server.catalog, 0
        if self.path == "/metrics":
            status, body, extra = self.server.response
            if self.server.first is not None:
                body, self.server.first = self.server.first, None
        self.send_response(status)
        if self.path == "/metrics":
            for name, value in self.server.extra_headers:
                self.send_header(name, value)
        if self.path == "/metrics" and self.server.chunked:
            self.send_header("Transfer-Encoding", "chunked")
        else:
            self.send_header("Content-Length", str(len(body) + extra))
        self.end_headers()
        if len(body) <= engine.LIMIT:
            self.wfile.write(body)

    def do_POST(self):
        self.server.calls.append((self.command, self.path))
        self.send_error(403)


class Entries(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.root, self.data = home / "root", home / "data"
        self.root.mkdir()
        self.env = dict(os.environ, HOME=str(home), CUSTODIA_DATA=str(self.data),
                        CUSTODIA_ROOT=str(self.root), PYTHONPATH=str(common.BASE))
        server = self.server = ThreadingHTTPServer(("127.0.0.1", 0), Engine)
        server.calls = []
        server.extra_headers = []
        server.chunked = False
        server.catalog = b'{"data":[{"id":"demo"}]}'
        server.response = (200, IDLE, 0)
        server.first = None
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, kwargs=dict(poll_interval=0.05), daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/v1"
        variants = {name: dict(body=dict(reasoning_effort=name)) for name in ("low", "high")}
        provider = dict(options=dict(baseURL=url), models=dict(demo=dict(variants=variants)))
        common.save(home / ".config/opencode/opencode.json", dict(provider=dict(local=provider)))
        self.conf = dict(common.DEFAULT, auto=False, endpoint=url, model="local/demo", reasoning_policy="adaptive")
        common.save(self.data / "motor.json", self.conf)
        self.reports = [self.data / name for name in ("live.json", "live-queue.json")]
        for report in self.reports:
            report.write_bytes(b'{"anterior":true}\n')

    def check_exit(self, entry, reason):
        self.server.calls.clear()
        result = subprocess.run(entry, cwd=common.BASE, env=self.env, capture_output=True, text=True, timeout=15)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, output)
        self.assertIn(reason, output)
        self.assertNotIn("Traceback", output)
        if entry == ENTRIES[2]:
            self.assertIn("sin recomendación", output)
            self.assertNotIn("Recomendación:", output)
        for report in self.reports:
            self.assertEqual(report.read_bytes(), b'{"anterior":true}\n')
        self.assertLessEqual(set(self.server.calls), {("GET", "/metrics"), ("GET", "/v1/models")})

    def test_active_queued_or_unknown_blocks_every_entry(self):
        for entry in ENTRIES:
            for body, reason in ((BUSY, "Motor ocupado"), (IDLE + WAITING, "Motor ocupado"),
                                 (b"", "Ocupación desconocida"), (IDLE + b"llamacpp:requests_deferred -1",
                                                                  "Ocupación desconocida")):
                with self.subTest(entry=entry[-1], body=body):
                    self.server.response = (200, body, 0)
                    self.check_exit(entry, reason)
                    self.assertEqual(self.server.calls, [("GET", "/v1/models"), ("GET", "/metrics")])

    def test_incomplete_oversize_or_failed_metrics(self):
        for response in ((200, IDLE, 20), (200, IDLE + b" " * engine.LIMIT, 0), (404, IDLE, 0),
                         (200, IDLE + b"\xff", 0)):
            self.server.response = response
            self.check_exit(ENTRIES[2], "Ocupación desconocida")

    def test_conflicting_lengths_cannot_hide_queued_requests(self):
        self.server.response = (200, IDLE + WAITING, 0)
        self.server.extra_headers = [("Content-Length", str(len(IDLE)))]
        for entry in ENTRIES:
            self.check_exit(entry, "Ocupación desconocida")
            self.assertEqual(self.server.calls, [("GET", "/v1/models"), ("GET", "/metrics")])
        self.server.extra_headers = [("Transfer-Encoding", "chunked")]
        self.check_exit(ENTRIES[2], "Ocupación desconocida")

    def test_partial_chunk_size_is_not_a_terminator(self):
        self.server.chunked = True
        first = b"1f\r\n" + IDLE + b"\r\n"
        second = b"01d\r\n" + WAITING + b"\r\n"
        end = b"0\r\n\r\n"
        self.server.response = (200, first + end, 0)
        self.check_exit(ENTRIES[2], "NO ESTÁ IMPLEMENTADO")
        for entry in ENTRIES:
            for suffix, reason in ((second + end, "Motor ocupado"), (b"0", "Ocupación desconocida"),
                                   (end[:-1], "Ocupación desconocida")):
                self.server.response = (200, first + suffix, 0)
                self.check_exit(entry, reason)
                self.assertEqual(self.server.calls, [("GET", "/v1/models"), ("GET", "/metrics")])

    def test_invalid_or_oversize_chunks_are_not_free(self):
        self.server.chunked = True
        for body in (b"1f\r\n" + IDLE + b"xx0\r\n\r\n", b"1f\r\n" + IDLE + b"\r\n01d\r\n",
                     b"1f\r\n" + IDLE + b"\r\n-0\r\n\r\n", b"80001\r\n"):
            self.server.response = (200, body, 0)
            self.check_exit(ENTRIES[2], "Ocupación desconocida")

    def test_distinct_lock_model_and_executor_diagnostics(self):
        self.check_exit(ENTRIES[2], "NO ESTÁ IMPLEMENTADO")
        self.server.catalog = b'{"data":[]}'
        for entry in ENTRIES:
            self.check_exit(entry, "no está disponible")
            self.assertEqual(self.server.calls, [("GET", "/v1/models")])
            for target in (self.root, self.data / "server.lock"):
                with common.lock(target, target != self.root):
                    self.check_exit(entry, "Bloqueo local")
                    self.assertFalse(self.server.calls)

    def test_occupation_changes_before_claim_and_on_relaunch(self):
        self.server.response = (200, BUSY, 0)
        for entry in ENTRIES[:2]:
            for _ in range(2):
                self.server.first = IDLE
                self.check_exit(entry, "Motor ocupado")
                self.assertGreaterEqual(self.server.calls.count(("GET", "/metrics")), 2)
                with common.lock(self.root, False), common.lock(self.data / "server.lock"):
                    pass

    def test_locks_cover_a_simulated_turn_and_release_on_exit(self):
        def check_locks():
            for path in (self.root, self.data / "server.lock"):
                with self.assertRaises(common.Occupied), common.lock(path, False):
                    self.fail("Se obtuvo un bloqueo reservado")

        def interrupt(project):
            check_locks()
            raise engine.Unavailable("Turno interrumpido")

        with patch.dict(os.environ, self.env), patch.object(common, "ROOT", self.root), \
                patch.object(common, "DATA", self.data):
            with engine.reservation():
                check_locks()
                self.assertTrue(engine.available(self.conf)["ok"])
            with patch.object(live, "settings", return_value=self.conf), \
                    patch.object(live.Office, "execute", side_effect=interrupt), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(engine.Unavailable, "Turno interrumpido"):
                    live.run()
            with engine.reservation():
                check_locks()

    def test_queue_rechecks_a_resumed_session_before_claim(self):
        with patch.dict(os.environ, self.env), patch.object(common, "ROOT", self.root), \
                patch.object(common, "DATA", self.data), engine.reservation():
            office = live_queue.LiveOffice(self.root, self.data, self.conf)
            office.items = [dict(status="queued", tasks=[dict(resume=True)])]
            self.server.response = (200, BUSY, 0)
            with patch.object(live_queue.Office, "claim") as claim:
                self.assertIsNone(office.claim("local"))
                claim.assert_not_called()
            self.assertTrue(office.stop.is_set())
            self.assertIn("Motor ocupado", str(office.unavailable))
