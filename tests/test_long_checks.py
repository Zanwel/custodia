"""Evidencia y reutilización de comprobaciones largas (SPEC-025)."""

import json
import os
import unittest
from unittest.mock import patch

from test_core import Base, job

from core import office, sandbox
from core.common import VERSION, Fault, git, now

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
        self.turn()
        self.assertNotIn("checked", self.task)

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
