import json
import threading
from unittest.mock import patch

from test_core import Base, job, repo, write_spec

from core import reasoning, sandbox, stream, telemetry
from core.common import Fault, Occupied, git, lock
from core.office import Office


class QARecovery(Base):
    def qa(self, **extra):
        pid = self.create(**extra)
        self.done(self.claim(), "OK")
        return pid

    def review(self, work, *args):
        (work / "solo-qa").write_text("sonda")
        return dict(result="OK", note="Revisión favorable", session="ses_qa")

    def test_isolated_repetition(self):
        pid = self.qa()
        work = self.root / "uno"
        head = git(work, "rev-parse", "HEAD")
        calls = []
        real_check = sandbox.check

        def verify(copy, log, command, *args):
            with self.assertRaises(Occupied):
                with lock(work, False):
                    self.fail("Se liberó el repositorio durante la prueba")
            self.assertFalse((copy / "solo-qa").exists())
            self.assertFalse((copy / "solo-prueba").exists())
            calls.append((copy, log, command))
            check = "test ! -e solo-qa && test ! -e solo-prueba && touch solo-prueba"
            real_check(copy, log, check + (" && echo motivo && false" if len(calls) == 1 else ""), *args)

        with patch("core.office.sandbox.invoke", side_effect=self.review) as agent:
            with patch("core.office.sandbox.check", side_effect=verify):
                # La prueba delega en la implementación real de sandbox.check.
                self.assertTrue(self.o.cycle())
        self.assertEqual(agent.call_count, 1)
        self.assertEqual(len(calls), 2)
        (base, first, cmd), (retry, second, repeated) = calls
        self.assertNotEqual(base, retry)
        self.assertNotEqual(first, second)
        self.assertEqual(cmd, repeated)
        self.assertEqual(self.item(pid)["status"], "done")
        self.assertEqual(self.item(pid)["tasks"][0]["qa"], 0)
        self.assertEqual(git(work, "rev-parse", "HEAD"), head)
        self.assertEqual(git(work, "status", "--porcelain"), "")
        self.assertIn("motivo", first.read_text())
        self.assertTrue(second.is_file())
        events = " ".join(event["text"] for event in self.item(pid)["events"])
        self.assertIn(first.name, events)
        self.assertIn(second.name, events)
        self.assertIn("El fallo inicial no se repitió", events)

    def test_repeated_fails_and_direct_rejections_share_rounds(self):
        pid = self.qa()
        moment = 1797200000000
        with patch("core.office.now", side_effect=lambda: moment):
            for count in range(1, 17):
                snapshot = self.claim()
                if count in (2, 4):
                    self.done(snapshot, "FAIL", "Rechazo del modelo")
                else:
                    with patch("core.office.sandbox.invoke", side_effect=self.review):
                        with patch("core.office.sandbox.check", side_effect=[
                            sandbox.CheckFailed("Primera aserción"), sandbox.CheckFailed("Segundo fallo"),
                        ]) as checks:
                            out = self.o.execute(snapshot)
                    self.assertEqual(checks.call_count, 2)
                    self.assertEqual(out["result"], "QA_GATE")
                    self.o.finish(snapshot, out)
                    self.o.finish(snapshot, out)
                    self.assertIn("Primera aserción", job(self.item(pid))["note"])
                    self.assertIn("Segundo fallo", job(self.item(pid))["note"])
                if count == 3:
                    self.load()
                task = self.item(pid)["tasks"][0]
                self.assertEqual(task["phase"], "FIX")
                self.assertEqual(task["qa"], count % 4)
                self.assertEqual(task["rounds"], min(count // 4, 3))
                if count in (4, 8, 12):
                    self.assertEqual(task["retry"] - moment, (600, 1800, 7200)[count // 4 - 1] * 1000)
                    self.assertIsNone(self.claim())
                    moment = task["retry"]
                if count != 16:
                    self.done(self.claim(), "OK")
        project = self.item(pid)
        self.assertEqual(project["status"], "blocked")
        self.assertEqual(project["stats"]["evaluation"]["rejections"], 2)

    def test_interrupted_repetition_restarts_with_fresh_qa(self):
        pid = self.qa()
        snapshot = self.claim()
        calls = 0

        def verify(*args):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise sandbox.CheckFailed("Primer fallo")
            self.o.change(dict(action="pause", id=pid))
            self.assertIn("qa_gate", job(self.item(pid)))
            # Captura el estado persistido mientras sigue pendiente el resultado del reintento.
            restarted = Office(self.root, self.state, self.o.conf)
            project = restarted.items[0]
            self.assertEqual(project["status"], "paused")
            self.assertFalse(job(project).get("resume"))
            self.assertNotIn("qa_gate", job(project))
            raise sandbox.Stop()

        with patch("core.office.sandbox.invoke", side_effect=self.review), patch("core.office.sandbox.check", verify):
            self.o.finish(snapshot, self.o.execute(snapshot))
        self.assertEqual(calls, 2)
        project = self.item(pid)
        self.assertEqual((project["status"], job(project)["qa"], job(project)["phase"]), ("paused", 0, "QA"))
        self.assertFalse(job(project)["resume"])

    def test_qa_audit_with_and_without_checks(self):
        for mode, check in (("watch", ""), ("watch", "true"), ("spec", "true")):
            with self.subTest(mode=mode, check=check):
                work = self.root / f"{mode}-{bool(check)}"
                repo(work)
                if mode == "spec":
                    write_spec(work, tasks=[dict(id="T001", title="Uno", accept=["a"], requirements=["RF-001", "RF-002"])],
                               done=dict(definition="Auditoría", check=check))
                pid = self.o.change(dict(action="create", name=work.name, mode=mode, location="existing",
                                         path=str(work), goal="Verificar", check=check, baseline=True))
                self.o.change(dict(action="resume", id=pid))
                self.done(self.claim(), "DONE" if mode == "watch" else "OK")
                if mode == "spec":
                    self.done(self.claim(), "OK")
                with patch("core.office.sandbox.invoke", side_effect=self.review):
                    with patch("core.office.sandbox.check", side_effect=[sandbox.CheckFailed("Fallo"), None]) as checks:
                        self.assertTrue(self.o.cycle())
                self.assertEqual(checks.call_count, 2 if check else 0)
                self.assertEqual(self.item(pid)["status"], "done")

    def test_technical_check_leaves_qa_pending(self):
        pid = self.qa()
        snapshot = self.claim()
        with patch("core.office.sandbox.invoke", side_effect=self.review):
            with patch("core.office.sandbox.check", side_effect=Fault("No se pudo iniciar")) as checks:
                out = self.o.execute(snapshot)
            self.assertEqual(checks.call_count, 1)
        self.assertEqual(out["result"], "RETRY")
        with patch("core.office.health", return_value={"ok": True}):
            self.o.finish(snapshot, out)
        self.assertEqual((job(self.item(pid))["phase"], job(self.item(pid))["qa"]), ("QA", 0))

    def test_external_change_between_gate_and_finish_blocks(self):
        pid = self.qa()
        snapshot = self.claim()
        with patch("core.office.sandbox.invoke", side_effect=self.review):
            with patch("core.office.sandbox.check", side_effect=[sandbox.CheckFailed("fallo"), None]):
                out = self.o.execute(snapshot)
        self.assertEqual(out["result"], "OK")
        git(self.root / "uno", "commit", "-qm", "Cambio externo", "--allow-empty")
        self.o.finish(snapshot, out)
        self.assertEqual(self.item(pid)["status"], "blocked")
        self.assertEqual(job(self.item(pid))["qa"], 0)

    def test_pause_between_output_reservation_and_close(self):
        pid = self.qa()
        snapshot = self.claim()
        self.assertEqual(self.o._reserve_qa_output(snapshot), "QA_LIMIT")
        self.assertEqual(self.o._reserve_qa_output(snapshot), "QA_LIMIT")
        self.o.change(dict(action="pause", id=pid))
        self.o.finish(snapshot, dict(result="STOP", session="ses_qa"))
        self.load()
        project = self.item(pid)
        self.assertEqual(project["status"], "paused")
        self.assertEqual(job(project)["qa_output"]["count"], 1)
        self.o.change(dict(action="resume", id=pid))
        resumed = self.claim()
        self.assertIsNone(self.o._reserve_qa_output(snapshot))
        self.assertEqual(self.o._reserve_qa_output(resumed), "QA_LIMIT")
        self.o.finish(resumed, dict(result="QA_LIMIT", session="ses_qa"))
        self.assertEqual(job(project)["qa_output"]["count"], 2)
        self.assertIsNone(job(project)["session"])

    def test_diagnostics(self):
        path = self.state / "sintetico.check.log"
        path.write_text(
            "\x1b[31m1) [firefox] › tests/camara.spec.ts:31:5 › conserva la cámara ─────\x1b[0m\n"
            "Error: expect(received).toBe(expected) <b>\n"
            "Expected: 4.25\nReceived: 1.21 password=\"falso con espacios\"\n" + "adjunto\n" * 800
        )
        note = stream.check_diagnostic(path, 1)
        for detail in ("firefox", "camara.spec.ts:31", "Expected: 4.25", "Received: 1.21", "[oculto]"):
            self.assertIn(detail, note)
        self.assertNotIn("falso", note)
        self.assertNotIn("\x1b", note)
        work = self.root / "diagnosticos"
        repo(work)
        for command, message in (("false", "Sin salida"), ("echo 'Timeout 10s'; exit 2", "Timeout 10s")):
            with self.assertRaisesRegex(sandbox.CheckFailed, message):
                sandbox.check(work, path, command, threading.Event())

    def test_fragmented_output_limit(self):
        def frame(reason, delta=None):
            event = dict(choices=[dict(index=0, finish_reason=reason, delta=delta or {})])
            return ("data: " + json.dumps(event) + "\r\n\r\n").encode()

        done = b'data: {"choices":[],"usage":{"completion_tokens":12}}\n\ndata: [DONE]\n\n'
        length = frame("length")
        cases = [
            (length + done, True), (frame("stop") + done, False), (done, False),
            (frame(None, {"content": "texto"}) + length + done, False),
            (frame(None, {"tool_calls": [{}]}) + length + done, False),
            (length[:-3], False), (length + frame("stop") + done, False),
        ]
        trace = reasoning.Trace(dict(policy="configured", effort="auto"))
        for payload, expected in cases:
            for pieces in ([payload], [payload[i:i + 1] for i in range(len(payload))]):
                with self.subTest(expected=expected, pieces=len(pieces)):
                    trace.output_interrupted.clear()
                    trace.output_result = None
                    trace.reserve_output = lambda: "QA_LIMIT"
                    probe = telemetry.Stream(None, reasoning=reasoning.Request(trace))
                    fired = False
                    for part in pieces:
                        probe.feed(part)
                        fired |= bool(probe.output_limit())
                    self.assertEqual(fired or bool(probe.output_limit(end=True)), expected)
