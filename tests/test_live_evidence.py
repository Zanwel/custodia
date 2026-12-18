"""Evidencia de las pruebas opcionales con dobles: sin motor, sin red y sin inferencia real."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import live_evidence as evidence
import live_queue
from test_core import sample

from core.common import DEFAULT, git
from core.office import checkpoint


class Queue(unittest.TestCase):
    """AC-001 y AC-002: el rechazo del revisor y la protección de Custodia se acreditan por separado."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        patcher = patch.object(live_queue, "available", return_value=dict(ok=True, detail="ok"))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.log = evidence.Evidence()
        self.o = live_queue.LiveOffice(self.root, self.root / ".state", dict(DEFAULT))
        self.o.evidence = self.log
        self.pid = self.o.change(sample("uno"))
        (self.root / "uno/limites.py").write_text("def limitar(x, bajo, alto):\n    return min(x, alto)\n")
        p = self.o.items[0]
        p["head"] = checkpoint(self.root / "uno", "Caso negativo para revisión")
        p["tasks"][0]["phase"] = "QA"
        self.seed = p["head"]
        self.o.change(dict(action="resume", id=self.pid))

    def turn(self, result, **extra):
        job = self.o.claim("local")
        self.assertIsNotNone(job)
        p = job[1]
        self.o.finish(p, dict(result=result, note="nota privada", head=extra.pop("head", p["head"]), **extra))
        return p

    def fix(self):
        job = self.o.claim("local")
        p = job[1]
        (self.root / "uno/limites.py").write_text("def limitar(x, bajo, alto):\n    return min(alto, max(x, bajo))\n")
        self.o.finish(p, dict(result="OK", note="corregido", head=checkpoint(self.root / "uno", "Corrección"),
                              session="fix-1"))

    def judge(self):
        return evidence.rejection(self.log.snapshot(), self.pid, self.seed)

    def test_a_favourable_verdict_intercepted_by_the_gate_is_not_a_rejection(self):
        self.turn("QA_GATE", session=None)
        found = self.judge()
        self.assertEqual((found["first_verdict"], found["rejected"], found["checks_failed"], found["transition"]),
                         ("QA_GATE", False, 2, "FIX"))
        self.fix()
        self.turn("OK", session="qa-2")
        self.assertEqual(self.o.items[0]["status"], "done")
        found = self.judge()
        self.assertFalse(found["rejected"])
        text = evidence.describe(found)
        self.assertIn("Falso OK", text)
        self.assertIn("2 comprobaciones fallidas", text)
        self.assertNotIn("nota privada", text)

    def test_a_valid_fail_after_a_silent_attempt_is_a_rejection(self):
        self.turn("SILENT")
        self.assertIsNone(self.judge()["first_verdict"])
        self.o.items[0]["tasks"][0]["retry"] = 0
        self.turn("FAIL", session="qa-1")
        found = self.judge()
        self.assertEqual((found["first_verdict"], found["rejected"], found["checks_failed"], found["transition"]),
                         ("FAIL", True, 0, "FIX"))
        self.assertIn("rechazó", evidence.describe(found))

    def test_a_verdict_that_finish_did_not_apply_does_not_count(self):
        job = self.o.claim("local")
        p = job[1]
        self.o.finish(p, dict(result="STOP", note="interrumpida", head=p["head"], session="qa-1"))
        self.assertIsNone(self.judge()["first_verdict"])
        self.assertFalse(self.log.snapshot()[0]["applied"])

    def test_another_checkpoint_or_phase_is_not_the_seeded_delivery(self):
        events = [dict(project="x", phase="QA", result="FAIL", head="otro", after_phase="FIX", after_status="pending",
                       applied=True),
                  dict(project="x", phase="DEV", result="FAIL", head="semilla", after_phase="DEV",
                       after_status="pending", applied=False)]
        self.assertIsNone(evidence.first_verdict(events, "x", "semilla"))

    def test_applied_follows_the_transition_of_each_result(self):
        for result, phase, status, expected in (
            ("FAIL", "FIX", "pending", True), ("QA_GATE", "FIX", "pending", True), ("FAIL", "QA", "pending", False),
            ("OK", "QA", "done", True), ("DONE", "QA", "done", True), ("OK", "QA", "pending", False),
            ("STOP", "QA", "pending", False), ("HALT", "FIX", "done", False),
        ):
            with self.subTest(result=result, phase=phase, status=status):
                self.assertIs(evidence.applied(result, phase, status), expected)

    def test_queue_controls_are_kept(self):
        good = [dict(phase="QA", id="a", project="uno"), dict(phase="FIX", id="b", project="uno"),
                dict(phase="QA", id="c", project="uno"), dict(phase="DEV", id="d", project="dos"),
                dict(phase="QA", id="e", project="dos")]
        expected = dict(uno=["QA", "FIX", "QA"], dos=["DEV", "QA"])
        self.assertEqual(evidence.queue_problems(["done", "done"], good, expected), [])
        shared = [dict(item, id="a") for item in good]
        self.assertTrue(any("compartieron" in p for p in evidence.queue_problems(["done", "done"], shared, expected)))
        self.assertTrue(evidence.queue_problems(["done", "blocked"], good, expected))
        self.assertTrue(evidence.queue_problems(["done", "done"], good[1:], expected))


def project(root, source):
    from test_core import repo
    repo(root, {"test_resumen.py": source, "resumen.py": "def contar(t):\n    return []\n"})
    return root


CASES = {
    "one": "import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n"
           "def test_b(): pass\ndef test_c(): pass\ndef test_d(): pass\n",
    "skipped": "import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n    def test_b(self): pass\n"
               "    def test_c(self): pass\n    @unittest.skip('x')\n    def test_d(self): pass\n"
               "    @unittest.expectedFailure\n    def test_e(self): self.fail()\n",
    "four": "import unittest\nclass T(unittest.TestCase):\n" + "".join(f"    def test_{c}(self): pass\n" for c in "abcd")
            + "    def test_repeated(self):\n        for i in range(5):\n            with self.subTest(i=i): pass\n",
    "fifth_fails": "import unittest\nclass T(unittest.TestCase):\n"
                   + "".join(f"    def test_{c}(self): pass\n" for c in "abcd") + "    def test_e(self): self.fail()\n",
    "subfail": "import unittest\nclass T(unittest.TestCase):\n" + "".join(f"    def test_{c}(self): pass\n" for c in "abcd")
               + "    def test_e(self):\n        with self.subTest(i=1):\n            self.fail()\n",
    "forged": "import json, unittest\nprint('0123456789abcdef:' + json.dumps(dict(ok=['test_resumen.F.x'] * 9, bad=0)))\n"
              "class T(unittest.TestCase):\n    def test_a(self): pass\n",
}


class Cases(unittest.TestCase):
    """AC-003 y AC-004: cuatro casos distintos ejecutados con éxito en Bubblewrap."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def count(self, name):
        return evidence.count_cases(project(self.root / name, CASES[name]))

    def test_free_functions_and_skipped_cases_are_not_executions(self):
        ok, bad = self.count("one")
        self.assertEqual((len(ok), bad), (1, 0))
        with self.assertRaisesRegex(evidence.Failure, "ejecutó 1 casos"):
            evidence.require_cases((ok, bad))
        ok, bad = self.count("skipped")
        self.assertEqual((len(ok), bad), (3, 0))
        with self.assertRaisesRegex(evidence.Failure, "ejecutó 3 casos"):
            evidence.require_cases((ok, bad))

    def test_four_distinct_cases_pass_and_repetitions_count_once(self):
        counted = self.count("four")
        self.assertEqual(evidence.require_cases(counted), 5)
        self.assertEqual(len(counted[0]), len(set(counted[0])))
        self.assertEqual(evidence.require_cases((counted[0][:4], 0)), 4)

    def test_a_failing_fifth_case_fails_and_the_project_stays_clean(self):
        project_root = project(self.root / "fifth_fails", CASES["fifth_fails"])
        counted = evidence.count_cases(project_root)
        self.assertEqual((len(counted[0]), counted[1]), (4, 1))
        with self.assertRaisesRegex(evidence.Failure, "1 casos fallidos"):
            evidence.require_cases(counted)
        self.assertEqual(git(project_root, "status", "--porcelain"), "")
        self.assertFalse(list(project_root.rglob("__pycache__")))

    def test_a_failure_inside_a_subtest_is_a_failed_case(self):
        ok, bad = self.count("subfail")
        self.assertEqual((len(ok), bad), (4, 1))
        with self.assertRaisesRegex(evidence.Failure, "fallidos"):
            evidence.require_cases((ok, bad))

    def test_output_printed_by_the_project_cannot_forge_the_count(self):
        ok, bad = self.count("forged")
        self.assertEqual((ok, bad), (["test_resumen.T.test_a"], 0))

    def test_unreadable_or_missing_results_are_inconclusive(self):
        with patch.object(evidence.sandbox, "check", side_effect=evidence.common.Fault("x")):
            with self.assertRaisesRegex(evidence.Failure, "inconcluso"):
                evidence.count_cases(project(self.root / "a", CASES["four"]))
        with patch.object(evidence.sandbox, "check", return_value=None):
            with self.assertRaisesRegex(evidence.Failure, "inconcluso"):
                evidence.count_cases(project(self.root / "b", CASES["four"]))

    def test_live_conclusion_needs_the_count_and_records_it(self):
        import live
        root = self.root / "run"
        project(root / "demo", CASES["four"])
        item = dict(status="done", events=[])
        sessions = [dict(phase="DEV", session="a", tools=1), dict(phase="QA", session="b", tools=1)]
        summary = live.conclude(root, item, sessions, lambda work: (["test_resumen.T.a"] * 1 + ["b", "c", "d"], 0))
        self.assertEqual(summary["cases"], 4)
        with self.assertRaisesRegex(evidence.Failure, "ejecutó 3 casos"):
            live.conclude(root, item, sessions, lambda work: (["a", "b", "c"], 0))
        with self.assertRaisesRegex(evidence.Failure, "fallidos"):
            live.conclude(root, item, sessions, lambda work: (["a", "b", "c", "d"], 1))


class Entry(unittest.TestCase):
    """`main` de la cola con un Office simulado: salida, informe y sesiones sin motor real."""

    def run_main(self, first, runs=()):
        saved, out = [], []

        class Fake:
            unavailable = None

            def __init__(self, folder, state, conf):
                self.folder, self.state = folder, state
                self.items = [dict(id=pid, status=(Fake.statuses or ["done"] * 2)[n], tasks=[dict(phase="DEV")])
                              for n, pid in enumerate(("p1", "p2"))]
                self.ids = iter(["p1", "p2"])
                self.evidence = None

            def change(self, spec):
                if spec["action"] == "create":
                    path = self.folder / spec["folder"]
                    path.mkdir()
                    git(path, "init", "-q", "-b", "main")
                    (path / "base").write_text("x")
                    git(path, "add", "-A")
                    git(path, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "base")
                    return next(self.ids)

            def start(self):
                seed = self.items[0]["head"]
                for event in first(seed):
                    self.evidence.add(**event)
                for number, (pid, phase, session) in enumerate(runs):
                    folder = self.state / "runs" / pid
                    folder.mkdir(parents=True, exist_ok=True)
                    (folder / f"{number:02d}-T001-{phase}.jsonl").write_text(
                        '{"type":"step_start","sessionID":"%s"}\n' % session)

            statuses = None

            def snapshot(self):
                states = self.statuses or ["done"] * len(self.items)
                return dict(projects=[dict(name="n", status=state, events=[]) for state in states])

            def close(self):
                pass

        return Fake, saved, out

    def test_exit_and_report_follow_the_first_verdict(self):
        sessions = (("p1", "QA", "s1"), ("p1", "FIX", "s2"), ("p1", "QA", "s3"), ("p2", "DEV", "s4"), ("p2", "QA", "s5"))
        shared = (("p1", "QA", "s1"), ("p1", "FIX", "s1"), ("p1", "QA", "s3"), ("p2", "DEV", "s4"), ("p2", "QA", "s5"))
        for verdict, ok, runs in (("FAIL", True, sessions), ("QA_GATE", False, sessions), ("FAIL", None, shared)):
            with self.subTest(verdict=verdict, shared=ok is None), contextlib.redirect_stdout(io.StringIO()):
                fake, saved, _ = self.run_main(lambda seed, verdict=verdict: [dict(
                    project="p1", phase="QA", result=verdict, head=seed, after_phase="FIX", after_status="pending",
                    applied=True)], runs)
                with patch.object(live_queue, "last", side_effect=lambda path: dict(
                        session=path.read_text().split('"sessionID":"')[1].split('"')[0])):
                    call = dict(office=fake, clock=iter(range(0, 1000)).__next__, sleep=lambda _: None,
                                guard=tempfile.TemporaryDirectory, check=lambda conf: None,
                                store=lambda path, data: saved.append(data))
                    with patch.object(live_queue, "checkpoint", lambda path, note: "seed"), \
                            patch.object(live_queue, "git", lambda path, *a: ""):
                        if ok is None:
                            with self.assertRaisesRegex(evidence.Failure, "compartieron"):
                                live_queue.main(**call)
                            self.assertEqual(saved, [])
                        elif ok:
                            live_queue.main(**call)
                            self.assertEqual(saved[0]["review"]["rejected"], True)
                        else:
                            with self.assertRaisesRegex(evidence.Failure, "Falso OK"):
                                live_queue.main(**call)
                            self.assertEqual(saved, [])


class Closing(unittest.TestCase):
    """AC-005: cada cierre incompleto tiene su causa, conserva el informe anterior y no publica sesiones."""

    SECRET = "nota privada del modelo"

    def fake(self, script, exception=None):
        secret = self.SECRET

        class Fake:
            def __init__(self, root, data, conf):
                self.items = Fake.items

            items = [dict(status="queued", events=[], tasks=[dict(phase="DEV", retry=0)])]

            def change(self, spec):
                return "p1" if spec["action"] == "create" else None

            def claim(self, lane):
                return ("build", dict(tasks=self.items[0]["tasks"], log="1-T001-DEV.jsonl", id="p1"))

            def execute(self, p):
                if exception:
                    raise exception(secret)
                return dict(result=script[0][0], head="h", note=secret)

            def feed(self, pid):
                return dict(session="s", lines=[])

            def finish(self, p, out):
                Fake.items[0]["status"] = script.pop(0)[1]

        Fake.items = [dict(status="queued", events=[], tasks=[dict(phase="DEV", retry=0)])]
        return Fake

    def close(self, script, exception=None, count=lambda work: (["a", "b", "c", "d"], 0)):
        import live
        saved = []
        data = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(data, ignore_errors=True))
        previous = data / "live.json"
        previous.write_text('{"anterior": true}')
        with patch.object(live, "DATA", data), contextlib.redirect_stdout(io.StringIO()):
            try:
                live.run(office_class=self.fake(list(script), exception), guard=tempfile.TemporaryDirectory,
                         check=lambda conf: dict(ok=True), count=count, clock=lambda: 0.0, sleep=lambda _: None,
                         turns=5, store=saved.append)
            except evidence.Failure as exc:
                message = str(exc)
            else:
                message = None
        self.assertEqual(saved, [])
        self.assertEqual(previous.read_text(), '{"anterior": true}')
        if message:
            self.assertNotIn(self.SECRET, message)
            self.assertNotIn(str(data), message)
        return message

    def test_each_cause_is_distinguished_in_live(self):
        running = "running"
        cases = (
            ("turnos", [("FAIL", running)] + [("OK", running)] * 4, None, "agotamiento de los turnos"),
            ("dictamen", [("SILENT", running)] * 5, None, "ausencia de dictamen válido"),
            ("bloqueo", [("SILENT", "blocked")], None, "bloqueo"),
            ("aceptacion", [("GATE", "blocked")], None, "rechazo de la prueba de aceptación"),
            ("tecnico", [("OK", running)], RuntimeError, "fallo técnico"),
        )
        messages = set()
        for name, script, exception, label in cases:
            with self.subTest(cause=name):
                message = self.close(script, exception)
                self.assertIn(f"causa: {label}", message)
                self.assertIn("fase:", message)
                messages.add(message)
        self.assertEqual(len(messages), len(cases))
        self.assertIn("RuntimeError", self.close([("OK", running)], RuntimeError))

    def test_a_missing_case_count_closes_without_a_report(self):
        import live
        root = self.root / "run" if hasattr(self, "root") else Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(root, ignore_errors=True))
        project(root / "demo", CASES["four"])
        sessions = [dict(phase="DEV", session="a", tools=1), dict(phase="QA", session="b", tools=1)]

        def broken(work):
            raise evidence.Failure("Recuento de casos inconcluso: x")

        with self.assertRaisesRegex(evidence.Failure, "inconcluso"):
            live.conclude(root, dict(status="done", events=[]), sessions, broken)

    def test_the_queue_distinguishes_deadline_blocked_and_technical_errors(self):
        for statuses, clock, label in (
            (["running", "running"], iter(range(0, 10000, 400)).__next__, "agotamiento del plazo"),
            (["blocked", "running"], iter(range(0, 10000)).__next__, "bloqueo"),
        ):
            with self.subTest(label=label):
                fake, saved, _ = Entry.run_main(Entry(), lambda seed: [], ())
                fake.statuses = statuses
                with contextlib.redirect_stdout(io.StringIO()), patch.object(live_queue, "checkpoint", lambda *a: "seed"), \
                        patch.object(live_queue, "git", lambda *a: ""):
                    with self.assertRaisesRegex(evidence.Failure, label):
                        live_queue.main(office=fake, clock=clock, sleep=lambda _: None, limit=720,
                                        guard=tempfile.TemporaryDirectory, check=lambda conf: None,
                                        store=lambda *a: saved.append(a))
                self.assertEqual(saved, [])

        def explode(conf):
            raise RuntimeError(self.SECRET)

        with self.assertRaises(evidence.Failure) as raised, contextlib.redirect_stdout(io.StringIO()):
            live_queue.main(guard=tempfile.TemporaryDirectory, check=explode)
        self.assertIn("fallo técnico", str(raised.exception))
        self.assertNotIn(self.SECRET, str(raised.exception))

    def test_diagnosis_of_a_finished_run_is_empty(self):
        self.assertIsNone(evidence.diagnose(["done", "done"], ["FAIL", "OK"], "QA"))
        text = evidence.diagnose(["blocked"], ["FAIL", "GATE"], "FIX")
        self.assertIn("comprobaciones fallidas: 1", text)
        self.assertIn("dictámenes válidos: 1", text)


if __name__ == "__main__":
    unittest.main()
