import copy
import json
import threading
import unittest
from unittest.mock import patch

from test_core import Base, repo, write_spec

from core import office, sandbox, telemetry
from core.common import git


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
            conf = dict(model="sintetico/prueba", rotate=40000, internet=False)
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
                self.assertIsNone(probe.first)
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


class Productivity(Base):
    def setUp(self):
        super().setUp()
        self.clock = Clock()
        timing = patch("core.office.time.monotonic_ns", self.clock)
        timing.start()
        self.addCleanup(timing.stop)
        calendar = patch("core.office.now", side_effect=lambda: 1_798_000_000_000 + self.clock() // telemetry.NS_PER_MS)
        calendar.start()
        self.addCleanup(calendar.stop)

    def run_turn(self, result, seconds=0, usage=None, **extra):
        snapshot = self.claim()
        self.assertIsNotNone(snapshot)
        activity = self.o.busy[snapshot["id"]]["activity"]
        with activity.measure_agent():
            start = self.clock()
            self.clock.seconds += seconds
            if usage is not None and activity.turn.enabled:
                activity.request(True)
                activity.count(usage, (start, start, self.clock()))
        self.done(snapshot, result, **extra)
        return snapshot

    def public(self, pid):
        return next(p for p in self.o.snapshot()["projects"] if p["id"] == pid)["stats"].get("productivity")

    def test_cost_and_first_review_use_effective_approval_and_keep_failed_turns(self):
        pid = self.create()
        self.item(pid)["tasks"][0]["weight"] = 2
        self.o.change(dict(action="append", id=pid, tasks=[dict(title="Segunda", accept="Funciona", weight=4)]))
        turns = ("OK", "OK", "OK", "FAIL", "OK", "QA_GATE", "OK", "OK")
        for i, result in enumerate(turns):
            self.run_turn(result, 675, dict(prompt=500 if i == 0 else 400, cached=100 if i == 0 else 0,
                                          completion=75) if i < 7 else dict(prompt=200, completion=75))
        data = self.public(pid)
        self.assertEqual((data["approved"], data["weight"], data["first"], data["eligible_first"]), (2, 6, 1, 2))
        self.assertEqual(data["ratios"],
                         dict(weight_hour=4, minutes=45, input=1500, output=300, first_pct=50, fixes=1, dirty_pct=0))
        self.assertEqual(data["QA"]["turns"], 4)
        self.assertTrue(all("productivity_cycle" not in t for t in self.item(pid)["tasks"]))

    def test_dirty_pct_counts_the_third_discard_but_excludes_fail(self):
        pid = self.create()
        changes = office.Changes([office.Change("producto.py", "producto")])
        changes.total = 1
        self.run_turn("OK")
        self.run_turn("FAIL", 10, dict(completion=20))
        self.run_turn("OK")
        self.run_turn("STOP", 10, dict(completion=50))
        for _ in range(3):
            self.run_turn("QA_DIRTY", 10, dict(completion=10), qa_changes=changes, qa_verdict="OK")
        data = self.public(pid)
        self.assertEqual(self.item(pid)["tasks"][0]["status"], "blocked")
        self.assertEqual((data["approved"], data["QA"]["output"], data["dirty_out"]), (0, 100, 30))
        self.assertEqual(data["ratios"]["dirty_pct"], 30)

    def test_qa_coverage_is_independent_of_global_output_coverage(self):
        for dev_counts in (True, False):
            with self.subTest(dev_counts=dev_counts):
                pid = self.create(name="cobertura-" + str(dev_counts))
                self.run_turn("OK", 15, dict(prompt=0, completion=20) if dev_counts else dict(prompt=0))
                self.run_turn("FAIL", 15, dict(prompt=0) if dev_counts else dict(prompt=0, completion=20))
                data = self.public(pid)
                self.assertEqual((data["DEV"]["known_out"] + data["QA"]["known_out"],
                                  data["DEV"]["requests"] + data["QA"]["requests"]), (1, 2))
                self.assertEqual((data["QA"]["known_out"], data["QA"]["requests"]), (int(not dev_counts), 1))
                self.assertEqual(data["ratios"]["dirty_pct"], None if dev_counts else 0)
                self.assertEqual(data["ratios"]["weight_hour"], 0)
                for key in ("minutes", "input", "output", "first_pct", "fixes"):
                    self.assertIsNone(data["ratios"][key])
                self.o.change(dict(action="pause", id=pid))

    def test_incomplete_approved_usage_and_open_turns(self):
        pid = self.create()
        self.run_turn("OK", 15, dict(prompt=0))
        review = self.claim()
        with self.o.busy[pid]["activity"].measure_agent():
            activity = self.o.busy[pid]["activity"]
            start = self.clock()
            activity.request(True)
            self.clock.seconds += 15
            activity.count(dict(prompt=0, completion=20), (start, start, self.clock()))
            data = self.public(pid)
            self.assertEqual((data["QA"]["requests"], data["approved"]), (0, 0))
        self.done(review, "OK")
        ratios = self.public(pid)["ratios"]
        self.assertEqual(ratios["input"], 0)
        self.assertIsNone(ratios["output"])
        self.assertEqual(ratios["dirty_pct"], 0)

    def test_watch_is_excluded(self):
        pid = self.o.change(dict(action="create", name="Vigilancia", folder="vigilancia",
                                 mode="watch", goal="Plan de vigilancia"))
        self.o.change(dict(action="resume", id=pid))
        self.run_turn("OK", 20)
        self.assertIsNone(self.public(pid))

    def test_duplicate_rotation_bounded_state_and_legacy_statistics(self):
        comparison = self.create(name="control")
        with patch("core.office.record_productivity"):
            self.run_turn("STOP", 1)
        control = copy.deepcopy(self.item(comparison)["stats"])
        self.o.change(dict(action="pause", id=comparison))
        pid = self.create()
        self.assertIsNone(self.public(pid))
        snapshot = self.run_turn("STOP", 1)
        data = copy.deepcopy(self.item(pid)["stats"]["productivity"])
        self.done(snapshot, "OK")
        self.assertEqual({key: value for key, value in self.item(pid)["stats"].items() if key != "productivity"}, control)
        self.assertEqual(self.item(pid)["tasks"][0]["phase"], self.item(comparison)["tasks"][0]["phase"])
        for sequence in range(1001):
            office.record(self.item(pid), "run", str(sequence))
        self.o.persist()
        self.load()
        self.assertEqual(self.item(pid)["stats"]["productivity"], data)
        self.assertEqual(data["DEV"]["turns"], 1)
        events = [event["text"] for event in self.item(pid)["events"]]
        self.assertEqual(events, [str(sequence) for sequence in range(1, 1001)])
        for _ in range(999):
            self.run_turn("STOP")
        self.load()
        updated = self.item(pid)["stats"]["productivity"]
        self.assertEqual(updated["DEV"]["turns"], 1000)
        self.assertEqual(updated.keys(), data.keys())
        self.assertEqual(updated["DEV"].keys(), data["DEV"].keys())
        for key in office.PRODUCTIVITY_PHASES:
            self.assertTrue(all(telemetry.valid_count(v) for v in updated[key].values()))
        self.assertTrue(all(telemetry.valid_count(updated[k]) for k in office.PRODUCTIVITY_TOTALS))

    def test_corruption_starts_new_period_and_preexisting_qa_is_not_first(self):
        pid = self.create()
        self.run_turn("OK")
        task = self.item(pid)["tasks"][0]
        self.assertTrue(task["productivity_cycle"]["complete"])
        self.item(pid)["stats"]["productivity"]["QA"]["output"] = "texto ajeno"
        self.assertIsNone(self.public(pid))
        self.o.persist()
        self.load()
        self.assertIsNone(self.public(pid))
        self.run_turn("OK")
        data = self.public(pid)
        self.assertEqual((data["approved"], data["eligible_first"]), (1, 0))
        self.assertIsNone(data["ratios"]["first_pct"])
        self.assertTrue(all("productivity_cycle" not in t for t in self.item(pid)["tasks"]))

    def test_manual_criterion_edit_invalidates_cycle_but_preserves_approval(self):
        pid = self.create()
        self.run_turn("OK")
        self.o.change(dict(action="pause", id=pid))
        self.o.change(dict(action="edit", id=pid, task="T001", accept="Criterio cambiado", check="true"))
        self.o.change(dict(action="resume", id=pid))
        self.run_turn("OK")
        self.run_turn("OK")
        data = self.public(pid)
        self.assertEqual((data["approved"], data["eligible_first"], data["first"]), (1, 0, 0))

    def test_sdd_reopening_counts_again_and_audit_is_excluded(self):
        work = self.root / "sdd"
        rows = [dict(id="T001", title="Base", requirements=["RF-001", "RF-002"], depends=[], weight=2, accept=["Antes"])]
        write_spec(work, rows)
        repo(work)
        pid = self.o.change(dict(action="create", name="SDD", mode="spec", location="existing", path=str(work)))
        self.o.change(dict(action="resume", id=pid))
        self.run_turn("OK")
        self.run_turn("OK")
        self.run_turn("OK", 60)
        self.assertEqual(self.public(pid)["QA"]["turns"], 1)
        rows[0]["accept"] = ["Después"]
        write_spec(work, rows)
        git(work, "commit", "-qam", "Ajustar criterio")
        self.o.change(dict(action="reload", id=pid))
        self.o.change(dict(action="resume", id=pid))
        self.run_turn("OK")
        self.run_turn("OK")
        self.run_turn("OK", 60)
        data = self.public(pid)
        self.assertEqual((data["approved"], data["weight"], data["first"], data["QA"]["active_ms"]), (2, 4, 2, 0))
