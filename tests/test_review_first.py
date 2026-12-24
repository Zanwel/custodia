"""Revisión antes de las comprobaciones largas (SPEC-032)."""

import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from test_long_checks import Turns

from core import office, sandbox, stream
from core.common import Fault, git

MINUTE = 60_000
LONG = 51 * MINUTE
FAILED = sandbox.CheckFailed("La prueba falla")
OVERRUN = sandbox.CheckUnfinished("La comprobación lleva 60 min sin salida nueva. Última línea: caso 41", True)
MANY = sandbox.CheckFailed("Código 1 · Fallaron 5 pruebas", [("a.ts", str(n), "", "") for n in range(5)])
SOME = sandbox.CheckFailed("Código 1 · Fallaron 4 pruebas", [("a.ts", str(n), "", "") for n in range(4)])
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


class ClearResult(Turns):
    """SPEC-035 T002: un resultado claro tras el dictamen favorable no se repite."""

    command, known, another = Delivery.command, Delivery.known, Delivery.another

    def timed(self, minutes, *results):
        """Comprobaciones simuladas que duran esos minutos."""
        real, extra, pending = time.monotonic, [0.0], list(results)

        def check(*args):
            extra[0] += minutes * 60
            if error := pending.pop(0):
                raise error

        with patch("core.office.time.monotonic", lambda: real() + extra[0]):
            return self.turn(check=check).call_count

    def review(self, name, mode="plan", audit=False):
        """Una tarea que ya espera el dictamen de QA."""
        self.another(name)
        self.known()
        self.turn()
        self.assertEqual(self.task["phase"], "QA")
        self.project["mode"] = mode
        if audit:
            self.task["audit"] = True

    def test_a_clear_failure_goes_straight_to_correction(self):
        for name, error, reason in (("muchas", MANY, "fallaron 5 pruebas"), ("corte", OVERRUN, "superó un límite de tiempo")):
            with self.subTest(name):
                self.review(name)
                self.assertEqual(self.timed(10, error), 1)
                self.assertEqual((self.task["phase"], self.task["status"], self.task["qa"]), ("FIX", "pending", 1))
                self.assertTrue(self.task["check_first"])
                self.assertNotIn("qa_gate", self.task)
                self.assertTrue(self.task["note"].startswith(f"Comprobación · {error.args[0].partition(chr(10))[0]}"))
                self.assertEqual("\nCorrige todas" in self.task["note"], error is MANY)
                events = self.events()
                self.assertIn("T001 · QA dio un dictamen favorable. No se repite la comprobación porque "
                              f"{reason}. Pasa a corrección.", events)
                self.assertFalse(any("Repetición" in text or "Fallaron las dos" in text for text in events))
                # La corrección se comprueba antes de volver a QA.
                self.assertEqual(self.timed(10, None), 1)
                self.assertEqual(self.task["phase"], "QA")

    def test_a_doubtful_failure_is_repeated(self):
        for name, minutes, error in (("pocas", 60, SOME), ("corta", 9.9, MANY), ("sincodigo", 60, UNFINISHED)):
            with self.subTest(name):
                self.review(name)
                self.assertEqual(self.timed(minutes, error, error), 2)
                self.assertEqual(self.task["phase"], "FIX")
                self.assertTrue(self.task["note"].startswith("Comprobación inicial · "))
                self.assertTrue(any("Fallaron las dos comprobaciones" in text for text in self.events()))
        # Un resultado claro en la repetición no cambia el texto: hubo dos comprobaciones.
        self.review("segunda")
        self.assertEqual(self.timed(60, SOME, OVERRUN), 2)
        self.assertIn("Fallaron las dos comprobaciones", self.events()[-1])
        self.review("inestable")
        self.assertEqual(self.timed(60, SOME, None), 2)
        self.assertEqual(self.task["status"], "done")

    def test_a_time_limit_is_a_failure_in_every_phase_and_mode(self):
        for mode, audit in (("spec", False), ("plan", True), ("watch", False)):
            with self.subTest(mode=mode, audit=audit):
                self.review(f"{mode}{int(audit)}", mode, audit)
                self.assertEqual(self.timed(480, OVERRUN), 1)
                self.assertEqual((self.task["phase"], self.task["retries"]), ("FIX", 0))
                self.assertIn("Última línea: caso 41", self.task["note"])
        for mode in ("plan", "watch"):
            with self.subTest(development=mode):
                self.another(f"desarrollo{mode}")
                self.project["mode"] = mode
                self.assertEqual(self.timed(480, OVERRUN), 1)
                self.assertEqual((self.task["phase"], self.task["reason"], self.task["failures"], self.task["retries"]),
                                 ("DEV", "GATE", 1, 0))
                prompt = office.nudge(self.project, self.task, self.task["reason"], self.task["note"])
                self.assertIn("la comprobación independiente de Custodia falló:\nLa comprobación lleva 60 min sin salida "
                              "nueva. Última línea: caso 41", prompt)
        # Si se leyó el máximo de pruebas, puede haber más.
        self.review("muchisimas")
        log = self.root / "muchas.log"
        rows = [f"a.spec.ts:1:1 › caso {n}\n" for n in range(stream.TESTS + 1)]
        log.write_text("".join(f"  {n}) {row}" for n, row in enumerate(rows, 1)) + "  10 flaky\n" + "".join(rows[:10]))
        self.timed(10, sandbox.CheckFailed(*stream.check_report(log, 1)))
        self.assertIn("porque fallaron al menos 990 pruebas. Pasa a corrección.", self.events()[-1])
        # La advertencia sobrevive a un relevo, que sustituye el resumen y conserva la enumeración.
        self.turn("YIELD")
        self.assertNotIn("al menos", self.task["note"])
        self.assertIn(Orders.PARTIAL, " ".join(office.brief(self.project, self.task, True).split()))
        # Los demás cortes siguen siendo un fallo técnico.
        self.review("auditoria", audit=True)
        self.assertEqual(self.timed(15, UNFINISHED), 1)
        self.assertEqual((self.task["phase"], self.task["reason"]), ("QA", "RETRY"))

    def test_a_pause_prevails_over_a_clear_failure(self):
        self.review("pausa")

        def check(*args):
            self.o.change(dict(action="pause", id=self.pid))
            raise OVERRUN

        self.assertEqual(self.turn(check=check).call_count, 1)
        self.assertEqual((self.task["phase"], self.task["qa"], self.project["status"]), ("QA", 0, "paused"))
        self.assertFalse(any("dictamen favorable" in text for text in self.events()))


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


class Orders(Turns):
    """T002: reparto de las pruebas y revisión completa en el encargo y en la continuación."""

    FOCUSED = "usa pruebas focalizadas"
    WHOLE = "Custodia ejecuta el comando de comprobación completo sobre tu entrega"
    PENDING = "si tu dictamen es favorable"
    REUSED = "Custodia ya superó el comando"
    DETAILED = "o 1800 en un FAIL"
    COVERED = "cubre las partes del criterio que piden pruebas incluidas en el comando"
    ONLY = ("completo sobre tu entrega, y nada más.", "Custodia no ejecuta las demás: si las pide el criterio o puede romperlas "
            "tu cambio, ejecútalas tú, focalizadas si el criterio no exige la completa, y no las dejes pendientes para Custodia.",
            "No entregues con una prueba rota por tu cambio, esté o no en el comando: corrige el código o, si el criterio cambia "
            "lo que esa prueba espera, actualiza la prueba.", "15 min sin salida ni CPU, 60 min sin salida nueva u 8 h en total", "su avance al menos cada 5 min")
    SCOPE = ("solo cubre lo que incluye su comando", "Obtén tú la evidencia de lo demás",
             "Una ejecución acortada no demuestra una duración exigida, salvo que ese comando incluya la completa.")
    LISTED = ("Para reproducir el fallo bastan las pruebas de la línea «Corrige todas las que fallaron»: no necesitas el comando "
              "completo. Después verifica la corrección como se indica a continuación. Custodia ejecuta")
    PARTIAL = ("La línea «Corrige todas las que fallaron» no cita todas las pruebas que fallaron: empieza por las que cita y busca "
               "las demás. Ejecuta el comando completo si dura menos de 10 minutos. Si dura más, ejecuta por partes los archivos "
               "de prueba que pueda afectar la misma causa. Custodia ejecuta")
    PROOF = "No emitas OK si no has comprobado el resultado."
    DELIVER = ("Si el comando completo dura 10 minutos o más y solo falta la ejecución que hace Custodia, "
               "emite OK: ese OK es lo que la inicia. YIELD es para trabajo tuyo sin terminar o si falta algo externo.")
    ALONE = ("no hagas otro trabajo", "espera a que terminen, también si pasan a segundo plano",
             "Repite aislado un fallo por tiempo agotado antes de tratarlo como un defecto")

    def prompts(self, ms=LONG, mode="plan", kinds=("SILENT", "GATE", "RETRY", "STOP"), **task):
        """Encargo y continuaciones de una tarea con esa duración recordada."""
        t = dict(self.task, **task)
        p = dict(self.project, mode=mode)
        command = t.get("check") or p.get("check")
        p["check_times"] = {office.check_key(command, t["id"]): ms} if command and ms is not None else {}
        texts = [office.brief(p, t, True)] + [office.nudge(p, t, kind, "Motivo") for kind in kinds]
        return [" ".join(text.split()) for text in texts]

    def every(self, prompts, present=(), absent=()):
        for text in prompts:
            for part in present:
                self.assertIn(part, text)
            for part in absent:
                self.assertNotIn(part, text)

    def test_development_and_correction_know_who_runs_the_suite(self):
        cases = [dict(phase="DEV"), dict(phase="FIX"), dict(phase="FIX", audit=True), dict(phase="DEV", mode="watch")]
        for case in cases:
            with self.subTest(case):
                common = (self.WHOLE, self.FOCUSED, "nunca superadas", self.COVERED, *self.ALONE,
                          "prevalece sobre las decisiones anteriores", "e indícalo en tu evidencia")
                self.every(self.prompts(**case), (*common, "duró 51 min: no lo ejecutes entero",
                                                  "donde se te pida ejecutar la comprobación"), (self.PENDING, self.DETAILED))
                for ms in (None, 3 * MINUTE):
                    self.every(self.prompts(ms, **case), (*common, "Si dura 10 minutos o más, no lo ejecutes entero",
                                                          "donde se te pida ejecutar la comprobación"), ("La última vez duró",))

    def test_the_pending_suite_does_not_prevent_the_delivery(self):
        """SPEC-034 T001: el recibo pide OK si y solo si el texto avisa de la ejecución de Custodia."""
        announced = set()
        for phase, audit, mode in (("DEV", False, "plan"), ("FIX", False, "spec"), ("FIX", True, "plan"),
                                   ("DEV", False, "watch"), ("QA", False, "plan"), ("QA", False, "spec"),
                                   ("QA", True, "plan"), ("QA", False, "watch")):
            for check in ("true", ""):
                self.project["check"] = check
                for ms in (None, 3 * MINUTE, LONG):
                    with self.subTest(phase=phase, audit=audit, mode=mode, check=bool(check), ms=ms):
                        deferred = ms == LONG and not audit and mode != "watch"
                        expected = bool(check) and (phase != "QA" or deferred)
                        announced.add(expected)
                        for text in self.prompts(ms, mode, ("SILENT", "GATE", "RETRY", "STOP", "FAIL"),
                                                 phase=phase, audit=audit, check=check):
                            self.assertEqual(self.WHOLE in text or self.PENDING in text, expected)
                            self.assertEqual(self.PROOF + " " + self.DELIVER in text, expected)
                            self.assertEqual(text.count(self.PROOF), 1)
                            self.assertEqual(text.count("ese OK es lo que la inicia"), int(expected))
        self.assertEqual(announced, {True, False})

    def test_the_prompts_say_what_the_command_covers(self):
        """SPEC-035 T003: nadie da por cubierta una prueba que el comando no incluye."""
        kinds = ("SILENT", "GATE", "RETRY", "STOP", "FAIL", "NOCHANGE", "QA_LIMIT")
        for phase in ("DEV", "FIX", "QA"):
            for audit in (False, True):
                for mode in ("plan", "spec", "watch"):
                    for check in ("true", ""):
                        self.project["check"] = check
                        for ms in (None, 3 * MINUTE, LONG):
                            with self.subTest(phase=phase, audit=audit, mode=mode, check=bool(check), ms=ms):
                                prompts = self.prompts(ms, mode, kinds, phase=phase, audit=audit, check=check)
                                only = bool(check) and phase != "QA"
                                scope = bool(check) and phase == "QA" and not audit and mode != "watch"
                                self.every(prompts, self.ONLY if only else (), () if only else self.ONLY)
                                self.every(prompts, self.SCOPE if scope else (), () if scope else self.SCOPE)
                                self.every(prompts, absent=("piden la suite completa",))

    def test_the_prompts_say_whether_the_list_is_complete(self):
        """SPEC-035 T003: la enumeración basta para reproducir el fallo solo si no deja pruebas sin citar."""
        def note(count):
            return "Código 1\n" + stream.failure_list([(f"pruebas/{'x' * 40}{n}.ts", "1", "", "") for n in range(count)])

        cases = {"Código 1": None, note(2): self.LISTED, note(60): self.PARTIAL}
        for phase, check in ((a, b) for a in ("DEV", "FIX", "QA") for b in ("true", "")):
            for text, phrase in cases.items():
                with self.subTest(phase=phase, check=check, phrase=phrase):
                    self.project["check"] = check
                    present = {phrase} - {None} if phase != "QA" and check else set()
                    for ms in (None, LONG):
                        texts = self.prompts(ms, kinds=("GATE", "RETRY", "STOP"), phase=phase, check=check, note=text)
                        self.every(texts, present, {self.LISTED, self.PARTIAL} - present)

    def test_the_scope_accompanies_a_reusable_check(self):
        self.turn()
        self.task["checked"]["ms"] = LONG
        self.every(self.prompts(), (self.REUSED, *self.SCOPE))

    def test_without_a_command_nothing_is_announced(self):
        self.project["check"] = ""
        for phase in ("DEV", "FIX", "QA"):
            with self.subTest(phase):
                self.every(self.prompts(phase=phase, check=""), self.ALONE,
                           ("Custodia ejecuta", self.REUSED))

    def test_the_reviewer_knows_the_check_is_pending(self):
        prompts = self.prompts(phase="QA", kinds=("SILENT", "QA_LIMIT", "STOP"))
        self.every(prompts, ("de unos 51 min", self.PENDING, "ni rechaces la entrega porque esté pendiente",
                             "donde se te pida ejecutar la comprobación, " + self.FOCUSED, self.COVERED, *self.ALONE),
                   (self.REUSED, self.WHOLE))
        for ms in (None, 3 * MINUTE):
            self.every(self.prompts(ms, phase="QA"), self.ALONE, (self.PENDING, self.REUSED))

    def test_the_two_notices_exclude_each_other(self):
        self.turn()
        self.task["checked"]["ms"] = LONG
        self.every(self.prompts(), (self.REUSED,), (self.PENDING,))
        self.task["checked"]["head"] = "0" * 40
        self.every(self.prompts(), (self.PENDING,), (self.REUSED,))

    def test_an_audit_and_watch_review_show_neither_notice(self):
        for case in (dict(audit=True), dict(mode="watch")):
            with self.subTest(case):
                self.every(self.prompts(phase="QA", **case), (*self.ALONE, "máximo 900 caracteres)"),
                           (self.PENDING, self.REUSED, self.WHOLE, self.DETAILED, "sin detenerte en el primer defecto"))

    def test_an_ordinary_review_covers_the_whole_criterion(self):
        for mode in ("plan", "spec"):
            with self.subTest(mode):
                self.every(self.prompts(phase="QA", mode=mode), (
                    "Revisa todo el criterio antes de emitir FAIL", "todos los que encuentres, con el más grave primero",
                    "cada prohibición y restricción", "prevalece sobre las decisiones anteriores", self.DETAILED,
                    "Este límite prevalece sobre cualquier otro"))

    def test_the_turns_send_these_orders(self):
        seen = []

        def spy(target, path, conf, prompt, *args, **kwargs):
            seen.append(" ".join(prompt.split()))
            if self.task["phase"] != "QA":
                (target / "archivo.txt").write_text(f"entrega {len(seen)}")
            return dict(result=results.pop(0), session="ses_1", note=notes.pop(0), commands=1)

        defects = "Defecto más grave. " + "x" * 1762 + " Último defecto."
        self.assertEqual(len(defects), 1797)
        results, notes = ["SILENT", "OK", "SILENT", "FAIL", "OK"], ["Sin recibo", "Listo", "Sin recibo", defects, "Listo"]
        self.project["check_times"] = {office.check_key(self.task["check"] or self.project["check"], "T001"): LONG}
        with (patch("core.office.sandbox.invoke", side_effect=spy), patch("core.office.sandbox.check") as checks):
            for _ in range(5):
                self.task["retry"] = 0
                self.assertTrue(self.o.cycle())
        self.assertEqual(checks.call_count, 0)
        self.every([seen[0], seen[1], seen[4]], (self.WHOLE, "duró 51 min"), (self.PENDING,))
        self.every(seen[2:4], (self.PENDING,), (self.WHOLE,))
        self.assertIn(defects, seen[4])

    def test_the_turns_say_how_to_examine_the_screenshots(self):
        """SPEC-033 T001: el encargo y la continuación dependen de si el modelo admite imágenes."""
        for vision in (True, False):
            with self.subTest(vision=vision):
                self.o.change(dict(action="pause", id=self.pid))
                self.pid = self.create(f"vision{int(vision)}")
                self.o.conf["vision"] = vision
                seen = []

                def spy(target, path, conf, prompt, *args, **kwargs):
                    seen.append((args[4], f"Examina con read, en {sandbox.CAPTURES}" in prompt))
                    return dict(result="SILENT", session="ses_1", note="Sin recibo", commands=1)

                with patch("core.office.sandbox.invoke", side_effect=spy):
                    for _ in range(2):
                        self.task["retry"] = 0
                        self.assertTrue(self.o.cycle())
                self.assertEqual(seen, [(None, vision), ("ses_1", vision)])

    def test_a_long_rejection_is_a_valid_receipt(self):
        reply = sandbox.Reply(1 << 30)
        reply.text, reply.finished = "CUS|T001|FAIL|" + "d" * 1800, True
        self.assertEqual(reply.result("T001"), ("FAIL", "d" * 1800))


@unittest.skipUnless(sandbox.shutil.which("bwrap"), "Falta Bubblewrap")
class Stalled(Turns):
    """SPEC-034 T002: relevos que no cambian el producto."""

    NOTICE = "Ese relevo no cambió código ni pruebas"
    DELIVER = "no cambies de estrategia: haz una comprobación breve y entrega con OK"

    def setUp(self):
        """Una tarea con código, evidencia, una captura y un guion ya guardados por un relevo con avance."""
        super().setUp()
        self.turn("YIELD", files={"evidencia.md": b"0", "captura.PNG": b"0", "guion.sh": b"0", "app.py": b"0"})
        self.assertEqual((self.task["stalls"], self.task["note"]), (0, "Listo"))

    def prompt(self):
        """Encargo que recibiría la sesión siguiente."""
        self.assertIsNone(self.task["session"])
        return " ".join(office.brief(self.project, self.task, False).split())

    def change(self, action, result="YIELD"):
        """Un turno cuyo agente cambia el proyecto con `action`."""
        def agent(target, *args, **kwargs):
            action(target)
            return dict(result=result, session="ses_1", note="Listo", commands=1)

        self.task["retry"] = 0
        with patch("core.office.sandbox.invoke", side_effect=agent), patch("core.office.sandbox.check"):
            self.assertTrue(self.o.cycle())

    def test_three_tracking_handoffs_open_a_recovery_round(self):
        for phase in ("DEV", "FIX"):
            with self.subTest(phase):
                self.task.update(phase=phase, rounds=0, stalls=0, recovery=False)
                for turn in (1, 2, 3):
                    before = self.head()
                    self.turn("YIELD", files={"evidencia.md": f"{phase} {turn}".encode(),
                                              "captura.PNG": f"{phase} {turn}".encode()})
                    self.assertNotEqual(self.head(), before)
                    self.assertEqual((self.project["head"], self.task["phase"]), (self.head(), phase))
                    self.assertEqual(git(self.work, "show", "HEAD:evidencia.md"), f"{phase} {turn}")
                    self.assertEqual((self.task["stalls"], self.task["rounds"]), (turn % 3, turn // 3))
                    self.assertIn(self.NOTICE, self.prompt())
                    self.assertIn(self.DELIVER, self.prompt())
                    self.assertTrue(self.task["note"].endswith("Nota de la sesión: Listo"))
                self.assertTrue(self.task["recovery"])
                self.assertGreater(self.task["retry"], 0)
                self.assertEqual(self.task["status"], "pending")
        self.assertFalse(any(self.NOTICE in event for event in self.events()))
        self.assertNotIn(self.NOTICE, self.task["handoff"]["note"])

    def test_the_chain_ends_blocked(self):
        for turn in range(12):
            self.assertEqual(self.task["status"], "pending")
            self.turn("YIELD", files={"evidencia.md": str(turn + 1).encode()})
        self.assertEqual(self.task["status"], "blocked")

    def test_a_product_change_is_an_advance(self):
        def link(work):
            (work / "evidencia.md").unlink()
            (work / "evidencia.md").symlink_to("app.py")

        actions = dict(
            código=lambda work: (work / "app.py").write_text("1"),
            mixto=lambda work: [(work / name).write_text("2") for name in ("app.py", "evidencia.md")],
            nuevo=lambda work: (work / "nueva.md").write_text("1"),
            borrado=lambda work: (work / "nueva.md").unlink(),
            permiso=lambda work: (work / "evidencia.md").chmod(0o755),
            texto=lambda work: (work / "guion.sh").write_text("1"),
            renombrado=lambda work: (work / "captura.PNG").rename(work / "otra.PNG"),
            enlace=link,
            destino=lambda work: [(work / "evidencia.md").unlink(), (work / "evidencia.md").symlink_to("guion.sh")],
        )
        for name, action in actions.items():
            with self.subTest(name):
                self.task["stalls"] = 2
                self.change(action)
                self.assertEqual((self.task["stalls"], self.task["rounds"], self.task["note"]), (0, 0, "Listo"))
                self.assertNotIn(self.NOTICE, self.prompt())

    def test_without_a_command_any_change_is_an_advance(self):
        self.project["check"] = self.task["check"] = ""
        self.turn("YIELD", files={"evidencia.md": b"1"})
        self.assertEqual((self.task["stalls"], self.task["note"]), (0, "Listo"))

    def test_a_context_rotation_keeps_its_rule(self):
        self.turn("ROTATE", files={"evidencia.md": b"1"})
        self.assertEqual((self.task["stalls"], self.task["note"]), (0, "Listo"))
        self.turn("ROTATE", write=False)
        self.assertEqual((self.task["stalls"], self.task["note"]), (1, "Listo"))

    def test_the_notice_only_describes_the_previous_turn(self):
        for result, check in (("SILENT", None), ("OK", FAILED), ("YIELD", None)):
            with self.subTest(result):
                self.turn("YIELD", files={"evidencia.md": result.encode()})
                self.assertIn(self.NOTICE, self.task["note"])
                self.turn(result, check=check)
                self.assertNotIn(self.NOTICE, self.task["note"])
        self.turn("YIELD", files={"evidencia.md": b"final"})
        self.turn()
        self.assertEqual(self.task["phase"], "QA")
        self.assertNotIn(self.NOTICE, " ".join(office.brief(self.project, self.task, False).split()))
        self.turn("FAIL")
        self.assertEqual(self.task["phase"], "FIX")
        self.assertNotIn(self.NOTICE, self.prompt())

    def test_a_review_handoff_gets_no_notice(self):
        self.turn()
        self.assertEqual(self.task["phase"], "QA")
        self.turn("YIELD")
        self.assertEqual((self.task["stalls"], self.task["note"]), (1, "Listo"))

    def test_without_saved_work_the_notice_does_not_suggest_a_delivery(self):
        self.o.change(dict(action="pause", id=self.pid))
        self.pid, self.work = self.create("vacio"), self.root / "vacio"
        self.turn("YIELD", write=False)
        self.assertIn(self.NOTICE, self.prompt())
        self.assertIn("Completa en esta sesión lo que falte", self.prompt())
        self.assertNotIn(self.DELIVER, self.prompt())

    def test_an_ignored_submodule_is_a_product_change(self):
        (self.work / ".gitmodules").write_text('[submodule "lib"]\n\tpath = lib\n\turl = ./lib\n\tignore = all\n')
        commits = []
        for turn in "12":
            (self.work / "evidencia.md").write_text(turn)
            git(self.work, "add", ".gitmodules", "evidencia.md")
            git(self.work, "update-index", "--add", "--cacheinfo", f"160000,{turn * 40},lib")
            tree = git(self.work, "write-tree")
            commits.append(git(self.work, "-c", "user.name=a", "-c", "user.email=a@example.com",
                               "commit-tree", tree, "-m", turn))
        self.assertFalse(office.only_tracking(self.work, *commits))

    def test_unreadable_commits_count_as_an_advance(self):
        self.assertFalse(office.only_tracking(self.work, "0" * 40, "HEAD"))
        self.assertFalse(office.only_tracking(self.work, "HEAD", "HEAD"))
        office_only = office.only_tracking
        with patch("core.office.only_tracking",
                   side_effect=lambda work, before, after: office_only(work, "0" * 40, after)):
            self.turn("YIELD", files={"evidencia.md": b"1"})
        self.assertEqual((self.task["stalls"], self.task["note"]), (0, "Listo"))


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

    def cut(self, command):
        with self.assertRaises(sandbox.CheckUnfinished) as caught:
            sandbox.check(self.work, self.root / "check.log", command, threading.Event())
        return caught.exception

    def test_the_time_limits_cite_the_last_line(self):
        """SPEC-035 T002: solo los dos límites de una comprobación demasiado larga son un resultado claro."""
        with patch("core.sandbox.CHECK_SILENCE", 1.5):
            error = self.cut(r"printf 'uno\n\033[32mavance 1/9\r\033[32mavance 2/9\033[0m token=abc\n\n'; while :; do :; done")
            self.assertTrue(error.overrun)
            self.assertEqual(str(error), "La comprobación lleva 0.025 min sin salida nueva. "
                                         "Última línea: avance 2/9 token=[oculto]")
            self.assertEqual(str(self.cut("while :; do :; done")), "La comprobación lleva 0.025 min sin salida nueva.")
        with patch("core.sandbox.CHECK_CAP", 1.5):
            # También si el comando vacía su HOME, donde está la marca de que empezó.
            error = self.cut("rm -f ~/check.status; while :; do echo vuelta; sleep 0.1; done")
            self.assertTrue(error.overrun)
            self.assertRegex(str(error), r"^La comprobación supera el límite de .* h\. Última línea: vuelta$")
        with patch("core.sandbox.CHECK_IDLE", 1):
            error = self.cut("echo antes; sleep 60")
            self.assertEqual((error.overrun, "Última línea" in str(error)), (False, False))
            # Sin la marca de inicio pudo fallar el aislamiento: sigue siendo un fallo técnico.
            self.assertIs(self.outcome("rm -f ~/check.status; sleep 60"), Fault)
        self.assertFalse(self.cut("programa-inexistente").overrun)

    def test_a_very_long_last_line_is_not_cited(self):
        log = self.root / "largo.log"
        log.write_text("antes\n" + "x" * 9000)
        self.assertEqual(stream.last_line(log), "")
        log.write_text("x" * 9000 + "\n" + "y" * 300 + "\n \n")
        self.assertEqual(stream.last_line(log), "y" * 200)
        log.write_text("")
        self.assertEqual(stream.last_line(log), "")

    def test_a_broken_sandbox_is_a_technical_failure(self):
        with patch("core.sandbox.isolated", return_value=["bwrap", "--opcion-inexistente"]):
            self.assertIs(self.outcome("true"), Fault)

    @unittest.skipUnless(sandbox.display_ready(), "Pantalla virtual sin preparar")
    def test_the_mark_works_with_the_virtual_display(self):
        self.assertIsNone(self.outcome("true", True))
        self.assertIs(self.outcome("programa-inexistente", True), sandbox.CheckUnfinished)


if __name__ == "__main__":
    unittest.main()
