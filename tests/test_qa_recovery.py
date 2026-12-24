import json
import threading
from unittest.mock import patch

from test_core import Base, job, repo, write_spec

from core import reasoning, sandbox, stream, telemetry
from core.common import Fault, Occupied, git, lock
from core.office import DIRTY_LIMIT, Office, brief, dirty_count, nudge, receipt_prompt


class QAVerdict(Base):
    def test_instruction_in_new_reviews_and_continuations(self):
        for mode in ("plan", "spec"):
            p = dict(mode=mode, name="Plan", goal="Objetivo", head="1" * 40, check="python3 -m unittest")
            for fixes in (0, 1):
                t = dict(id="T001", phase="QA", title="Validar intervalos", accept="Conservar el cero",
                         qa=fixes, note="Se corrigieron los límites" if fixes else "")
                for prompt in (brief(p, t, False), nudge(p, t, "SILENT", "Formato inválido"),
                               nudge(p, t, "QA_LIMIT", "Completa la prueba del cero")):
                    with self.subTest(mode=mode, fixes=fixes, prompt=prompt.splitlines()[1]):
                        for phrase in ("Emite FAIL solo ante un incumplimiento del criterio",
                                       "una regresión demostrada", "defecto de seguridad verificable",
                                       "Cita el criterio incumplido",
                                       "pasos para reproducirlo", "resultado esperado y el observado",
                                       "reúne evidencia del cumplimiento", "observaciones opcionales",
                                       "hallazgos que queden fuera de esos tres motivos",
                                       "un defecto que cumple uno de los tres motivos, emite FAIL por ese defecto"):
                            self.assertIn(phrase, prompt)
                        self.assertIn("CUS|T001|", prompt)
                self.assertIn("Ejecuta la comprobación", nudge(p, t, "SILENT", ""))
                self.assertIn("Completa la prueba del cero", nudge(p, t, "QA_LIMIT", "Completa la prueba del cero"))

    def test_audit_and_receipt_repair_conserve_their_instructions(self):
        p = dict(mode="spec", name="Plan", goal="Objetivo", head="1" * 40, check="true")
        t = dict(id="AUDIT", phase="QA", title="Auditoría", accept="Pruebas", audit=True)
        role = (
            "Auditor final independiente. Trabajas en una copia que se descartará. Verifica el producto COMPLETO "
            "contra la definición de terminado y los requisitos obligatorios: ejecuta todas las pruebas, la "
            "compilación y el producto real. Busca defectos, regresiones y huecos. Si algo falla devuelve FAIL "
            "con una lista precisa de defectos reproducibles."
        )
        self.assertEqual(brief(p, t, False).splitlines()[1], role)
        self.assertNotIn("observaciones opcionales", nudge(p, t, "SILENT", "Formato inválido"))
        for task_id in ("T001", "AUDIT"):
            self.assertEqual(
                receipt_prompt(dict(t, id=task_id), "OK"),
                f"Custodia · QA · {task_id}\n"
                "Corrige solo el formato del recibo con la evidencia de esta misma sesión. "
                "Responde sin llamar herramientas, en una sola línea, con un resumen de hasta 900 caracteres.\n"
                f"CUS|{task_id}|OK|resultado y evidencia",
            )

    def test_simulated_defects_and_suggestions_preserve_the_verdict(self):
        cases = [
            ("OK", "Pruebas pasan. Sugerencia opcional: usar un fondo gris."),
            ("OK", "Pruebas pasan. Observaciones opcionales: fondo gris y error preexistente fuera del criterio."),
            ("FAIL", "Cero. Pasos: limitar(0). Esperado: 0. Observado: 1."),
            ("FAIL", "Cero. Pasos: limitar(0). Esperado: 0. Observado: 1. Sugerencia: fondo gris."),
        ]
        for i, (result, note) in enumerate(cases):
            with self.subTest(result=result, note=note):
                pid = self.create(name="dictamen-" + str(i))
                self.done(self.claim(), "OK")
                snapshot = self.claim()
                with (patch("core.office.sandbox.invoke", return_value=dict(result=result, note=note)) as invoke,
                      patch("core.office.sandbox.check") as check):
                    self.o.finish(snapshot, self.o.execute(snapshot))
                self.assertIn("observaciones opcionales", invoke.call_args.args[3])
                task = self.item(pid)["tasks"][0]
                if result == "OK":
                    check.assert_called_once()
                    self.assertEqual(task["status"], "done")
                else:
                    check.assert_not_called()
                    self.assertEqual(task["phase"], "FIX")
                    self.assertEqual(task["note"], note)
                    self.o.change(dict(action="pause", id=pid))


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
        note, tests = stream.check_report(path, 1)
        for detail in ("firefox", "camara.spec.ts:31", "Expected: 4.25", "Received: 1.21", "[oculto]"):
            self.assertIn(detail, note)
        self.assertNotIn("falso", note)
        self.assertEqual(tests, [("tests/camara.spec.ts", "31", "firefox", "conserva la cámara")])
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


class DirtyLimit(Base):
    """Tres descartes seguidos de una misma entrega bloquean la tarea (SPEC-006 T004)."""

    def qa(self, name="uno", **extra):
        pid = self.create(name, **extra)
        work = self.root / name
        for file in ("a.txt", "b.txt", "c.txt", "tests/camera.test"):
            (work / file).parent.mkdir(parents=True, exist_ok=True)
            (work / file).write_text("original")
        git(work, "add", "-A")
        git(work, "commit", "-qm", "base")
        snapshot = self.claim()
        self.o.finish(snapshot, dict(result="OK", note="listo", head=git(work, "rev-parse", "HEAD")))
        return pid

    def round(self, edits, result="OK", session="ses_qa"):
        snapshot = self.claim()
        self.assertIsNotNone(snapshot)

        def review(target, *args):
            for name, text in edits.items():
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                (target / name).write_text(text)
            return dict(result=result, note="Sin recibo" if result == "SILENT" else "Revisión", session=session)

        with patch("core.office.sandbox.invoke", side_effect=review), patch("core.office.sandbox.check"):
            out = self.o.execute(snapshot)
        self.o.finish(snapshot, out)
        return out

    def task(self, pid, index=0):
        return self.item(pid)["tasks"][index]

    def test_third_discard_blocks_without_recovery_and_lets_another_task_run(self):
        pid = self.qa()
        for number, name in enumerate(("a.txt", "b.txt", "c.txt"), 1):
            out = self.round({name: "cambio"})
            self.assertEqual(out["result"], "QA_DIRTY")
            task = self.task(pid)
            if number < DIRTY_LIMIT:
                self.assertEqual((task["status"], task["rounds"], task["retries"]), ("pending", 0, number))
                self.assertEqual(task["dirty"]["count"], number)
        task = self.task(pid)
        self.assertEqual((task["status"], task["rounds"], task["retry"], task["qa"]), ("blocked", 0, 0, 0))
        self.assertIn("3 revisiones de QA seguidas", task["note"])
        self.assertIn("c.txt", task["note"])
        event = next(e["text"] for e in self.item(pid)["events"] if "Requiere revisión" in e["text"])
        self.assertTrue(event.endswith("desbloquea la tarea."), event)
        self.assertTrue(any("Requiere revisión" in e["text"] for e in self.item(pid)["events"]))
        self.assertEqual(self.item(pid)["status"], "blocked")

    def test_the_third_discard_still_records_the_lost_verdict_and_paths(self):
        pid = self.qa()
        self.round({"a.txt": "1"})
        self.round({"b.txt": "2"})
        self.round({"c.txt": "3", "tests/camera.test": "ajustada"}, result="FAIL")
        events = [e["text"] for e in self.item(pid)["events"]]
        lost = [text for text in events if "Dictamen descartado · FAIL" in text]
        self.assertEqual(len(lost), 1, events)
        self.assertIn("2 archivos", lost[0])
        self.assertIn("c.txt", lost[0])
        self.assertIn("tests/camera.test", lost[0])
        self.assertTrue(any("Requiere revisión" in text and "3 revisiones de QA seguidas" in text for text in events))
        self.assertLess(events.index(lost[0]), next(i for i, text in enumerate(events) if "Requiere revisión" in text))

    def test_blocked_task_leaves_independent_tasks_eligible(self):
        work = self.root / "juego"
        repo(work)
        write_spec(work)
        git(work, "add", "-A")
        git(work, "commit", "-qm", "spec")
        pid = self.o.change(dict(action="create", name="Juego", mode="spec", location="existing", path=str(work)))
        self.o.change(dict(action="resume", id=pid))
        first = self.claim()
        self.assertEqual(first["active"], "T001")
        self.done(first, "OK")
        for number in range(DIRTY_LIMIT):
            out = self.round({"a.txt": f"cambio {number}"})
            self.assertEqual(out["result"], "QA_DIRTY")
        tasks = {t["id"]: t for t in self.item(pid)["tasks"]}
        self.assertEqual((tasks["T001"]["status"], tasks["T001"]["rounds"], tasks["T001"]["retry"]), ("blocked", 0, 0))
        self.assertEqual(self.item(pid)["status"], "queued")
        self.assertEqual(self.claim()["active"], "T003")

    def test_usable_verdict_resets_the_counter(self):
        pid = self.qa()
        self.round({"a.txt": "1"})
        self.round({"b.txt": "2"})
        self.assertEqual(self.task(pid)["dirty"]["count"], 2)
        self.round({}, result="FAIL")
        task = self.task(pid)
        self.assertEqual((task["phase"], "dirty" in task), ("FIX", False))
        self.done(self.claim(), "OK")
        self.round({"a.txt": "3"})
        self.round({"b.txt": "4"})
        self.assertEqual(self.task(pid)["status"], "pending")
        self.assertEqual(self.task(pid)["dirty"]["count"], 2)

    def test_changed_delivery_resets_the_counter(self):
        pid = self.qa()
        self.round({"a.txt": "1"})
        self.round({"b.txt": "2"})
        self.o.change(dict(action="pause", id=pid))
        task = self.task(pid)
        self.o.change(dict(action="edit", id=pid, task=task["id"], revision=task.get("revision", 0),
                           accept="Criterio nuevo", check="test -s archivo"))
        self.o.change(dict(action="resume", id=pid))
        self.done(self.claim(), "OK")
        self.round({"a.txt": "3"})
        self.assertEqual(self.task(pid)["dirty"]["count"], 1)

    def test_a_new_head_or_criterion_restarts_the_count_without_a_verdict(self):
        pid = self.qa()
        self.round({"a.txt": "1"})
        self.round({"b.txt": "2"})
        self.assertEqual(self.task(pid)["dirty"]["count"], 2)
        project = self.item(pid)
        project["head"] = "0" * 40
        self.assertEqual(dirty_count(self.task(pid), self.o.delivery_identity(project, self.task(pid))), 0)
        project["head"] = git(self.root / "uno", "rev-parse", "HEAD")
        task = self.task(pid)
        for field, value in (("check", "otro comando"), ("revision", 7)):
            with self.subTest(field=field):
                saved = task.get(field)
                task[field] = value
                self.assertEqual(dirty_count(task, self.o.delivery_identity(project, task)), 0)
                if saved is None:
                    task.pop(field)
                else:
                    task[field] = saved
        self.assertEqual(dirty_count(task, self.o.delivery_identity(project, task)), 2)

    def test_unblock_and_resume_clear_the_counter(self):
        for action in ("unblock", "resume"):
            with self.subTest(action=action):
                self.setUp()
                pid = self.qa()
                for name in ("a.txt", "b.txt", "c.txt"):
                    self.round({name: "x"})
                self.assertEqual(self.task(pid)["status"], "blocked")
                self.assertEqual(self.item(pid)["status"], "blocked")
                self.o.change(dict(action=action, id=pid, task=self.task(pid)["id"]))
                self.assertNotIn("dirty", self.task(pid))
                self.assertEqual(self.task(pid)["note"], "")
                if action == "unblock":
                    self.o.change(dict(action="resume", id=pid))
                self.round({"a.txt": "1"})
                self.round({"b.txt": "2"})
                self.assertEqual(self.task(pid)["status"], "pending")

    def test_silent_without_changes_neither_adds_nor_resets(self):
        pid = self.qa()
        self.round({"a.txt": "1"})
        self.round({}, result="SILENT")
        self.assertEqual(self.task(pid)["dirty"]["count"], 1)
        self.round({"b.txt": "2"})
        self.round({}, result="SILENT")
        self.assertEqual(self.task(pid)["dirty"]["count"], 2)
        self.assertEqual(self.task(pid)["status"], "pending")
        self.round({"c.txt": "3"})
        self.assertEqual(self.task(pid)["status"], "blocked")

    def test_silent_session_that_edited_a_test_file_counts(self):
        pid = self.qa()
        out = self.round({"tests/camera.test": "ajustada"}, result="SILENT")
        self.assertEqual(out["result"], "QA_DIRTY")
        self.assertEqual(self.task(pid)["dirty"]["count"], 1)

    def test_counter_survives_reload_and_old_states_load(self):
        pid = self.qa()
        self.round({"a.txt": "1"})
        self.load()
        self.assertEqual(self.task(pid)["dirty"]["count"], 1)
        self.round({"b.txt": "2"})
        self.load()
        self.round({"c.txt": "3"})
        self.assertEqual(self.task(pid)["status"], "blocked")
        pid = self.qa("dos")
        self.assertNotIn("dirty", self.task(pid))
        self.round({"a.txt": "1"})
        self.assertEqual(self.task(pid)["dirty"]["count"], 1)
        self.task(pid).pop("dirty")
        self.o.persist()
        self.load()
        self.assertNotIn("dirty", self.task(pid))
        self.round({}, result="OK")
        self.assertEqual(self.item(pid)["status"], "done")

    def test_dirty_count_tolerates_malformed_values(self):
        identity = dict(head="a", phase="QA", criterion=1, command="c")
        for value in (None, "x", [], 3, dict(count="2", identity=identity), dict(count=True, identity=identity),
                      dict(count=-1, identity=identity), dict(count=2, identity=dict(identity, head="b")),
                      dict(count=2)):
            with self.subTest(value=value):
                self.assertEqual(dirty_count({"dirty": value}, identity), 0)
        self.assertEqual(dirty_count({}, identity), 0)
        self.assertEqual(dirty_count({"dirty": dict(count=2, identity=identity)}, identity), 2)
