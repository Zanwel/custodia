import json
import threading
import unittest
from unittest.mock import patch

from test_core import Base

from core import office, sandbox, telemetry


class Clock:
    def __init__(self):
        self.seconds = 0

    def __call__(self):
        return int(self.seconds * 1000) * telemetry.NS_PER_MS


def delta(**fields):
    return b"data: " + json.dumps(dict(choices=[dict(delta=fields)])).encode() + b"\n\n"


class Intervals(Base):
    def test_review_with_two_independent_check_attempts(self):
        pid = self.create()
        self.done(self.claim(), "OK")
        clock = Clock()
        copy_repository = office.copy_repository

        def copy(*args):
            clock.seconds += 4 if args[1].name == "review" else 3
            copy_repository(*args)

        def invoke(*args):
            clock.seconds += 60
            return dict(result="OK")

        def check(folder, *args):
            if folder.name == "gate-1":
                clock.seconds += 15
                raise sandbox.CheckFailed("Primera comprobación")
            clock.seconds += 5

        with patch("core.office.time.monotonic_ns", clock):
            review = self.claim()
            lease = self.o.busy[pid]
            with (patch("core.office.copy_repository", side_effect=copy),
                  patch("core.office.sandbox.invoke", side_effect=invoke),
                  patch("core.office.sandbox.check", side_effect=check)):
                outcome = self.o.execute(review)
            clock.seconds = 100
            self.o.finish(review, outcome)

        self.assertEqual(self.item(pid)["status"], "done")
        row = lease["measurement"]
        keys = ("active_ms", "copy_ms", "agent_ms", "check_ms", "retry_ms", "git_ms", "other_ms", "attempts")
        self.assertEqual(tuple(row[key] for key in keys), (100000, 10000, 60000, 15000, 5000, 0, 10000, 2))
        self.assertEqual(row["split_turns"], 0)


class InferenceIntervals(unittest.TestCase):
    def test_invoke_counts_reply_tool_events(self):
        def run(*args, **kwargs):
            reply = args[3]
            reply.feed(b'{"type":"tool_use","part":{"tool":"read","state":{"input":{"file":"a"}}}}')
            reply.feed(b'{"type":"tool_use","part":{"tool":"read","state":{"input":{"file":"b"}}}}')
            raise sandbox.Stop()

        with (patch("core.sandbox.gateway"), patch("core.sandbox.isolated"),
              patch("core.sandbox.run", side_effect=run)):
            activity = sandbox.Activity(turn=telemetry.Turn(True))
            conf = dict(model="sintetico/prueba", rotate=40000)
            with activity.measure_agent():
                outcome = sandbox.invoke(None, None, conf, "Revisión", "T001", threading.Event(), activity=activity)
        row = activity.measurement(telemetry.time.monotonic_ns())
        self.assertEqual(outcome["result"], "STOP")
        self.assertEqual(row["tools"], 2)

    def test_metadata_empty_deltas_and_repeated_usage(self):
        clock = Clock()
        with patch("core.telemetry.time.monotonic_ns", clock):
            activity = sandbox.Activity(turn=telemetry.Turn(True))
            with activity.measure_agent():
                clock.seconds = 5
                probe = telemetry.Stream(None, measure=True)
                activity.request(True)
                clock.seconds = 6
                probe.feed(delta(role="assistant", content="", reasoning_metadata="info"))
                probe.feed(delta(tool_calls=[dict(id="meta", function=dict(name="", arguments=""))]))
                self.assertIsNotNone(probe.first)
                self.assertIsNone(probe.first_useful)
                clock.seconds = 17
                probe.feed(b'data: {"choices":[\r\n')
                probe.feed(b': comentario\r\ndata: {"delta":{"reasoning_content":"Texto"}}]}\r\n')
                self.assertIsNone(probe.first_useful)
                probe.feed(b"\r\n")
                clock.seconds = 18
                probe.feed(delta(content="Más texto"))
                usage = b'data: {"usage":{"prompt_tokens":50,"completion_tokens":0,"prompt_tokens_details":{"cached_tokens":30}}}\n'
                probe.feed(usage + usage)
                clock.seconds = 50
                activity.count(probe.stats(), probe.measured_interval())
                clock.seconds = 60
            row = activity.measurement(clock())
        self.assertEqual((row["wait_first_ms"], row["generation_ms"], row["outside_ms"]), (12000, 33000, 15000))
        self.assertEqual((row["split_turns"], row["requests"], row["known_in"], row["known_out"]), (1, 1, 1, 1))
        self.assertEqual((row["input"], row["output"], row["agent_ms"], row["active_ms"]), (20, 0, 60000, 60000))

    def test_text_reasoning_and_function_calls(self):
        for fields in (dict(content="x"), dict(reasoning="x"),
                       dict(tool_calls=[dict(function=dict(name="x"))]),
                       dict(tool_calls=[dict(function=dict(arguments="{"))])):
            with self.subTest(fields=fields):
                probe = telemetry.Stream(None, measure=True)
                probe.feed(delta(**fields))
                self.assertIsNotNone(probe.first_useful)

    def test_sse_line_endings_and_initial_utf8_marker(self):
        for ending in (b"\r", b"\n", b"\r\n"):
            with self.subTest(ending=ending):
                probe = telemetry.Stream(None, measure=True)
                first, _, _ = delta(content="Texto").partition(b"\n")
                event = b"\xef\xbb\xbf" + first + ending * 2
                for byte in event:
                    probe.feed(bytes([byte]))
                self.assertIsNotNone(probe.first_useful)

    def test_large_unclosed_sse_event_only_disables_the_timing_split(self):
        probe = telemetry.Stream(None, measure=True)
        with patch("core.telemetry.MEASURE_EVENT_LIMIT", 128):
            for _ in range(100):
                probe.feed(b"data: " + b"a" * 50 + b"\n")
            self.assertIsNone(probe.measure_event)
            self.assertEqual(len(probe.measure_line), 0)
            self.assertIsNone(probe.first_useful)
            probe.feed(delta(content="Texto"))
            probe.feed(b'data: {"usage":{"prompt_tokens":12,"completion_tokens":8}}\n\n')
        self.assertIsNone(probe.first_useful)
        self.assertIsNotNone(probe.first)
        self.assertEqual(probe.stats()["completion"], 8)

    def test_missing_first_overlap_and_request_outside_invoke(self):
        for intervals in ([(1, None, 2)], [(1, 2, 4), (3, 5, 6)], [(-1, 1, 6)]):
            with self.subTest(intervals=intervals):
                clock = Clock()
                with patch("core.telemetry.time.monotonic_ns", clock):
                    activity = sandbox.Activity(turn=telemetry.Turn(True))
                    with activity.measure_agent():
                        for start, first, end in intervals:
                            activity.request(True)
                            activity.count(dict(completion=7),
                                           (start * 10**9, first * 10**9 if first is not None else None, end * 10**9))
                        clock.seconds = 7
                    row = activity.measurement(clock())
                self.assertEqual(row["split_turns"], 0)
                self.assertEqual(row["requests"], len(intervals))
                self.assertEqual(row["known_in"], 0)
                self.assertEqual(row["output"], 7 * len(intervals))

    def test_exception_and_late_request(self):
        clock = Clock()
        with patch("core.telemetry.time.monotonic_ns", clock):
            activity = sandbox.Activity(turn=telemetry.Turn(True))
            with self.assertRaises(RuntimeError), activity.measure_agent():
                activity.request(True)
                activity.count(dict(completion=2), (0, 1, 2))
                activity.request(True)
                clock.seconds = 10
                raise RuntimeError("Falló el agente")
            activity.count(dict(completion=5), (3, 4, clock()))
            row = activity.measurement(clock())
        self.assertEqual((row["agent_ms"], row["requests"], row["output"], row["split_turns"]), (10000, 1, 2, 0))
        self.assertEqual(activity.tokens_out, 7)
