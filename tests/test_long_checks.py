"""Evidencia y reutilización de comprobaciones largas (SPEC-025)."""

import json
import os
import time
import unittest
from unittest.mock import patch

from test_core import Base, job

from core import office, sandbox
from core.common import VERSION, Fault, git, now
from core.office import brief, nudge

FIELDS = {"head", "command", "display", "version", "at", "ms", "log"}


class Turns(Base):
    def setUp(self):
        super().setUp()
        self.pid = self.create()
        self.work = self.root / "uno"
        self.sessions = 0

    @property
    def project(self):
        return self.item(self.pid)

    @property
    def task(self):
        return self.project["tasks"][0]

    def head(self):
        return git(self.work, "rev-parse", "HEAD")

    def turn(self, result="OK", check=None, write=True, files=None):
        """Un turno completo con agente simulado. En QA el agente no toca su copia."""
        phase = self.task["phase"]
        self.task["retry"] = 0

        def agent(target, *args, **kwargs):
            if phase != "QA" and write:
                self.sessions += 1
                for name, data in (files or {"archivo.txt": f"entrega {self.sessions}".encode()}).items():
                    (target / name).write_bytes(data)
            return dict(result=result, session="ses_1", note="Listo", commands=1)

        with (patch("core.office.sandbox.invoke", side_effect=agent),
              patch("core.office.sandbox.check", side_effect=check) as checks,
              patch("traceback.print_exc")):
            self.assertTrue(self.o.cycle())
        return checks

    def events(self):
        return [event["text"] for event in self.project["events"]]


class Evidence(Turns):
    """T003: checkpoint antes de comprobar y evidencia ligada a su commit."""

    def test_the_checked_copy_is_the_clean_checkpoint(self):
        base = self.head()
        seen = []

        def check(copy, *args):
            seen.append((git(copy, "rev-parse", "HEAD"), git(copy, "status", "--porcelain"), self.head()))

        before = now()
        self.turn(check=check)
        head = self.head()
        self.assertNotEqual(head, base)
        self.assertEqual(seen, [(head, "", head)])
        self.assertEqual(git(self.work, "rev-list", "--count", f"{base}..HEAD"), "1")
        evidence = self.task["checked"]
        self.assertEqual(set(evidence), FIELDS)
        self.assertEqual((evidence["head"], evidence["command"], evidence["display"], evidence["version"]),
                         (head, self.task["check"] or self.project["check"], False, VERSION))
        self.assertTrue(before <= evidence["at"] <= now())
        self.assertTrue((self.state / "runs" / self.pid / evidence["log"]).parent.is_dir())
        self.assertRegex(evidence["log"], r"^\d+-T001-DEV\.check\.log$")
        self.assertEqual(self.task["phase"], "QA")
        self.load()
        self.assertEqual(self.task["checked"], evidence)

    def test_a_correction_replaces_the_evidence(self):
        self.turn()
        first = self.task["checked"]
        self.turn("FAIL")
        self.assertEqual((self.task["phase"], self.task["checked"]), ("FIX", first))
        self.turn()
        self.assertEqual(self.task["checked"]["head"], self.head())
        self.assertNotEqual(self.task["checked"]["head"], first["head"])
        self.assertIn("-FIX.check.log", self.task["checked"]["log"])

    def test_a_change_during_the_check_leaves_no_evidence(self):
        self.turn(check=lambda *args: (self.work / "ajeno.txt").write_text("usuario"))
        self.assertEqual(self.task["phase"], "QA")
        self.assertEqual(git(self.work, "status", "--porcelain"), "")
        self.assertEqual(self.project["head"], self.head())
        self.assertNotIn("checked", self.task)

    def test_a_failed_delivery_or_an_edit_remove_the_evidence(self):
        self.turn()
        self.turn("FAIL")
        self.assertIn("checked", self.task)
        self.turn(check=sandbox.CheckFailed("La prueba falla"))
        self.assertEqual(self.task["phase"], "FIX")
        self.assertNotIn("checked", self.task)
        self.turn()
        self.assertIn("checked", self.task)
        self.project["status"] = "paused"
        self.o.change(dict(action="edit", id=self.pid, task="T001", revision=0, accept="Otro criterio", check="true"))
        self.assertNotIn("checked", self.task)

    def test_watch_mode_and_missing_command_leave_no_evidence(self):
        self.project["mode"] = "watch"
        self.assertEqual(self.turn().call_count, 1)
        self.assertNotIn("checked", self.task)
        self.project["mode"] = "plan"
        self.project["check"] = self.task["check"] = ""
        self.assertEqual(self.turn().call_count, 0)
        self.assertEqual(self.task["phase"], "QA")
        self.assertNotIn("checked", self.task)

    def test_the_duration_is_in_milliseconds(self):
        self.turn(check=lambda *args: time.sleep(0.3))
        self.assertTrue(300 <= self.task["checked"]["ms"] < 3000, self.task["checked"])

    def test_the_growth_includes_a_change_during_the_check(self):
        data = os.urandom(64 << 10)
        with patch("core.office.GROWTH_LIMIT", 20 << 10):
            self.turn(check=lambda *args: (self.work / "ajeno.bin").write_bytes(data))
        self.assertTrue(any("creció" in text for text in self.events()))

    def test_an_approved_task_drops_the_evidence(self):
        self.turn()
        self.turn()
        self.assertEqual(self.task["status"], "done")
        self.assertNotIn("checked", self.task)

    def test_a_failure_after_the_checkpoint_keeps_it(self):
        real = office.checkpoint
        labels = []

        def second(*args):
            labels.append(args[1])
            if len(labels) == 2:
                raise Fault("index.lock ajeno")
            return real(*args)

        self.o.change(dict(action="pause", id=self.pid))
        image = b"\x89PNG" + os.urandom(64 << 10)
        for name, error, broken in (("checkpoint", None, True), ("excepción", RuntimeError("imprevisto"), False),
                                    ("interrupción", sandbox.Stop(), False)):
            with self.subTest(name), patch("core.office.GROWTH_LIMIT", 20 << 10):
                self.pid = self.create(name.replace("ó", "o"))
                self.work = self.root / name.replace("ó", "o")
                base = self.head()
                labels.clear()
                with patch("core.office.checkpoint", second if broken else real):
                    self.turn(check=error, files={"captura.png": image + name.encode()})
                self.assertNotEqual(self.head(), base)
                self.assertEqual(self.project["head"], self.head())
                self.assertEqual((self.task["phase"], self.task["status"], self.task["wip"]), ("DEV", "pending", True))
                self.assertNotIn("checked", self.task)
                text = " ".join(self.events())
                self.assertIn("creció", text)
                self.assertIn("Imágenes versionadas · 1 nueva", text)
                self.turn(write=False)
                self.assertEqual(self.task["phase"], "QA")
                self.o.change(dict(action="pause", id=self.pid))

    def test_a_crash_during_the_check_adopts_the_checkpoint(self):
        class Crash(BaseException):
            pass

        with self.assertRaises(Crash):
            self.turn(check=Crash())
        head = self.head()
        self.assertNotEqual(self.project["head"], head)
        for running in self.o.busy.values():
            running["lease"].close()
        self.load()
        self.assertEqual((self.project["head"], self.task["phase"], self.task["wip"]), (head, "DEV", True))
        self.assertNotIn("checked", self.task)

    def test_the_file_with_the_evidence_is_valid_json_without_output(self):
        self.turn()
        stored = json.loads(self.o.file.read_text())
        self.assertEqual(set(stored[0]["tasks"][0]["checked"]), FIELDS)


class Reuse(Turns):
    """T004: una revisión ordinaria no repite una comprobación larga ya superada."""

    MINUTE = 60_000

    def delivered(self, **changes):
        """Entrega en QA con una evidencia de 43 minutos y los cambios indicados."""
        self.turn()
        self.assertEqual(self.task["phase"], "QA")
        self.task["checked"].update(dict(ms=43 * self.MINUTE), **changes)

    def test_a_long_check_is_not_repeated(self):
        self.delivered()
        log = self.task["checked"]["log"]
        self.assertEqual(self.turn().call_count, 0)
        self.assertEqual((self.task["status"], self.project["status"]), ("done", "done"))
        self.assertIn(f"T001 · Comprobación reutilizada · {log} · 43 min · mismo commit", self.events())

    def test_it_survives_a_restart(self):
        self.delivered()
        self.o.persist()
        self.load()
        self.assertEqual(self.turn().call_count, 0)
        self.assertEqual(self.task["status"], "done")

    def test_the_limits_are_inclusive(self):
        clock = now()
        with patch("core.office.now", lambda: clock):
            self.delivered(ms=10 * self.MINUTE, at=clock - 24 * 60 * self.MINUTE)
            self.assertIsNotNone(office.reusable_check(self.project, self.task))
            for change in (dict(ms=10 * self.MINUTE - 1), dict(at=clock - 24 * 60 * self.MINUTE - 1), dict(at=clock + 1)):
                with self.subTest(change):
                    task = dict(self.task, checked=dict(self.task["checked"], **change))
                    self.assertIsNone(office.reusable_check(self.project, task))

    def test_each_missing_condition_runs_the_check(self):
        minute = self.MINUTE
        cases = dict(
            commit=dict(head="0" * 40), comando=dict(command="otro"), pantalla=dict(display=True),
            version=dict(version="0.0.0"), corta=dict(ms=10 * minute - 1), caducada=dict(at=now() - 1441 * minute),
            futura=dict(at=now() + 60 * minute), malformada=dict(ms="43"), incompleta=dict(log=None),
        )
        self.o.change(dict(action="pause", id=self.pid))
        for name in [*cases, "ausente", "tipo", "auditoria", "vigilancia"]:
            with self.subTest(name):
                self.pid, self.work = self.create(name), self.root / name
                self.delivered(**cases.get(name, {}))
                if name == "ausente":
                    del self.task["checked"]
                elif name == "tipo":
                    self.task["checked"] = [self.task["checked"]]
                elif name == "auditoria":
                    self.task["audit"] = True
                elif name == "vigilancia":
                    self.project["mode"] = "watch"
                copies = []
                checks = self.turn(check=lambda copy, *args: copies.append(
                    (copy != self.work, git(copy, "rev-parse", "HEAD"), git(copy, "status", "--porcelain"))))
                self.assertEqual(checks.call_count, 1)
                self.assertEqual(copies, [(True, self.head(), "")])
                self.assertEqual(self.task["status"], "done")
                self.assertFalse(any("reutilizada" in text for text in self.events()))

    def test_the_check_decides_without_reusable_evidence(self):
        self.delivered(ms=1)
        self.assertEqual(self.turn(check=sandbox.CheckFailed("La prueba falla")).call_count, 2)
        self.assertEqual((self.task["phase"], self.task["status"]), ("FIX", "pending"))

    def test_states_with_bad_evidence_load(self):
        self.delivered()
        good = self.task["checked"]
        for value in (None, 7, "texto", [], {}, dict(good, at="ayer"), dict(good, extra=1)):
            with self.subTest(value=value):
                self.task["checked"] = value
                self.o.persist()
                self.load()
                self.assertEqual(self.task["checked"], value)
                self.assertEqual(bool(office.reusable_check(self.project, self.task)), isinstance(value, dict) and "extra" in value)

    def test_the_command_of_the_task_prevails(self):
        self.project["check"] = "echo proyecto"
        self.task["check"] = "echo tarea"
        self.delivered()
        self.assertEqual(self.task["checked"]["command"], "echo tarea")
        self.assertIsNotNone(office.reusable_check(self.project, self.task))
        self.task["checked"]["command"] = "echo proyecto"
        self.assertIsNone(office.reusable_check(self.project, self.task))

    def test_a_rejection_never_uses_the_evidence(self):
        self.delivered()
        self.assertEqual(self.turn("FAIL").call_count, 0)
        self.assertEqual(self.task["phase"], "FIX")
        self.assertFalse(any("reutilizada" in text for text in self.events()))

    def test_an_external_change_still_blocks_the_approval(self):
        self.delivered()
        with patch("core.office.sandbox.invoke", side_effect=lambda *args, **kwargs: (
                (self.work / "ajeno.txt").write_text("usuario"), dict(result="OK", session="s", note="Listo"))[1]):
            self.o.cycle()
        self.assertEqual(self.task["status"], "blocked")
        self.assertFalse(any("reutilizada" in text for text in self.events()))

    def test_a_change_after_the_verdict_blocks_the_approval(self):
        """La base se verifica también después de reutilizar, justo antes de aprobar."""
        self.delivered()
        real = office.reusable_check

        def late(p, t):
            value = real(p, t)
            if self.o.busy and not (self.work / "ajeno.txt").exists() and self.asked:
                (self.work / "ajeno.txt").write_text("usuario")
            return value

        self.asked = False

        def agent(*args, **kwargs):
            self.asked = True
            return dict(result="OK", session="s", note="Listo")

        with (patch("core.office.reusable_check", late), patch("core.office.sandbox.invoke", side_effect=agent),
              patch.object(self.o, "finish", wraps=self.o.finish) as finish):
            self.o.cycle()
        self.assertEqual(finish.call_args.args[1]["result"], "HALT")
        self.assertEqual(self.task["status"], "blocked")
        self.assertFalse(any("reutilizada" in text for text in self.events()))

    def test_an_interrupted_approval_does_not_announce_it(self):
        self.delivered()
        with patch.object(self.o, "verify_qa_base", side_effect=[None, None, Fault("La entrega cambió")]):
            self.turn()
        self.assertEqual(self.task["status"], "blocked")
        self.assertFalse(any("reutilizada" in text for text in self.events()))


class Notice(Turns):
    """T005: aviso al revisor en el encargo y en la continuación."""

    def prompts(self):
        return (brief(self.project, self.task, False), nudge(self.project, self.task, "SILENT", "Sin recibo"),
                nudge(self.project, self.task, "RETRY", "Corte"))

    def test_the_notice_follows_the_evidence(self):
        self.turn()
        notice = "Custodia ya superó el comando de comprobación completo sobre este mismo commit"
        for prompt in self.prompts():
            self.assertNotIn(notice, prompt)
        self.task["checked"]["ms"] = 43 * 60_000
        for prompt in self.prompts():
            for phrase in (notice + " (43 min)", "No lo repitas entero", "pruebas focalizadas del criterio"):
                self.assertIn(phrase, prompt)
        self.task["audit"] = True
        for prompt in self.prompts():
            self.assertNotIn(notice, prompt)

    def test_the_session_receives_it(self):
        self.turn()
        self.task["checked"]["ms"] = 43 * 60_000
        prompts = []
        with patch("core.office.sandbox.invoke", side_effect=lambda work, log, conf, prompt, *args, **kwargs: (
                prompts.append(prompt), dict(result="OK", session="s", note="Listo"))[1]):
            self.o.cycle()
        self.assertIn("Custodia ya superó", prompts[0])
        self.assertEqual(self.task["status"], "done")


class Complete(Turns):
    """T007: recorrido con la comprobación real en Bubblewrap."""

    def runs(self, minimum):
        """Ejecuciones del comando completo hasta aprobar la tarea."""
        self.project["check"] = self.task["check"] = "test -s archivo.txt && echo comprobado"
        real = sandbox.check
        logs = []

        def check(copy, log, *args):
            real(copy, log, *args)
            logs.append(log.read_text())

        with patch("core.office.REUSE_MIN", minimum):
            self.turn(check=check)
            self.assertEqual(self.task["phase"], "QA")
            self.turn(check=check)
        self.assertEqual(self.task["status"], "done")
        self.assertTrue(all("comprobado" in text for text in logs))
        return len(logs)

    def test_a_reusable_check_runs_once(self):
        self.assertEqual(self.runs(0), 1)
        self.assertTrue(any("Comprobación reutilizada" in text for text in self.events()))

    def test_a_short_check_runs_twice(self):
        self.assertEqual(self.runs(office.REUSE_MIN), 2)
        self.assertFalse(any("Comprobación reutilizada" in text for text in self.events()))


class Validation(unittest.TestCase):
    def test_every_field_and_type_is_required(self):
        good = dict(head="a" * 40, command="true", display=False, version=VERSION, at=1, ms=0, log="1-T001-DEV.check.log")
        self.assertTrue(office.valid_checked(good))
        for bad in (None, [], "x", {}, *(dict(good, **{k: None}) for k in good), dict(good, at=True),
                    dict(good, ms=-1), dict(good, ms=1.5), dict(good, display=0), dict(good, log="../fuera.log"),
                    *({k: v for k, v in good.items() if k != missing} for missing in good)):
            with self.subTest(bad=bad):
                self.assertFalse(office.valid_checked(bad))


if __name__ == "__main__":
    unittest.main()
