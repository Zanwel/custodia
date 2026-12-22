"""Velocidades del momento, con un servidor simulado que se comporta como llama.cpp."""

import json
import re
import socket
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from core import sandbox, telemetry
from core.common import BASE, DEFAULT


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def event(**data):
    return b"data: " + json.dumps(data).encode() + b"\n\n"


def text(tokens, ms, prompt=8000, prompt_ms=4000, cache=1000):
    """Fragmento de llama.cpp con timings_per_token: recuentos y tiempos acumulados."""
    return event(choices=[dict(delta=dict(content="x"))], timings=dict(
        prompt_n=prompt, prompt_ms=prompt_ms, prompt_per_second=prompt / prompt_ms * 1000, cache_n=cache,
        predicted_n=tokens, predicted_ms=ms, predicted_per_second=tokens / ms * 1000 if ms else 1e6))


def progress(processed, ms, total=8000, cache=1000):
    """Progreso de la entrada: llega con el rol, contenido nulo y tiempos sin tokens generados."""
    done = processed - cache
    return event(choices=[dict(delta=dict(role="assistant", content=None))],
                 prompt_progress=dict(total=total, cache=cache, processed=processed, time_ms=ms),
                 timings=dict(prompt_n=done, prompt_ms=ms, prompt_per_second=done / ms * 1000 if ms else 0,
                              cache_n=cache, predicted_n=0, predicted_ms=0.0, predicted_per_second=0.0))


class Timed(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.enterContext(patch("core.telemetry.time.monotonic", self.clock))
        self.meter = telemetry.Meter()
        self.meter.port = 1

    def open(self, activity=None):
        stream = telemetry.Stream(self.meter, activity and activity.observe, progress=activity and activity.progress,
                                  writing=activity and activity.speed.generating)
        self.meter.begin(stream.period, stream)
        if activity:
            activity.request()
        return stream

    def close(self, stream, activity=None):
        stats = stream.stats()
        if activity:
            activity.done()
        self.meter.end(stats, stream.period, stream)
        if activity:
            activity.count(stats)
        return stats

    def generate(self, stream, speed, seconds, start=(0, 0.0)):
        tokens, ms = start
        for _ in range(round(speed * seconds)):
            tokens, ms = tokens + 1, ms + 1000 / speed
            self.clock.now += 1 / speed
            stream.feed(text(tokens, ms))
        return tokens, ms

    def sample(self, prompt=0, prompt_s=0.0, decode=0, decode_s=0.0):
        row = dict(prompt=prompt, prompt_s=prompt_s, decode=decode, decode_s=decode_s, busy=None)
        with patch("core.telemetry.scrape", return_value=row):
            self.meter.sample()


class Moment(Timed):
    def test_decode_follows_the_recent_speed(self):
        for before, after in ((100, 50), (10, 4), (50, 400)):
            with self.subTest(before=before, after=after):
                stream = self.open()
                state = self.generate(stream, before, 6)
                self.assertAlmostEqual(self.meter.snapshot()["now"]["decode"], before, delta=before * 0.01)
                self.generate(stream, after, 2.3, state)
                snap = self.meter.snapshot()
                self.assertAlmostEqual(snap["now"]["decode"], after, delta=after * 0.02)
                self.assertTrue(snap["fresh"]["decode"])
                self.close(stream)

    def test_prefill_follows_the_progress_until_the_first_text(self):
        activity = sandbox.Activity()
        stream = self.open(activity)
        stream.feed(progress(1000, 0))
        self.assertIsNone(activity.telemetry()["speed"]["prefill"])
        self.clock.now += 0.5
        stream.feed(progress(2000, 500))
        for data in (self.meter.snapshot(), activity.telemetry()["speed"]):
            row = data.get("now", data)
            self.assertAlmostEqual(row["prefill"], 2000)
            self.assertIsNone(row["decode"])
            self.assertEqual((data["phase"], data["fresh"]), ("prefill", dict(prefill=True, decode=False)))
        # Un solo punto dentro de la ventana usa también el anterior.
        self.clock.now += 5
        stream.feed(progress(7000, 5500))
        self.assertAlmostEqual(self.meter.snapshot()["now"]["prefill"], 5000 / 5)
        # Con puntos cada cinco segundos, sigue viva durante el doble y no más.
        self.clock.now += 9
        self.assertTrue(self.meter.snapshot()["fresh"]["prefill"])
        self.clock.now += 1.5
        self.assertFalse(self.meter.snapshot()["fresh"]["prefill"])
        stream.feed(text(1, 0.0))
        snap = self.meter.snapshot()
        self.assertEqual((snap["phase"], snap["fresh"]["prefill"]), ("decode", False))
        self.assertAlmostEqual(activity.telemetry()["speed"]["prefill"], 2000)

    def test_sessions_add_up(self):
        a, b = self.open(), self.open()
        for n in range(1, 121):
            self.clock.now += 0.05
            a.feed(text(2 * n, 50 * n))
            b.feed(text(3 * n, 50 * n))
        self.assertAlmostEqual(self.meter.snapshot()["now"]["decode"], 100, delta=1)
        self.close(a)
        self.assertAlmostEqual(self.meter.snapshot()["now"]["decode"], 60, delta=1)

    def test_a_reading_expires_without_data(self):
        activity = sandbox.Activity()
        stream = self.open(activity)
        self.generate(stream, 50, 3)
        self.clock.now += 40
        speed = activity.telemetry()["speed"]
        self.assertEqual((speed["fresh"]["decode"], round(speed["age"]["decode"])), (False, 40))
        self.close(stream, activity)
        self.clock.now += 40
        speed = activity.telemetry()["speed"]
        self.assertAlmostEqual(speed["decode"], 50, delta=1)
        self.assertAlmostEqual(speed["prefill"], 2000)
        self.assertEqual((speed["phase"], speed["streaming"], speed["fresh"]), (None, False, dict(prefill=False, decode=False)))
        self.assertGreater(speed["age"]["prefill"], speed["age"]["decode"])
        self.assertEqual(self.meter.snapshot()["age"], speed["age"])

    def test_only_a_speed_without_counts(self):
        stream = self.open()
        stream.feed(event(choices=[], timings=dict(prompt_per_second=1500.0, predicted_per_second=60.0)))
        snap = self.meter.snapshot()
        self.assertEqual((snap["now"], snap["fresh"]["decode"]), (dict(prefill=1500, decode=60), True))
        stats = self.close(stream)
        self.assertEqual((stats["prefill"], stats["decode"]), (1500, 60))


class Small(Timed):
    def test_tiny_requests_do_not_move_anything(self):
        for metrics in (False, True):
            with self.subTest(metrics=metrics):
                self.setUp()
                count = dict(prompt=0, prompt_s=0.0, decode=0, decode_s=0.0)
                step = (lambda **k: (count.update({x: count[x] + v for x, v in k.items()}), self.sample(**count))) if metrics else (lambda **k: None)
                step()
                activity = sandbox.Activity()
                stream = self.open(activity)
                self.generate(stream, 50, 3)
                self.close(stream, activity)
                step(prompt=8000, prompt_s=4.0, decode=150, decode_s=3.0)
                before = self.meter.snapshot()
                self.assertAlmostEqual(before["now"]["prefill"], 2000)
                for prompt, predicted in ((dict(prompt_n=1, prompt_ms=30.958, prompt_per_second=32.3),
                                           dict(predicted_n=1, predicted_ms=0.0, predicted_per_second=1e6)),) * 3:
                    stream = self.open(activity)
                    stream.feed(event(choices=[dict(delta=dict(content="x"))], timings=dict(prompt, cache_n=9000, **predicted)))
                    self.close(stream, activity)
                    step(prompt=1, prompt_s=0.031, decode=1)
                for wait in (0, 1, 3, 3):
                    self.clock.now += wait
                    step()
                    snap = self.meter.snapshot()
                    for key in ("now", "avg", "peak"):
                        for kind in telemetry.KINDS:
                            self.assertAlmostEqual(snap[key][kind], before[key][kind], delta=before[key][kind] * 0.001)
                self.assertFalse(any(snap["fresh"].values()))
                totals = {}
                activity.add_totals(totals)
                self.assertEqual((totals["inference"]["requests"], totals["inference"]["prefill"]["count"]), (4, 1))

    def test_weighted_average(self):
        activity = sandbox.Activity()
        for tokens, ms in ((1000, 1000), (9000, 3000)):
            stream = self.open(activity)
            stream.feed(text(50, 1000, prompt=tokens, prompt_ms=ms))
            self.close(stream, activity)
        self.assertAlmostEqual(self.meter.snapshot()["avg"]["prefill"], 2500)
        old = dict(count=2, total=700, peak=400)
        stats = dict(inference=dict(prefill=dict(old), decode=dict(old)))
        self.assertEqual(self.shown(stats)["prefill"], 350)
        activity.add_totals(stats)
        self.assertEqual({k: stats["inference"]["prefill"][k] for k in ("count", "tokens", "ms")}, dict(count=4, tokens=10000, ms=4000))
        self.assertAlmostEqual(self.shown(stats)["prefill"], 2500)
        json.dumps(stats)

    def shown(self, stats):
        """La media que calcula el panel a partir de lo guardado."""
        line = re.search(r"const mean = \(s\) => (.+);", (BASE / "web/app.js").read_text())[1]
        code = f"const o={{}};for(const [k,s] of Object.entries({json.dumps(stats['inference'])}))o[k]={line};console.log(JSON.stringify(o))"
        return json.loads(subprocess.run(["node", "-e", code], check=True, capture_output=True, text=True).stdout)

    def test_without_server_timings(self):
        activity = sandbox.Activity()
        stream = self.open(activity)
        self.clock.now += 1
        stream.feed(event(choices=[dict(delta=dict(role="assistant", content=""))]))
        self.assertEqual((self.meter.snapshot()["phase"], activity.telemetry()["speed"]["phase"]), ("prefill", "prefill"))
        self.clock.now += 3
        for i in range(41):
            stream.feed(event(choices=[dict(delta=dict(content="x"))]))
            self.assertEqual((self.meter.snapshot()["phase"], activity.telemetry()["speed"]["phase"]), ("decode", "decode"))
            self.clock.now += 0.1 if i < 40 else 5
        stream.feed(event(choices=[], usage=dict(prompt_tokens=9000, completion_tokens=41, prompt_tokens_details=dict(cached_tokens=1000))))
        stats = self.close(stream, activity)
        self.assertAlmostEqual(stats["prefill"], 8000 / 4)
        self.assertAlmostEqual(stats["decode"], 40 / 4)


class Counters(Timed):
    """llama.cpp solo suma los tokens generados a /metrics cuando termina la petición."""

    def test_counters_that_jump_at_the_end(self):
        self.sample()
        stream, state = self.open(), (0, 0.0)
        for _ in range(8):
            state = self.generate(stream, 50, 1, state)
            self.sample(prompt=8000, prompt_s=4.0)
        self.close(stream)
        self.clock.now += 1
        self.sample(8000, 4.0, 400, 8.0)
        self.clock.now += 3
        self.sample(8000, 4.0, 400, 8.0)
        snap = self.meter.snapshot()
        live = [r[2] for r in snap["history"]]
        self.assertIsNone(live[0])
        for value in live[1:9]:
            self.assertAlmostEqual(value, 50, delta=1)
        self.assertEqual(live[9:], [None, None])
        self.assertAlmostEqual(snap["peak"]["decode"], 50, delta=1)
        self.assertEqual((snap["source"], snap["fresh"]["decode"], snap["tokens"]["output"]), ("metrics", False, 400))

    def test_a_late_sample_does_not_attribute_the_jump_to_another_application(self):
        self.sample()
        stream = self.open()
        self.generate(stream, 50, 4)
        self.sample()
        self.close(stream)
        self.clock.now += 3
        self.sample(8000, 400.0, 200, 400.0)
        self.assertAlmostEqual(self.meter.snapshot()["now"]["decode"], 50, delta=1)

    def test_another_application(self):
        self.sample()
        self.clock.now += 3
        self.sample(1000, 0.5, 90, 3.0)
        snap = self.meter.snapshot()
        self.assertEqual((snap["now"], snap["fresh"]), (dict(prefill=2000, decode=30), dict(prefill=True, decode=True)))
        self.assertEqual(snap["history"][-1][1:], (2000, 30))
        # Entre dos muestras separadas tres segundos no se apaga; sin movimiento en la siguiente, sí.
        self.clock.now += 2.9
        self.assertTrue(self.meter.snapshot()["fresh"]["decode"])
        self.clock.now += 0.1
        self.sample(1000, 0.5, 90, 3.0)
        snap = self.meter.snapshot()
        self.assertEqual((snap["now"]["decode"], snap["fresh"]["decode"], snap["age"]["decode"]), (30, False, 3.0))
        self.assertEqual(snap["history"][-1][1:], (None, None))


    def test_the_engine_changes_after_a_request(self):
        """Un cambio de motor con peticiones recién terminadas o abiertas no rompe el muestreo."""
        for first in (True, False):
            for still_open in (True, False):
                with self.subTest(first=first, still_open=still_open):
                    self.setUp()
                    self.meter.target("http://127.0.0.1:18080/v1", "uno")
                    if first:
                        self.sample()
                    stream = self.open()
                    self.generate(stream, 50, 1)
                    if not still_open:
                        self.close(stream)
                    self.meter.target("http://127.0.0.1:18081/v1", "dos")
                    self.assertEqual(self.meter.snapshot()["target"], "18081 dos")
                    for n in range(4):
                        self.sample(1000 * n, 0.5 * n, 90 * n, 3.0 * n)
                        self.assertEqual(self.meter.snapshot()["source"], "metrics")
                        self.clock.now += 3
                    if still_open:
                        self.close(stream)
                    self.assertAlmostEqual(self.meter.snapshot()["now"]["decode"], 30)

    def test_a_request_that_ends_before_the_first_sample(self):
        self.close(self.open())
        for n in range(3):
            self.sample(1000 * n, 0.5 * n, 90 * n, 3.0 * n)
            self.clock.now += 3
        self.assertAlmostEqual(self.meter.snapshot()["now"]["decode"], 30)


class Strict(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        extra = [k for k in sandbox.PROGRESS_FIELDS if k in data]
        self.server.seen.append((bool(extra), data.get("reasoning_effort")))
        code = 200 if self.server.rule == "all" or (self.server.rule == "plain" and not extra) else self.server.code
        body = self.server.text + b"data: [DONE]\n\n" if code == 200 else b'{"error":"con campos"}' if extra else b'{"error":"sin campos"}'
        self.send_response(code)
        self.send_header("Content-Type", "text/event-stream" if code == 200 else "application/json")
        self.end_headers()
        self.wfile.write(body)


class Fields(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.server = self.enterContext(ThreadingHTTPServer(("127.0.0.1", 0), Strict))
        self.server.seen, self.server.rule, self.server.code, self.server.text = [], "all", 400, b""
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.shutdown)
        self.conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{self.server.server_port}/v1", model="otro/modelo", reasoning_effort="low")
        self.meter = telemetry.Meter()
        self.meter.target(self.conf["endpoint"], self.conf["model"])

    def ask(self, count, conf=None, activity=None, **extra):
        conf, out = conf or self.conf, []
        body = json.dumps(dict(dict(model=conf["model"].split("/", 1)[1], stream=True, messages=[]), **extra)).encode()
        with tempfile.TemporaryDirectory(dir=self.root) as tmp, sandbox.gateway(Path(tmp), conf, self.meter, activity) as relay:
            for _ in range(count):
                with socket.socket(socket.AF_UNIX) as c:
                    c.settimeout(5)
                    c.connect(str(relay / "local"))
                    c.sendall(b"POST /v1/chat/completions HTTP/1.0\r\nContent-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body)
                    with c.makefile("rb") as f:
                        out.append(f.read())
        seen, self.server.seen = self.server.seen, []
        return out, seen

    def test_any_server_receives_the_fields(self):
        self.assertEqual(self.ask(2)[1], [(True, "low")] * 2)
        self.assertEqual(self.ask(1, stream=False)[1], [(False, "low")])

    def test_the_first_text_ends_the_reading(self):
        # Sin tiempos del servidor, solo el texto indica que la sesión ha empezado a escribir.
        for text, calls in ((b"", 0), (b'data: {"choices":[{"delta":{"content":"hola"}}]}\n\n', 1)):
            self.server.text, activity = text, sandbox.Activity()
            with patch.object(activity.speed, "generating") as generating:
                self.ask(1, activity=activity)
            self.assertEqual(generating.call_count, calls)

    def test_listing_models_is_not_reading(self):
        activity = sandbox.Activity()
        with tempfile.TemporaryDirectory(dir=self.root) as tmp, sandbox.gateway(Path(tmp), self.conf, self.meter, activity) as relay:
            with patch.object(activity.speed, "begin") as begin, socket.socket(socket.AF_UNIX) as c:
                c.connect(str(relay / "local"))
                c.sendall(b"GET /v1/models HTTP/1.0\r\n\r\n")
                with c.makefile("rb") as f:
                    f.read()
        begin.assert_not_called()
        self.assertIsNone(activity.telemetry()["speed"])

    def test_a_strict_server_is_asked_once(self):
        for code in (400, 422):
            self.setUp()
            self.server.rule, self.server.code = "plain", code
            out, seen = self.ask(2)
            self.assertTrue(all(b" 200 " in x and b"error" not in x for x in out))
            self.assertEqual(seen, [(True, "low"), (False, "low"), (False, "low")])
            # La sesión siguiente lo recuerda hasta que cambie el modelo.
            self.assertEqual(self.ask(1)[1], [(False, "low")])
            other = dict(self.conf, model="otro/distinto")
            self.meter.target(other["endpoint"], other["model"])
            self.server.rule = "all"
            self.assertEqual(self.ask(1, other)[1], [(True, "low")])

    def test_a_rejected_request_keeps_asking(self):
        self.server.rule = "none"
        out, seen = self.ask(2)
        self.assertTrue(all(b" 400 " in x and b"sin campos" in x and b"con campos" not in x for x in out))
        self.assertEqual(seen, [(True, "low"), (False, "low")] * 2)

    def test_other_errors_are_not_repeated(self):
        self.server.rule, self.server.code = "none", 503
        self.assertEqual(self.ask(1)[1], [(True, "low")])


if __name__ == "__main__":
    unittest.main()
