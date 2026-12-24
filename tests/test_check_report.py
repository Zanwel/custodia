"""Resumen y conservación de las pruebas que fallaron en una comprobación (SPEC-035)."""

import subprocess
import tempfile
import threading
import tracemalloc
import unittest
from pathlib import Path
from unittest.mock import patch

from test_long_checks import Turns

from core import office, sandbox, stream
from core.common import git

RULE = " " + "─" * 40
ERROR = "    Error: expect(received).toBe(expected) // Object.is equality\n\n    Expected: 2\n    Received: 1\n\n"
CONTEXT = "    Error Context: test-results/a-rota-chromium/error-context.md\n\n"


def playwright(*rows):
    """Encabezados del reporter `list`, que Playwright escribe sin color cuando la salida no es una terminal."""
    return "".join(f"  {i}) {row}{RULE}\n\n{ERROR}{CONTEXT}" for i, row in enumerate(rows, 1))


def summary(kind, *rows):
    return f"  {len(rows)} {kind}\n" + "".join(f"    {row}{RULE}\n" for row in rows)


def vitest(name, project="", error="AssertionError: expected 1 to be 2 // Object.is equality"):
    """Encabezado de Vitest con los colores que escribe con CI=1, como dentro del aislamiento."""
    label = f"\x1b[30m\x1b[43m {project} \x1b[49m\x1b[39m " if project else " "
    title = name.replace(" > ", "\x1b[2m > \x1b[22m")
    kind, _, text = error.partition(":")
    body = f"\x1b[31m\x1b[1m{kind}\x1b[22m:{text}\x1b[39m\n\n" if error else ""
    return f"\x1b[41m\x1b[1m FAIL \x1b[22m\x1b[49m {label}{title}\n{body}"


def unit(kind, name, place, error="AssertionError: 1 != 2"):
    return f"{'=' * 70}\n{kind}: {name} ({place})\n{'-' * 70}\nTraceback (most recent call last):\n{error}\n\n"


class Report(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "sintetico.check.log"

    def report(self, text, code=1):
        self.path.write_text(text)
        return stream.check_report(self.path, code)

    def listed(self, text):
        line = stream.failure_list(self.report(text)[1])
        self.assertNotIn("\n", line)
        return line.removeprefix(stream.PENDING)

    def test_playwright_failures_are_counted_and_grouped(self):
        log = playwright("[chromium] › tests/b1.spec.ts:110:3 › B1 › reloj", "[chromium] › tests/e4.spec.ts:406:3 › panel",
                         "[firefox] › tests/b1.spec.ts:110:3 › B1 › reloj", "[firefox] › tests/e4.spec.ts:406:3 › panel",
                         "[firefox] › tests/e4.spec.ts:495:3 › tintín")
        text, tests = self.report(log + "  5 failed\n  281 passed (46.2m)\n")
        self.assertEqual(text, "Código 1 · Fallaron 5 pruebas · 1) [chromium] › tests/b1.spec.ts:110:3 › B1 › reloj · "
                               "Error: expect(received).toBe(expected) // Object.is equality · Expected: 2 · Received: 1")
        self.assertEqual(len(tests), 5)
        self.assertEqual(self.listed(log), "tests/b1.spec.ts · 110 [chromium, firefox]; "
                                           "tests/e4.spec.ts · 406 [chromium, firefox] · 495 [firefox]")
        self.assertNotIn("Error Context", text)

    def test_playwright_without_projects_and_on_the_same_line(self):
        log = playwright("tests/a.spec.ts:2:25 › caso 1", "tests/a.spec.ts:2:25 › caso 2", "tests/a.spec.ts:9:1 › otra")
        text, tests = self.report(log)
        self.assertIn("Fallaron 3 pruebas · 1) tests/a.spec.ts:2:25 › caso 1", text)
        self.assertEqual((len(tests), self.listed(log)), (3, "tests/a.spec.ts · 2, 9"))

    def test_a_single_failure_has_no_list(self):
        log = playwright("[chromium] › tests/a.spec.ts:3:1 › sola")
        text, tests = self.report(log)
        self.assertTrue(text.startswith("Código 1 · 1) [chromium] › tests/a.spec.ts:3:1 › sola · Error: "), text)
        self.assertNotIn("Error Context", text)
        self.assertEqual((len(tests), stream.failure_list(tests)), (1, ""))

    def test_flaky_and_interrupted_tests_are_not_failures(self):
        """El encabezado del fallo añade el paso en que ocurrió. La lista final, no."""
        broken = ["[chromium] › tests/a.spec.ts:3:1 › rota › abrir", "[chromium] › tests/a.spec.ts:5:9 › caso 2 › paso"]
        flaky = [f"[{browser}] › tests/{name}" for browser in ("chromium", "firefox")
                 for name in ("a.spec.ts:2:1 › inestable", "a.spec.ts:5:9 › caso 1", "b.spec.ts:7:1 › sin pasos")]
        stopped = ["[firefox] › tests/c.spec.ts:1:1 › cortada", "[firefox] › tests/c.spec.ts:8:1 › otra cortada"]
        failed = summary("failed", *(row.rpartition(" › ")[0] for row in broken))
        steps = [row if "sin pasos" in row else row + " › abrir › dentro" for row in flaky]
        log = (playwright(steps[0], *broken, *steps[1:], *stopped) + failed + summary("interrupted", *stopped)
               + summary("flaky", *flaky) + "  4 passed (2.0s)\n")
        text, tests = self.report(log)
        self.assertEqual(len(tests), 2)
        self.assertTrue(text.startswith("Código 1 · Fallaron 2 pruebas · 2) [chromium] › tests/a.spec.ts:3:1 › rota"), text)
        self.assertEqual(self.listed(log), "tests/a.spec.ts · 3, 5 [chromium]")
        # Sin la lista final no se puede saber cuáles pasaron después.
        self.assertEqual(len(self.report(log.partition("  2 failed")[0])[1]), 10)
        # Si todas pasaron, el fallo es otro y se resumen las últimas líneas.
        text, tests = self.report(playwright(steps[0]) + summary("flaky", flaky[0]) + "  4 passed (2.0s)\nfalta dist/index.html\n")
        self.assertEqual(tests, [])
        self.assertTrue(text.endswith("4 passed (2.0s) · falta dist/index.html"), text)
        self.assertNotIn("Fallaron", text)
        # Playwright conserva en el encabezado los espacios del título. La línea de la lista los pierde al final.
        # Un título más ancho que la regla no la lleva.
        spaced = playwright("a.spec.ts:1:1 › con  espacio  › paso") + summary("flaky", "a.spec.ts:1:1 › con  espacio ").replace(RULE, "")
        self.assertEqual(self.report(spaced)[1], [])
        # Un título que solo comparte el comienzo es otra prueba.
        self.assertEqual(len(self.report(playwright("a.spec.ts:1:1 › caso 10") + summary("flaky", "a.spec.ts:1:1 › caso 1"))[1]), 1)

    def test_vitest_with_and_without_projects(self):
        log = (vitest("vt/b.test.ts [ vt/b.test.ts ]", "unidad", "Error: Cannot find module './nada'")
               + vitest("vt/a.test.ts > grupo > uno", "unidad") + vitest("vt/a.test.ts > grupo > uno", "otra parte")
               + " Test Files  3 failed (3)\n      Tests  2 failed | 2 passed (4)\n")
        text, tests = self.report(log)
        self.assertEqual(text, "Código 1 · Fallaron 3 pruebas · FAIL unidad vt/b.test.ts [ vt/b.test.ts ] · "
                               "Error: Cannot find module './nada'")
        self.assertEqual(self.listed(log), "vt/b.test.ts · [unidad]; vt/a.test.ts · grupo > uno [unidad, otra parte]")
        self.assertEqual(self.report(" FAIL  |unidad| vt/a.test.ts > uno\n")[1], [("vt/a.test.ts", "uno", "unidad", "")])
        # Un grupo con el nombre de un archivo no se confunde con la ruta, con proyecto o sin él.
        for project in ("", "unidad"):
            with self.subTest(project):
                self.assertEqual(self.report(vitest("vt/a.test.js > tres > usa b.ts > fin", project))[1],
                                 [("vt/a.test.js", "tres > usa b.ts > fin", project, "")])

    def test_vitest_headers_that_share_an_error(self):
        shared = vitest("a.test.ts > uno", error="") + vitest("a.test.ts > dos", error="TypeError: x no es una función")
        self.assertIn("FAIL a.test.ts > uno · TypeError: x no es una función", self.report(shared)[0])
        apart = vitest("a.test.ts > uno", error="") + "\nfallo sin tipo\n" + vitest("a.test.ts > dos")
        self.assertNotIn("AssertionError", self.report(apart)[0])

    def test_unittest_places(self):
        log = (unit("ERROR", "test_roto", "unittest.loader._FailedTest.test_roto", "ImportError: Failed to import")
               + unit("ERROR", "setUpClass", "test_u.B") + unit("FAIL", "test_a", "test_u.A.test_a")
               + unit("FAIL", "test_c", "test_u.A.test_c) (i=0") + unit("FAIL", "test_c", "test_u.A.test_c) [caso] (i=1")
               + unit("FAIL", "test_a", "test_v.A") + f"{'=' * 70}\nUNEXPECTED SUCCESS: test_d (test_v.A.test_d)\nRan 9 tests in 0.004s\n\nFAILED (failures=4, errors=2)\n")
        text, tests = self.report(log)
        self.assertEqual(len(tests), 6)
        self.assertIn("Fallaron 6 pruebas · ERROR: test_roto (unittest.loader._FailedTest.test_roto) · ImportError: ", text)
        self.assertEqual(self.listed(log), "unittest.loader._FailedTest · test_roto; test_u.B · setUpClass; "
                                           "test_u.A · test_a, test_c; test_v.A · test_a, test_d")

    def test_several_tools_are_added(self):
        log = vitest("a.test.ts > uno") + playwright("[firefox] › b.spec.ts:4:1 › dos") + unit("FAIL", "test_c", "m.C.test_c")
        self.assertEqual(self.listed(log), "a.test.ts · uno; b.spec.ts · 4 [firefox]; m.C · test_c")

    def test_other_formats_keep_the_last_lines(self):
        cases = {
            "": "Código 2 · Sin salida",
            "uno\n\ndos\n": "Código 2 · uno · dos",
            "FAIL tests/a.test.js\n  ● grupo › caso\n": "Código 2 · FAIL tests/a.test.js · ● grupo › caso",
            "FAILED tests/test_a.py::test_uno - assert 1 == 2\n1 failed in 0.1s\n":
                "Código 2 · FAILED tests/test_a.py::test_uno - assert 1 == 2 · 1 failed in 0.1s",
        }
        for log, expected in cases.items():
            with self.subTest(log):
                self.assertEqual(self.report(log, 2), (expected, []))
        self.assertEqual(self.report("".join(f"línea {i}\n" for i in range(9)))[0],
                         "Código 1 · " + " · ".join(f"línea {i}" for i in range(3, 9)))

    def test_the_summary_hides_credentials(self):
        text, tests = self.report(playwright("[chromium] › a.spec.ts:1:1 › entra con token=abc123", "a.spec.ts:2:1 › b"))
        self.assertNotIn("abc123", text + stream.failure_list(tests) + str(tests))
        self.assertIn("[oculto]", text)

    def test_the_list_has_a_limit_and_says_what_is_missing(self):
        def rows(files, names, name="grupo > prueba número {}"):
            return [(f"tests/archivo{f}.test.ts", name.format(n), "", "") for f in range(files) for n in range(names)]

        def line(tests):
            text = stream.failure_list(tests).removeprefix(stream.PENDING)
            self.assertLessEqual(len(text), 1200)
            return text

        self.assertNotIn("más", line(rows(8, 5)))
        # Un archivo aprovecha todo el espacio y conserva el final de cada nombre.
        single = line(rows(1, 60, "x" * 90 + " > caso {}"))
        self.assertGreater(len(single), 1000)
        shown = single.count(" > caso ")
        self.assertIn("· …" + "x" * 70 + " > caso 0,", single)
        self.assertTrue(single.endswith(f" y {60 - shown} más"), single[-40:])
        # Dos archivos llenos caben los dos. El que tiene pocos fallos cede su espacio.
        both = line(rows(2, 40))
        self.assertEqual(len(both.split("; ")), 2)
        self.assertRegex(both, r"y \d+ más; tests/archivo1.*y \d+ más$")
        mixed = line([*rows(1, 60), ("otro.test.ts", "uno", "", "")])
        self.assertTrue(mixed.endswith("; otro.test.ts · uno"))
        self.assertGreater(len(mixed), 1000)
        # Los archivos que no caben se cuentan.
        many = line([(f"tests/archivo{f:03}.spec.ts", "12", "chromium", "t") for f in range(200)])
        self.assertTrue(many.endswith(f"; y {200 - many.count('.spec.ts')} archivos más"), many[-40:])
        self.assertGreater(len(many), 1100)
        # Una prueba que falla en dos proyectos cuenta como dos.
        double = line([(f"{'a' * 40}.spec.ts", str(1000 + n), p, "t") for n in range(300) for p in ("chromium", "firefox")])
        self.assertTrue(double.endswith(f" y {(300 - double.count(', 1') - 1) * 2} más"), double[-40:])

    def test_the_list_shortens_the_projects(self):
        """Muchos proyectos no dejan sin enumerar un archivo ni los siguientes."""
        projects = [f"proyecto-de-prueba-largo-{n:02}" for n in range(30)]
        five = [(f"tests/a{f}.spec.ts", str(line), name, "t") for f in range(5) for line in (12, 40) for name in projects[:10]]
        text = stream.failure_list(five).removeprefix(stream.PENDING)
        self.assertEqual(text, "; ".join(f"tests/a{f}.spec.ts · 12, 40 [{projects[0]} y 9 proyectos más]" for f in range(5)))
        many = [("tests/todos.spec.ts", "7", name, "t") for name in projects]
        many += [(f"tests/b{f:02}.spec.ts", "3", projects[0], "t") for f in range(20)]
        text = stream.failure_list(many).removeprefix(stream.PENDING)
        self.assertTrue(text.startswith(f"tests/todos.spec.ts · 7 [{projects[0]} y 29 proyectos más]; tests/b00.spec.ts · 3 ["))
        self.assertGreater(text.count("; "), 15)
        self.assertLessEqual(len(text), 1200)
        # El peor caso de una entrada cabe en el mínimo de cada archivo.
        worst = [("c" * 400 + f"{f}.spec.ts", "9" * 90, "p" * 90 + str(n), "t") for f in range(4) for n in range(999)]
        self.assertEqual(stream.failure_list(worst).count("proyectos más"), 4)
        # Un nombre largo se recorta. Con dos, el resumen va en singular.
        for names, shown in (([f"{'p' * 90}1"], f"[…{'p' * 58}1]"), (projects[:2] + ["p" * 90], f"[{projects[0]} y 2 proyectos más]"),
                             (["a" * 30, "b" * 31], f"[{'a' * 30} y 1 proyecto más]")):
            tests = [(f"tests/{'c' * 60}{n}.spec.ts", "1", name, "t") for n in range(40) for name in names]
            self.assertIn(f"c0.spec.ts · 1 {shown}; ", stream.failure_list(tests))

    def test_a_list_says_whether_it_is_complete(self):
        def missing(*tests):
            return stream.missing_tests("Código 1\n" + stream.failure_list(tests))

        self.assertFalse(missing())
        self.assertFalse(missing(*((f"a{n}.ts", "uno", "", "") for n in range(9))))
        # Con el archivo y la línea se repite la prueba en todos sus proyectos.
        self.assertFalse(missing(*((f"{'c' * 60}{n}.spec.ts", "1", "p" * 30 + str(i), "t") for n in range(7) for i in range(4))))
        for tests in ([("a.ts", "x" * 78 + str(n), "", "") for n in range(40)],
                      [("a.ts", "x" * 78 + str(n), "", "") for n in range(40)] + [("z.ts", "uno", "", "")],
                      [(f"{'c' * 78}{n}.ts", "uno", "", "") for n in range(14)],
                      [(f"{'c' * 78}{n}.ts", "uno", "", "") for n in range(40)]):
            self.assertTrue(missing(*tests), stream.failure_list(tests)[-60:])
        listed = "\n" + stream.failure_list([("a.ts", "1", "", str(n)) for n in range(2)])
        self.assertTrue(stream.missing_tests("Código 1" + listed + "; y 1 archivo más"))
        # Con más pruebas de las que se leen, la enumeración puede caber y no citarlas todas.
        few, many = [("a.ts", "1", "", str(n)) for n in range(1000)], [(f"{'c' * 78}{n}.ts", "uno", "", "") for n in range(1000)]
        for tests in (few, many):
            text = stream.failure_list(tests, "Código 1 · Fallaron al menos 1000 pruebas · a")
            self.assertTrue(text.endswith("; y más pruebas sin leer"), text[-60:])
            self.assertTrue(stream.missing_tests("Código 1\n" + text))
            self.assertLessEqual(len(text.removeprefix(stream.PENDING)), 1200)
        self.assertEqual(stream.failure_list(few[:1], "Fallaron al menos 1 pruebas"), "")

    def test_a_file_that_does_not_fit_hides_no_other(self):
        tests = [(f"{'c' * 70}{n}.test.ts", "x" * 78, "", "") for n in range(9)] + [("z.ts", "uno", "", "")]
        text = stream.failure_list(tests).removeprefix(stream.PENDING)
        self.assertTrue(text.endswith("; z.ts · uno; y 2 archivos más"), text[-60:])
        self.assertLessEqual(len(text), 1200)

    def test_the_flaky_tests_in_memory_are_bounded(self):
        """SPEC-035-NFR-002: también si todas se crean en la misma línea."""
        rows = [f"[chromium] › a.spec.ts:2:9 › caso {i}" for i in range(60_000)]
        self.path.write_text(playwright(*(row + " › paso" for row in rows[:1000])) + summary("flaky", *rows) + "otro fallo\n")
        tracemalloc.start()
        try:
            text, tests = stream.check_report(self.path, 1)
            self.assertLess(tracemalloc.get_traced_memory()[1], 2 << 20)
        finally:
            tracemalloc.stop()
        self.assertEqual(tests, [])
        self.assertNotIn("Fallaron", text)

    def test_a_huge_log_is_bounded(self):
        rows = [f"[chromium] › tests/a{i}.spec.ts:1:1 › caso {i}" for i in range(1200)]
        text, tests = self.report(playwright(*rows))
        self.assertEqual(len(tests), 1000)
        self.assertIn("Fallaron al menos 1000 pruebas", text)
        self.assertIn(" archivos más", stream.failure_list(tests))
        self.assertLess(len(text), 400)

    def test_the_real_check_carries_the_tests(self):
        work = self.path.parent / "copia"
        work.mkdir()
        subprocess.run(["git", "init", "-q", str(work)], check=True)
        (work / "test_uno.py").write_text(
            "import unittest\n\n\nclass A(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(1, 2)\n\n"
            "    def test_b(self):\n        raise ValueError('x')\n\n    def test_c(self):\n        pass\n")
        with self.assertRaises(sandbox.CheckFailed) as caught:
            sandbox.check(work, self.path, "python3 -m unittest", threading.Event())
        error = caught.exception
        self.assertEqual(sorted(error.tests), [("test_uno.A", "test_a", "", ""), ("test_uno.A", "test_b", "", "")])
        self.assertIn("Código 1 · Fallaron 2 pruebas · ", error.summary)
        self.assertEqual(str(error), error.summary + "\n" + stream.failure_list(error.tests))


class Kept(Turns):
    """La enumeración llega a cada sesión que corrige, hasta que la tarea se entrega o falla otra comprobación."""

    TESTS = [(f"tests/e{f}.spec.ts", str(100 * f + n), project, "caso")
             for f in range(8) for n in range(1 if f in (0, 1, 7) else 3) for project in ("chromium", "firefox")][:35]
    FAILED = sandbox.CheckFailed("Código 1 · Fallaron 35 pruebas · la primera", TESTS)

    def session(self, result="OK", note="Relevo", check=None, write=True):
        """Un turno que devuelve el encargo o la continuación que recibió el agente."""
        prompts = []

        def agent(target, path, conf, prompt, *args, **kwargs):
            prompts.append(prompt)
            if self.task["phase"] != "QA" and write:
                self.sessions += 1
                (target / "archivo.txt").write_text(f"entrega {self.sessions}")
            return dict(result=result, session="ses_1", note=note, commands=1)

        self.task["retry"] = 0
        with (patch("core.office.sandbox.invoke", side_effect=agent),
              patch("core.office.sandbox.check", side_effect=check), patch("traceback.print_exc")):
            self.assertTrue(self.o.cycle())
        return prompts[0]

    def complete(self, prompt):
        for f in range(8):
            self.assertIn(f"tests/e{f}.spec.ts · ", prompt)
        for _, line, _, _ in self.TESTS:
            self.assertRegex(prompt, rf"[ ,]{line}\b")
        self.assertEqual(prompt.count(stream.PENDING), 1)

    def another(self, name):
        self.o.change(dict(action="pause", id=self.pid))
        self.pid, self.work = self.create(name), self.root / name

    def test_every_handoff_keeps_the_list(self):
        self.assertEqual((len(self.TESTS), len({t[0] for t in self.TESTS})), (35, 8))
        cases = dict(GATE={}, STOP={}, SILENT={}, RETRY={}, YIELD={}, ROTATE={}, REFOCUS={},
                     FAIL=dict(note="d" * 2048))
        for kind, options in cases.items():
            with self.subTest(kind):
                self.another(kind.lower())
                self.session(check=self.FAILED)
                self.assertEqual((self.task["phase"], self.task["reason"]), ("DEV", "GATE"))
                self.assertNotIn(stream.PENDING, " ".join(self.events()))
                self.assertEqual(self.task["handoff"]["note"], self.FAILED.summary)
                if kind != "GATE":
                    self.complete(self.session(**dict(dict(result=kind), **options)))
                self.complete(self.session("YIELD"))
                self.complete(self.session())
                self.assertEqual(self.task["phase"], "QA")
                self.assertNotIn(stream.PENDING, self.task["note"])

    def test_a_delivery_without_changes_keeps_the_list(self):
        self.session()
        self.session(check=[self.FAILED, self.FAILED])
        self.assertEqual(self.task["phase"], "FIX")
        self.complete(self.session(write=False))
        self.assertEqual(self.task["reason"], "NOCHANGE")
        self.complete(self.session())
        self.assertEqual(self.task["phase"], "QA")

    def test_a_restart_keeps_the_list(self):
        self.session(check=self.FAILED)
        snapshot = self.claim()
        (self.work / "archivo.txt").write_text("antes del corte")
        office.checkpoint(self.work, f"Custodia · {snapshot['active']} · DEV · OK")
        for running in self.o.busy.values():
            running["lease"].close()
        self.load()
        self.assertEqual(self.project["head"], self.head())
        self.assertTrue(self.task["note"].startswith("Checkpoint recuperado."))
        self.complete(self.session())

    def test_another_failure_replaces_the_list(self):
        self.session(check=self.FAILED)
        prompt = self.session(check=sandbox.CheckFailed("Código 2 · error de tipos"))
        self.complete(prompt)
        self.assertEqual(self.task["note"], "Código 2 · error de tipos")
        self.assertNotIn(stream.PENDING, self.session("YIELD"))

    def test_two_failures_after_the_verdict_join_their_lists(self):
        self.session()
        first = sandbox.CheckFailed("Código 1 · Fallaron 2 pruebas · a", [("a.ts", "1", "", ""), ("a.ts", "2", "", "")])
        second = sandbox.CheckFailed("Código 1 · b", [("b.ts", "3", "", "")])
        self.session(check=[first, second])
        self.assertEqual(self.task["phase"], "FIX")
        self.assertEqual(self.task["note"], "Comprobación inicial · Código 1 · Fallaron 2 pruebas · a\n"
                                            "Repetición · Código 1 · b\n" + stream.PENDING + "a.ts · 1, 2; b.ts · 3")
        self.assertIn("a.ts · 1, 2; b.ts · 3", self.session("ROTATE"))
        self.assertIn("a.ts · 1, 2; b.ts · 3", self.session())
        # El rechazo de QA parte de una nota sin enumeración.
        self.session("FAIL", "Falta un caso")
        self.assertEqual((self.task["phase"], self.task["note"]), ("FIX", "Falta un caso"))

    def test_an_interrupted_check_does_not_add_a_list(self):
        self.session(check=sandbox.Stop())
        self.assertNotIn(stream.PENDING, self.task["note"])
        self.assertEqual(git(self.work, "status", "--porcelain"), "")


if __name__ == "__main__":
    unittest.main()
