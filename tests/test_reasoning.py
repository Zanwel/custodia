"""Política de esfuerzo y detección de generación prolongada. Sin inferencia real."""

import json
import unittest
from unittest.mock import patch

from test_core import Base, repo, write_spec

from core import reasoning, sandbox, spec
from core.common import DEFAULT, Fault, configured, settings, validate
from core.office import Office
from core.telemetry import Stream

ADAPTIVE = dict(DEFAULT, reasoning_policy="adaptive", reasoning_levels=["off", "low", "high", "xhigh"])


class Policy(Base):
    def setUp(self):
        super().setUp()
        self.o.conf = ADAPTIVE.copy()

    def turn(self, result, level, **extra):
        q = self.claim()
        self.assertIsNotNone(q)
        current = self.o.busy[q["id"]]
        self.assertEqual(current["conf"]["reasoning_effort"], level)
        self.assertEqual(q["reasoning"]["effort"], level)
        self.done(q, result, **extra)
        return q

    def restart(self):
        self.o = Office(self.root, self.state, self.o.conf)
        self.o.engine = dict(ok=True)

    def test_config_compatibility(self):
        with patch("core.common.DATA", self.state), patch("core.providers.profile_levels", return_value=["low", "high"]):
            (self.state / "motor.json").write_text(json.dumps(dict(model=DEFAULT["model"], endpoint=DEFAULT["endpoint"],
                                                                  window=65536, reasoning_effort="low")))
            self.assertEqual(settings()["reasoning_policy"], "configured")
            self.o = Office(self.root, self.state)
            self.o.change(dict(action="configure", reasoning_policy="adaptive"))
            self.assertEqual(settings()["reasoning_policy"], "adaptive")
            self.assertEqual(settings()["reasoning_effort"], "low")
            for bad in ("unknown", "", True, None, {}):
                with self.assertRaises(Fault):
                    self.o.change(dict(action="configure", reasoning_policy=bad))
            self.assertEqual(self.o.conf, settings())
            self.o.change(dict(action="configure", reasoning_policy="configured", reasoning_effort="auto"))
            self.assertEqual(settings()["reasoning_effort"], "auto")
            self.assertEqual(validate(DEFAULT)["reasoning_policy"], "configured")
            with patch("core.common.detected", return_value=dict(ADAPTIVE, reasoning_levels=["low"])):
                c = configured(dict(auto=True, reasoning_policy="adaptive", reasoning_effort="high"))
                self.assertEqual((c["reasoning_policy"], c["reasoning_effort"]), ("adaptive", "auto"))

    def test_discovery_rechecks_current_model_and_endpoint(self):
        with patch("core.common.DATA", self.state), patch("core.providers.profile_levels", return_value=["low", "high"]):
            (self.state / "motor.json").write_text(json.dumps(ADAPTIVE))
            self.o = Office(self.root, self.state)
            pid = self.create()
            self.o.engine = dict(ok=True)
            self.turn("GATE", "low")
            other = dict(ADAPTIVE, endpoint="http://127.0.0.1:41234/v1")
            with patch("core.providers.discover", return_value=[other]):
                self.o.change(dict(action="discover"))
            self.assertNotIn("adaptive", self.item(pid)["tasks"][0])
            self.assertEqual(self.turn("STOP", "auto")["reasoning"]["reason"], "unknown")
            with patch("core.providers.discover", return_value=[other, ADAPTIVE]):
                self.o.change(dict(action="discover"))
            self.turn("STOP", "low")

    def test_levels_and_roles(self):
        t = dict(phase="QA", audit=True)
        for levels, level in [([], "auto"), (["high"], "auto"), (["low"], "low"), (["low", "high"], "high")]:
            self.assertEqual(reasoning.decide(dict(ADAPTIVE, reasoning_levels=levels), t)["effort"], level)
        self.assertEqual(reasoning.decide(dict(ADAPTIVE, reasoning_effort="off"), None)["effort"], "off")
        self.assertEqual(reasoning.decide(dict(DEFAULT, reasoning_effort="off"), t)["effort"], "off")
        self.assertEqual(reasoning.decide(ADAPTIVE, t, rejected=True)["effort"], "auto")
        self.o.conf = dict(ADAPTIVE, reasoning_effort="off")
        pid = self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                                 agent="opencode", prompt="demo", start=True))
        q = self.claim()
        self.assertEqual(self.o.busy[pid]["conf"]["reasoning_effort"], "off")
        self.o.finish_docs(q, dict(result="STOP"))
        self.o.clouds["claude"] = True
        self.o.change(dict(action="document", id=pid, agent="claude"))
        q = self.o.claim("cloud")[1]
        self.assertIsNone(self.o.busy[pid]["decision"])
        self.o.finish_docs(q, dict(result="STOP"))

    def test_scale_and_partial_profiles(self):
        for weight in (1, 2, 3, 4, 5, 8):
            for phase in ("DEV", "FIX", "QA"):
                for visual in (False, True):
                    task = dict(weight=weight, phase=phase, visual=visual)
                    target = "xhigh" if weight >= 5 else "high" if visual or weight >= 3 or phase == "QA" else "low"
                    for levels in ([], ["high", "xhigh"], ["low"], ["low", "high"], ["low", "xhigh"],
                                   ["low", "high", "xhigh"]):
                        expected = target
                        if "low" not in levels:
                            expected = "auto"
                        elif target not in levels:
                            expected = "high" if "high" in levels else "low"
                        decision = reasoning.decide(dict(ADAPTIVE, reasoning_levels=levels), task)
                        self.assertEqual(decision["effort"], expected, (task, levels))
        self.assertEqual(reasoning.decide(ADAPTIVE, dict(phase="QA", audit=True))["effort"], "xhigh")

    def test_high_base_does_not_consume_first_failure_and_guide_preserves_escalation(self):
        task = dict(phase="DEV", weight=3)
        for reason in ("intermediate", "failure"):
            decision = reasoning.decide(ADAPTIVE, task)
            self.assertEqual((decision["effort"], decision["reason"]), ("high", reason))
            reasoning.quality(task, decision, "GATE")
        reasoning.intervene(task)
        guided = reasoning.decide(ADAPTIVE, task)
        self.assertEqual((guided["effort"], guided["reason"]), ("low", "refocus"))
        task["adaptive"].pop("guide")
        reasoning.quality(task, guided, "FAIL")
        raised = reasoning.decide(ADAPTIVE, task)
        self.assertEqual((raised["effort"], raised["reason"]), ("xhigh", "failures"))
        reasoning.quality(task, raised, "FAIL")
        self.assertEqual(reasoning.decide(ADAPTIVE, task)["reason"], "intermediate")

    def test_delivery_attempts_and_interruptions(self):
        pid = self.create()
        self.turn("GATE", "low")
        self.turn("SILENT", "high")
        self.turn("NOCHANGE", "high")
        self.turn("STOP", "xhigh")
        self.restart()
        self.turn("ROTATE", "xhigh")
        with patch("core.office.health", return_value=dict(ok=False)):
            self.turn("RETRY", "xhigh")
        self.o.change(dict(action="now", id=pid))
        self.turn("FAIL", "xhigh")
        self.turn("OK", "low")
        self.turn("OK", "high")
        self.assertNotIn("adaptive", self.item(pid)["tasks"][0])

    def test_second_rejection_raises_fix_only(self):
        self.create()
        levels = ["low", "high", "high", "high", "xhigh", "high"]
        phases = []
        for result, level in zip(("OK", "FAIL", "OK", "FAIL", "OK", "OK"), levels):
            phases.append(self.turn(result, level)["tasks"][0]["phase"])
        self.assertEqual(phases, ["DEV", "QA", "FIX", "QA", "FIX", "QA"])

    def test_watch_and_audit(self):
        pid = self.o.change(dict(action="create", mode="watch", folder="watch", name="Watch", goal="demo"))
        self.o.change(dict(action="resume", id=pid))
        self.turn("FAIL", "low")
        self.turn("OK", "high")
        self.assertNotIn("adaptive", self.item(pid)["tasks"][0])
        self.turn("DONE", "low")
        self.turn("OK", "xhigh")

    def test_sdd_audit_and_cost_of_approved_units(self):
        work = self.root / "plan"
        repo(work)
        write_spec(work)
        pid = self.o.change(dict(action="create", mode="spec", name="Plan", location="existing",
                                 path=str(work), baseline=True))
        p = self.item(pid)
        self.o.change(dict(action="resume", id=pid))
        for weight in (2, 3, 1):
            q = self.claim()
            self.assertEqual(q["reasoning"]["effort"], "high" if weight == 3 else "low")
            activity = self.o.busy[pid]["activity"]
            activity.count(dict(completion=19))
            self.done(q, "OK")
            before = p["stats"]["evaluation"]["approved"]
            self.turn("OK", "high")
            self.assertEqual(p["stats"]["evaluation"]["approved"], before + weight)
        self.assertEqual(self.turn("FAIL", "xhigh")["reasoning"]["reason"], "audit")
        self.turn("OK", "high")
        self.turn("OK", "xhigh")
        cost = p["stats"]["evaluation"]
        self.assertEqual((cost["generated"], cost["measured"], cost["approved"], cost["rejections"]), (57, 3, 7, 1))

    def test_cost_by_requested_level(self):
        pid = self.create()
        p = self.item(pid)

        def turn(result, level, outputs=()):
            q = self.claim()
            self.assertEqual(q["reasoning"]["effort"], level)
            for output in outputs:
                self.o.busy[pid]["activity"].count(dict(completion=output))
            self.done(q, result)
            return q

        turn("GATE", "low", (10, 0))
        q = turn("OK", "high", (None,))
        self.done(q, "OK")
        turn("FAIL", "high", (5, None))
        turn("OK", "high")
        turn("OK", "high")
        self.restart()
        p = self.item(pid)
        data = p["stats"]["adaptive_effort"]
        row = dict.fromkeys(reasoning.EFFORT_FIELDS, 0)
        self.assertEqual(data["low"], dict(row, turns=1, generated=10, requests=2, measured=2,
                                           active_ms=data["low"]["active_ms"]))
        self.assertEqual(data["high"], dict(row, turns=4, generated=5, requests=3, measured=1, rejections=1, approved=1,
                                            active_ms=data["high"]["active_ms"]))
        cost = p["stats"]["evaluation"]
        for key in ("active_ms", "generated", "requests", "measured", "rejections", "approved"):
            self.assertEqual(sum(r[key] for r in data.values()), cost[key], key)
        self.assertEqual(sum(r["turns"] for r in data.values()), p["stats"]["sessions"])
        self.assertEqual(self.o.snapshot()["projects"][0]["stats"]["adaptive_effort"], data)

        # Manual y documentación no se imputan. La nube carece de decisión.
        self.o.conf = dict(ADAPTIVE, reasoning_policy="configured", reasoning_effort="high")
        other = self.create("dos")
        self.turn("FAIL", "high")
        self.assertNotIn("adaptive_effort", self.item(other)["stats"])
        for decision in (None, dict(policy="configured", effort="high", reason="manual"),
                         dict(policy="adaptive", effort="low", reason="docs"),
                         dict(policy="adaptive", effort="medium", reason="routine")):
            self.assertIsNone(reasoning.effort_level(decision))

    def test_invalid_level_costs_are_ignored(self):
        row = dict.fromkeys(reasoning.EFFORT_FIELDS, 0)
        for bad in ([], dict(medium=dict(row, turns=1)), dict(low=dict(row)), dict(low=dict(row, turns=1, measured=1)),
                    dict(low=dict(row, turns=1, rejections=2)), dict(low=dict(row, turns=True)),
                    dict(low=dict(row, turns=1, generated=-1)), dict(low=dict(row, turns=1, extra=0))):
            self.assertIsNone(reasoning.effort_stats(bad), bad)
        self.assertEqual(reasoning.effort_stats({}), {})
        pid = self.create()
        p = self.item(pid)
        p["stats"]["adaptive_effort"] = dict(high=dict(row, turns=1, rejections=2))
        self.assertNotIn("adaptive_effort", self.o.snapshot()["projects"][0]["stats"])
        self.assertEqual(p["stats"]["adaptive_effort"]["high"]["rejections"], 2)
        q = self.turn("GATE", "low")
        self.done(q, "GATE")
        self.assertEqual(list(p["stats"]["adaptive_effort"]), ["low"])
        self.assertEqual(p["stats"]["adaptive_effort"]["low"]["turns"], 1)
        self.assertEqual(p["stats"]["sessions"], 1)

    def test_interrupted_checkpoint_failure_blocks(self):
        pid = self.create()

        def fake_agent(*args):
            self.assertTrue(args[-2].reasoning.threshold())
            return dict(result="REFOCUS")

        with patch("core.sandbox.invoke", side_effect=fake_agent), patch("core.office.checkpoint", side_effect=Fault):
            self.o.cycle()
        self.assertEqual(self.item(pid)["status"], "blocked")
        self.assertFalse(self.o.busy)

    def test_edit_unblock_and_reread(self):
        pid = self.create()
        self.turn("FAIL", "low")
        self.turn("FAIL", "high")
        self.o.change(dict(action="pause", id=pid))
        self.o.change(dict(action="edit", id=pid, task="T001", check="true", accept="otra"))
        self.assertNotIn("adaptive", self.item(pid)["tasks"][0])
        self.o.change(dict(action="resume", id=pid))
        self.turn("HALT", "low")
        task = self.item(pid)["tasks"][0]
        reasoning.intervene(task)
        self.o.change(dict(action="unblock", id=pid, task="T001"))
        self.assertNotIn("adaptive", task)
        work = self.root / "plan"
        repo(work)
        m = write_spec(work)
        pid = self.o.change(dict(action="create", mode="spec", name="Plan", location="existing",
                                 path=str(work), baseline=True))
        p = self.item(pid)
        reasoning.intervene(p["tasks"][0])
        self.o.change(dict(action="reload", id=pid))
        self.assertTrue(p["tasks"][0]["adaptive"]["used"])
        m["tasks"][0]["accept"] = ["otro criterio"]
        (work / spec.MANIFEST).write_text(json.dumps(m))
        self.o.change(dict(action="reload", id=pid))
        self.assertNotIn("adaptive", p["tasks"][0])

    def test_isolation_and_policy_switch(self):
        pid = self.create()
        self.turn("GATE", "low")
        self.turn("FAIL", "high")
        other = self.create("dos")
        q = self.claim()
        r = self.claim()
        self.assertEqual(self.o.busy[pid]["decision"]["effort"], "xhigh")
        self.assertEqual(self.o.busy[other]["decision"]["effort"], "low")
        self.o.change(dict(action="configure", reasoning_policy="configured", reasoning_effort="off"))
        self.assertEqual(self.o.busy[pid]["conf"]["reasoning_effort"], "xhigh")
        self.done(q, "STOP")
        self.done(r, "STOP")
        self.o.engine = dict(ok=True)
        self.turn("FAIL", "off")
        self.o.change(dict(action="configure", reasoning_policy="adaptive"))
        self.o.engine = dict(ok=True)
        self.turn("OK", "low")

    def test_late_measurement_keeps_recovery(self):
        pid = self.create()
        q = self.claim()
        trace = self.o.busy[pid]["activity"].reasoning
        step(trace, 8192)
        self.done(q, "SILENT", session="anterior")
        t = self.item(pid)["tasks"][0]
        self.assertTrue(t["adaptive"]["guide"])
        self.assertEqual((t["retries"], t["session"], t["resume"]), (1, "anterior", True))
        with patch("core.sandbox.invoke", return_value=dict(result="STOP")) as agent:
            for count in (1, 0):
                self.o.cycle()
                self.assertEqual(agent.call_args.args[3].count(reasoning.GUIDANCE), count)
                self.assertEqual(agent.call_args.args[8], "anterior")
        self.turn("OK", "low")
        self.turn("FAIL", "high")
        q = self.claim()
        self.assertEqual(t["phase"], "FIX")
        self.assertFalse(self.o._reserve_refocus(pid, q["log"]))
        step(self.o.busy[pid]["activity"].reasoning, 10000)
        self.done(q, "SILENT")
        self.assertFalse(t["adaptive"].get("guide"))

    def test_no_intervention_on_delivery_or_qa(self):
        pid = self.create()
        self.item(pid)["tasks"][0]["weight"] = 5
        for result in ("OK", "SILENT", "OK"):
            q = self.claim()
            trace = self.o.busy[pid]["activity"].reasoning
            self.assertEqual(q["reasoning"]["effort"], "xhigh")
            step(trace, 20000)
            if result != "OK":
                self.assertFalse(self.o._reserve_refocus(pid, q["log"]))
            self.done(q, result)
            self.assertFalse(self.item(pid)["tasks"][0].get("adaptive", {}).get("used"))
        self.assertEqual(self.item(pid)["stats"]["reasoning"]["tokens"], 60000)

    def test_failed_refocus_reservation_keeps_existing_escalation(self):
        pid = self.create()
        self.turn("GATE", "low")
        q = self.claim()
        task = self.item(pid)["tasks"][0]
        prior = task["adaptive"].copy()
        with patch.object(self.o, "persist", side_effect=OSError):
            self.assertFalse(self.o._reserve_refocus(pid, q["log"]))
        self.assertEqual(task["adaptive"], prior)
        self.done(q, "STOP")

    def test_reservation_pause_restart(self):
        pid = self.create()
        q = self.claim()
        task = self.item(pid)["tasks"][0]
        with patch.object(self.o, "persist", side_effect=OSError):
            self.assertFalse(self.o._reserve_refocus(pid, q["log"]))
            self.assertNotIn("adaptive", task)
        self.assertTrue(self.o._reserve_refocus(pid, q["log"]))
        self.o.change(dict(action="pause", id=pid))
        self.o.busy.pop(pid)["lease"].close()
        self.restart()
        p = self.item(pid)
        self.assertEqual(p["status"], "paused")
        self.assertIsNone(self.claim())
        self.assertTrue(p["tasks"][0]["adaptive"]["guide"])
        self.assertEqual(sum(e.get("message") == "Relevo por generación prolongada" for e in p["events"]), 1)
        self.o.change(dict(action="resume", id=pid))
        resumed = self.claim()
        self.assertFalse(self.o._reserve_refocus(pid, resumed["log"]))
        self.done(q, "FAIL")
        self.assertEqual(self.o.busy[pid]["log"], resumed["log"])
        self.done(resumed, "STOP")

    def test_pause_before_reservation(self):
        pid = self.create()
        q = self.claim()
        self.o.change(dict(action="pause", id=pid))
        self.assertFalse(self.o._reserve_refocus(pid, q["log"]))
        self.done(q, "STOP")
        self.assertNotIn("adaptive", self.item(pid)["tasks"][0])

    def test_stale_epoch_and_rejection(self):
        pid = self.create()
        q = self.claim()
        self.o.busy[pid]["activity"].rejected_effort = True
        for model in ("ninfer/otro", ADAPTIVE["model"]):
            self.o.change(dict(action="configure", model=model))
        self.assertFalse(self.o._reserve_refocus(pid, q["log"]))
        self.done(q, "FAIL")
        self.assertNotIn("adaptive", self.item(pid)["tasks"][0])
        self.assertFalse(self.o.rejected)
        self.o.conf = ADAPTIVE.copy()
        self.o.engine = dict(ok=True)
        q = self.claim()
        self.o.busy[pid]["activity"].rejected_effort = True
        with patch("core.office.health", return_value=dict(ok=True)):
            self.done(q, "RETRY")
        self.assertIsNone(self.claim())
        self.restart()
        self.o.change(dict(action="now", id=pid))
        self.assertEqual(self.turn("STOP", "auto")["reasoning"]["reason"], "rejected")
        with patch("core.providers.discover", return_value=[]):
            self.o.change(dict(action="discover"))
        self.turn("STOP", "low")


def step(trace, count, key="part", reason="stop"):
    part = dict(id=key, reason=reason, tokens=dict(reasoning=count))
    sandbox.Reply(65536, trace=trace).feed(json.dumps(dict(type="step_finish", part=part)))


def frame(count, delta=None, finish=None):
    if delta is None:
        delta = dict(reasoning_content="PRIVATE password=test")
    event = dict(choices=[dict(index=0, delta=delta, finish_reason=finish)],
                 usage=dict(completion_tokens_details=dict(reasoning_tokens=count)))
    return ("data: " + json.dumps(event) + "\n\n").encode()


def probe(level="low", policy="adaptive"):
    trace = reasoning.Trace(dict(policy=policy, effort=level), reserve=lambda: True)
    return Stream(None, reasoning=reasoning.Request(trace))


class Measurements(unittest.TestCase):
    def test_live_thresholds(self):
        for level, threshold in (("low", 8192), ("high", 16384), ("xhigh", 16384)):
            s = probe(level)
            self.assertFalse(s.feed(frame(threshold - 1)))
            self.assertEqual(s.reasoning.trace.summary()["partial"], threshold - 1)
            signal = frame(threshold)
            self.assertFalse(s.feed(signal[:23]))
            self.assertTrue(s.feed(signal[23:]))
            self.assertFalse(s.feed(signal))
            s.reasoning.close()
            self.assertEqual(s.reasoning.trace.summary()["partial"], threshold)
        self.assertFalse(probe(policy="configured").feed(frame(30000)))

    def test_no_cross_request_accumulation(self):
        trace = reasoning.Trace(dict(policy="adaptive", effort="low"), reserve=lambda: True)
        for key in ("first", "second"):
            s = Stream(None, reasoning=reasoning.Request(trace))
            self.assertFalse(s.feed(frame(5000) + frame(5000)))
            self.assertFalse(s.feed(b"data: [DONE]\n\n"))
            s.reasoning.close()
            step(trace, None, key)
        self.assertFalse(trace.late())
        self.assertEqual(trace.summary()["tokens"], 10000)
        self.assertEqual(trace.summary()["partial_requests"], 0)

    def test_exclusions(self):
        for chunk in (frame(8192, dict(content="x")), frame(8192, dict(tool_calls=[dict(index=0)])),
                      frame(8192, {}, "stop"), b"data: [DONE]\n\n", b"data: {bad}\n\n",
                      b'data: {"choices":[],"usage":{}}\n\n'):
            self.assertFalse(probe().feed(frame(8192) + chunk))
        s = probe()
        tool = frame(8192, dict(function_call={"name": "read"}))
        self.assertFalse(s.feed(frame(8192) + tool[:10]))
        self.assertFalse(s.feed(tool[10:]))
        for bad in (True, -1, 1.5, None, "8800", 2**64, 5):
            s = probe()
            self.assertFalse(s.feed(frame(8000) + frame(bad)))
            self.assertFalse(s.feed(frame(9000)))
        self.assertFalse(probe().feed(frame(18000, {})))
        self.assertFalse(probe().feed(frame(8192)[:-1]))
        self.assertFalse(probe().feed(frame(8000) + frame(8192, {})))
        self.assertFalse(probe().feed(b'data: {"timings":{"predicted_n":30000},"usage":{"completion_tokens":30000}}\n\n'))
        data = dict(stream=True, messages=[dict(role="user")], tools=[dict(function=dict(name="read"))])
        self.assertTrue(reasoning.agent_request(data))
        for change in (dict(tools=[]), dict(tool_choice="none"), dict(messages=[dict(role="system")]), dict(stream=False)):
            self.assertFalse(reasoning.agent_request(dict(data, **change)))

    def test_coverage_and_no_text(self):
        s = probe()
        trace = s.reasoning.trace
        s.feed(frame(6400) + b"data: [DONE]\n\n")
        s.reasoning.close()
        step(trace, 6500)
        step(trace, 6500)
        for key, count, fallback in (("missing", "PRIVATE", None), ("zero", 0, 100), ("gateway", None, 2)):
            trace.close_request(fallback, True, False)
            step(trace, count, key)
        trace.close_request(123, False, False)
        activity = sandbox.Activity()
        activity.reasoning = trace
        stats = {"tokens_out": 90}
        activity.add_totals(stats)
        self.assertEqual(stats["tokens_out"], 90)
        self.assertNotIn("PRIVATE", json.dumps(stats))
        self.assertEqual(stats["reasoning"]["measured"], 2)  # Correspondencia ambigua con el parcial.
        self.assertEqual(stats["reasoning"]["partial"], 123)
        trace = probe().reasoning.trace
        for index, value in enumerate((0, None, 25)):
            trace.close_request(12 if index else None, True, False)
            step(trace, value, str(index))
        self.assertEqual(trace.summary(), dict(steps=3, measured=3, tokens=37, partial=0, partial_requests=0,
                                               opencode=2, gateway=1))

    def test_late_exclusions(self):
        for kind in ("tool_use", "text", "message"):
            trace = probe().reasoning.trace
            trace.event(dict(type=kind))
            step(trace, 8192)
            self.assertFalse(trace.late())
        trace = probe().reasoning.trace
        step(trace, 8200, reason="length")
        self.assertFalse(trace.late())
        trace.auxiliary = True
        step(trace, 8200, key="another")
        self.assertFalse(trace.late())

    def test_rejection_must_be_specific(self):
        def rejected(status=400, **error):
            return reasoning.rejected_parameter(status, json.dumps(dict(error=error)))
        self.assertTrue(rejected(param="reasoning_effort", code="unsupported_parameter"))
        self.assertTrue(rejected(422, message="Unsupported parameter: 'reasoning_effort'"))
        self.assertFalse(rejected(500, message="Unsupported parameter: reasoning_effort"))
        self.assertFalse(rejected(message="Invalid request"))
        self.assertFalse(rejected(message="unsupported format, try reasoning_effort"))
        self.assertFalse(rejected(param="other", message="Unknown reasoning_effort"))
