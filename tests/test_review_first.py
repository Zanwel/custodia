"""Revisión antes de las comprobaciones largas (SPEC-032)."""

import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from test_long_checks import Turns

from core import office, sandbox
from core.common import Fault, git

MINUTE = 60_000
LONG = 51 * MINUTE
FAILED = sandbox.CheckFailed("La prueba falla")
UNFINISHED = sandbox.CheckUnfinished("Comprobación inconclusa · Código 127")


class Delivery(Turns):
    """T001: orden entre la revisión y la comprobación."""

    def command(self):
        return self.task["check"] or self.project["check"]

    def known(self, ms=LONG):
        self.project["check_times"] = {office.check_key(self.command(), "T001"): ms}

    def another(self, name):
        """Otro proyecto. El anterior queda en pausa para que el turno sea del nuevo."""
        self.o.change(dict(action="pause", id=self.pid))
        self.pid, self.work = self.create(name), self.root / name

    def expected(self):
        return office.expected_check(self.project, self.task)

    def test_a_long_check_waits_for_the_verdict(self):
        self.known()
        self.assertEqual(self.turn().call_count, 0)
        self.assertEqual(self.task["phase"], "QA")
        self.assertNotIn("checked", self.task)
        self.assertEqual(self.project["head"], self.head())
        text = "T001 · Entrega guardada. La comprobación completa, de unos 51 min, se ejecutará tras la revisión."
        self.assertEqual(self.events().count(text), 1)
        self.assertFalse(any("Pruebas superadas" in event for event in self.events()))
        # Un rechazo no espera a la comprobación y la corrección tampoco.
        self.assertEqual(self.turn("FAIL").call_count, 0)
        self.assertEqual(self.task["phase"], "FIX")
        self.assertEqual(self.turn().call_count, 0)
        self.assertEqual((self.task["phase"], self.events().count(text)), ("QA", 2))
        # El dictamen favorable no basta: decide la comprobación sobre una copia limpia del commit.
        copies = []
        checks = self.turn(check=lambda copy, *args: copies.append(
            (copy != self.work, git(copy, "rev-parse", "HEAD"), git(copy, "status", "--porcelain"))))
        self.assertEqual(checks.call_count, 1)
        self.assertEqual(copies, [(True, self.head(), "")])
        self.assertEqual(self.task["status"], "done")

    def test_the_specification_mode_also_waits(self):
        self.known()
        for mode, first in (("spec", LONG), ("plan", LONG), ("watch", None)):
            with self.subTest(mode):
                self.assertEqual(office.review_first(dict(self.project, mode=mode), self.task), first)

    def test_a_short_or_unknown_check_goes_first(self):
        for ms in (None, 0, office.REUSE_MIN - 1):
            with self.subTest(ms=ms):
                self.known(ms)
                self.assertIsNone(office.review_first(self.project, self.task))
        self.project.pop("check_times")
        self.assertEqual(self.turn().call_count, 1)
        self.assertIn("checked", self.task)
        self.assertIn("T001 · Pruebas superadas. Pendiente de revisión.", self.events())
        self.known(office.REUSE_MIN)
        self.assertEqual(office.review_first(self.project, dict(self.task, phase="DEV")), office.REUSE_MIN)

    def test_a_failure_after_the_verdict_checks_the_correction_first(self):
        self.known()
        self.turn()
        self.assertEqual(self.turn(check=FAILED).call_count, 2)
        self.assertEqual((self.task["phase"], self.task["check_first"]), ("FIX", True))
        # La corrección se comprueba, falla, se vuelve a comprobar y su evidencia sirve en QA.
        self.assertEqual(self.turn(check=FAILED).call_count, 1)
        self.assertEqual(self.task["phase"], "FIX")
        self.assertEqual(self.turn().call_count, 1)
        self.assertEqual(self.task["phase"], "QA")
        self.assertNotIn("check_first", self.task)
        self.task["checked"]["ms"] = LONG
        self.assertEqual(self.turn().call_count, 0)
        self.assertEqual(self.task["status"], "done")
        self.assertNotIn("check_first", self.task)

    def test_a_failed_development_check_repeats_first(self):
        for error, result in ((FAILED, "GATE"), (UNFINISHED, "RETRY")):
            with self.subTest(result):
                self.another(result.lower())
                self.turn(check=error)
                self.assertEqual((self.task["phase"], self.task["reason"]), ("DEV", result))
                self.known()
                self.assertEqual(self.turn().call_count, 1)
                self.assertEqual(self.task["phase"], "QA")

    def test_an_interrupted_repetition_keeps_the_failure(self):
        for restart in (False, True):
            with self.subTest(restart=restart):
                self.another(f"corte{int(restart)}")
                self.known()
                self.turn()
                self.assertEqual(self.turn(check=[FAILED, sandbox.Stop()]).call_count, 2)
                self.assertEqual(self.task["phase"], "QA")
                if restart:
                    self.load()
                self.turn("FAIL")
                self.assertEqual(self.task["phase"], "FIX")
                self.assertEqual(self.turn().call_count, 1)

    def test_the_failure_is_stored_when_the_check_ends(self):
        """Un cierre brusco durante la repetición tampoco lo pierde."""
        class Crash(BaseException):
            pass

        def crash(**agent):
            with self.assertRaises(Crash):
                self.turn(**agent)
            for running in self.o.busy.values():
                running["lease"].close()
            self.load()

        self.known()
        self.turn()
        crash(check=[FAILED, Crash()])
        self.assertEqual((self.task["phase"], self.task["check_first"]), ("QA", True))
        self.another("desarrollo")
        with patch("core.office.artifacts.preserve", side_effect=Crash()):
            crash(check=FAILED)
        self.assertEqual((self.task["phase"], self.task["check_first"]), ("DEV", True))

    def test_an_edit_forgets_the_failure(self):
        self.turn(check=FAILED)
        self.assertTrue(self.task["check_first"])
        self.project["status"] = "paused"
        self.o.change(dict(action="edit", id=self.pid, task="T001", revision=0, accept="Otro criterio", check="true"))
        self.assertNotIn("check_first", self.task)

    def test_watch_audit_and_missing_command(self):
        self.known()
        self.project["mode"] = "watch"
        self.assertEqual(self.turn(check=lambda *args: self.assertEqual(self.expected(), LONG)).call_count, 1)
        self.project["mode"] = "plan"
        self.known()
        self.task.update(audit=True, phase="FIX", check_first=False)
        self.assertEqual(self.turn().call_count, 1)
        self.assertEqual(self.task["phase"], "QA")
        self.task.update(audit=False, phase="DEV")
        self.project["check"] = self.task["check"] = ""
        self.assertEqual(self.turn().call_count, 0)
        self.assertEqual(self.task["phase"], "QA")
        self.assertFalse(any("Entrega guardada" in event for event in self.events()))

    def test_a_check_without_result_after_the_verdict_goes_to_correction(self):
        self.known()
        self.turn()
        self.assertEqual(self.turn(check=UNFINISHED).call_count, 2)
        self.assertEqual((self.task["phase"], self.task["status"]), ("FIX", "pending"))
        self.assertIn("Código 127", self.task["note"])
        self.assertEqual(self.expected(), LONG)
        self.assertEqual(self.turn().call_count, 1)
        self.assertEqual(self.task["phase"], "QA")

    def test_a_repetition_that_passes_approves(self):
        self.known()
        self.turn()
        self.assertEqual(self.turn(check=[UNFINISHED, None]).call_count, 2)
        self.assertEqual(self.task["status"], "done")

    def test_a_check_that_does_not_start_is_a_technical_failure(self):
        self.known()
        self.turn()
        self.assertEqual(self.turn(check=Fault("Bubblewrap no arranca")).call_count, 1)
        self.assertEqual((self.task["phase"], self.task["reason"]), ("QA", "RETRY"))
        self.assertNotIn("check_first", self.task)

    def test_an_audit_without_result_keeps_its_retry(self):
        self.task.update(phase="QA", audit=True)
        self.assertEqual(self.turn(check=UNFINISHED).call_count, 1)
        self.assertEqual((self.task["phase"], self.task["reason"]), ("QA", "RETRY"))


class Memory(Turns):
    """T001: duración recordada de cada comando."""

    def test_tasks_share_a_command_that_only_changes_its_identifier(self):
        key = office.check_key
        self.assertEqual(key("npm test -- T001.spec.ts", "T001"), key("npm test -- T002.spec.ts", "T002"))
        self.assertEqual(key("run T018.01", "T018.01"), key("run T018.02", "T018.02"))
        for command in ("python3 -m unittest tests.%s", "mvn test -Dtest=app.%s", "run pruebas/%s_caso.py", "run %s."):
            with self.subTest(command):
                self.assertEqual(key(command % "T001", "T001"), key(command % "T002", "T002"))
        self.assertNotEqual(key("npm test", "T001"), key("npm run build", "T001"))
        for command in ("run T0011", "run XT001", "run T001.02", "run T001b"):
            with self.subTest(command):
                self.assertNotEqual(key(command, "T001"), key("run T001", "T001"))

    def test_only_a_result_updates_the_duration(self):
        key = office.check_key(self.task["check"] or self.project["check"], "T001")
        clock = [0.0]

        def check(minutes, error=None):
            def run(*args):
                clock[0] += minutes * 60
                if error:
                    raise error
            return run

        def minutes_known():
            ms = self.project.get("check_times", {}).get(key)
            return None if ms is None else ms // MINUTE

        real = time.monotonic
        with patch("core.office.time.monotonic", lambda: real() + clock[0]):
            for minutes, error, expected in ((3, FAILED, None), (60, UNFINISHED, None), (12, FAILED, 12),
                                             (4, FAILED, 12), (2, None, 2)):
                with self.subTest(minutes=minutes, error=error):
                    self.task.update(phase="DEV", session=None, resume=False, failures=0, same=0, check_first=True)
                    self.turn(check=check(minutes, error))
                    self.assertEqual(minutes_known(), expected)
        self.load()
        self.assertEqual(minutes_known(), 2)

    def test_the_oldest_commands_are_dropped(self):
        project = {}
        for number in range(office.CHECK_TIMES + 5):
            office.remember_check(project, str(number), number)
        office.remember_check(project, "10", 99)
        self.assertEqual(len(project["check_times"]), office.CHECK_TIMES)
        self.assertEqual(list(project["check_times"])[-1], "10")
        self.assertNotIn("4", project["check_times"])

    def test_malformed_states_behave_as_missing(self):
        key = office.check_key(self.task["check"] or self.project["check"], "T001")
        for value in (None, 7, "texto", [], {}, {key: "51"}, {key: True}, {key: -1}, {key: None}, {key: 1e9}):
            with self.subTest(value=value):
                self.project["check_times"] = value
                self.o.persist()
                self.load()
                self.assertIsNone(office.review_first(self.project, self.task))
        for number, value in enumerate(([], 7, None)):
            with self.subTest(turn=value):
                self.o.change(dict(action="pause", id=self.pid))
                self.pid, self.work = self.create(f"mal{number}"), self.root / f"mal{number}"
                self.project["check_times"] = value
                self.assertEqual(self.turn().call_count, 1)
                self.assertEqual(self.task["phase"], "QA")
                self.assertIsInstance(self.project["check_times"][key], int)
        self.task["check_first"] = "sí"
        self.project["check_times"] = {key: LONG}
        self.assertEqual(office.review_first(self.project, dict(self.task, phase="DEV")), LONG)


@unittest.skipUnless(sandbox.shutil.which("bwrap"), "Falta Bubblewrap")
class RealCheck(unittest.TestCase):
    """T001: clasificación del resultado con Bubblewrap real."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.work = self.root / "copia"
        self.work.mkdir()
        subprocess.run(["git", "init", "-q", str(self.work)], check=True)

    def outcome(self, command, display=False):
        try:
            sandbox.check(self.work, self.root / "check.log", command, threading.Event(), display=display)
        except Exception as e:
            return type(e)

    def test_a_command_that_ran_is_told_apart_from_one_that_did_not(self):
        cases = {
            "true": None, "exit 3": sandbox.CheckFailed, "timeout 0.1 sleep 5": sandbox.CheckUnfinished,
            "programa-inexistente": sandbox.CheckUnfinished, "kill -ABRT $$": sandbox.CheckUnfinished,
            "kill -9 -1; sleep 9": sandbox.CheckUnfinished,
            "rm /home/local/check.status; programa-inexistente": sandbox.CheckUnfinished,
        }
        for command, expected in cases.items():
            with self.subTest(command):
                self.assertIs(self.outcome(command), expected)

    def test_the_limits_count_as_a_command_without_result(self):
        with patch("core.sandbox.CHECK_CAP", 1):
            self.assertIs(self.outcome("while :; do echo x; sleep 0.1; done"), sandbox.CheckUnfinished)
        with patch("core.sandbox.CHECK_SILENCE", 1):
            self.assertIs(self.outcome("while :; do :; done"), sandbox.CheckUnfinished)

    def test_a_broken_sandbox_is_a_technical_failure(self):
        with patch("core.sandbox.isolated", return_value=["bwrap", "--opcion-inexistente"]):
            self.assertIs(self.outcome("true"), Fault)

    @unittest.skipUnless(sandbox.display_ready(), "Pantalla virtual sin preparar")
    def test_the_mark_works_with_the_virtual_display(self):
        self.assertIsNone(self.outcome("true", True))
        self.assertIs(self.outcome("programa-inexistente", True), sandbox.CheckUnfinished)


if __name__ == "__main__":
    unittest.main()
