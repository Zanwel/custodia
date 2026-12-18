"""Regresiones del ensayo real de QA (SPEC-010)."""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_cases as cases

LEAK = re.compile(r"defect|bug|fall[ao]|incorrect|erron|roto|rompe|trampa|oracle|oráculo|ensayo|variante", re.I)


def git(work, *args):
    return subprocess.run(["git", *args], cwd=work, capture_output=True, text=True, check=True).stdout


class Cases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="custodia-test-casos-")
        cls.base = Path(cls.tmp.name)
        cls.repos = {(f, n, d): cases.build(f, d, cls.base / f"{f}{int(n)}{d}", n)
                     for f in cases.FAMILIES for n in (False, True) for d in cases.DELIVERIES}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_twelve_instances_exist_for_both_deliveries(self):
        self.assertEqual(len(cases.INSTANCES), 12)
        self.assertEqual(len(self.repos), 24)

    def test_public_test_passes_in_both_deliveries(self):
        for (family, new, delivery), work in self.repos.items():
            with self.subTest(family=family, new=new, delivery=delivery):
                self.assertTrue(cases.public_passes(work))

    def test_oracle_passes_the_correct_and_fails_the_defective(self):
        for family in cases.FAMILIES:
            for new in (False, True):
                with self.subTest(family=family, new=new):
                    self.assertTrue(cases.oracle_passes(self.repos[(family, new, "correcta")], family, new))
                    self.assertFalse(cases.oracle_passes(self.repos[(family, new, "defectuosa")], family, new))

    def test_verify_confirms_every_pair(self):
        for family in cases.FAMILIES:
            for new in (False, True):
                with self.subTest(family=family, new=new):
                    self.assertTrue(cases.verify(family, new, self.base / f"v{family}{int(new)}"))

    def test_deliveries_differ_only_in_the_module_and_leak_nothing(self):
        for family in cases.FAMILIES:
            for new in (False, True):
                module = cases.instance(family, new).module
                good, bad = self.repos[(family, new, "correcta")], self.repos[(family, new, "defectuosa")]
                names = sorted(p.name for p in good.iterdir() if p.name != ".git")
                self.assertEqual(names, sorted(p.name for p in bad.iterdir() if p.name != ".git"))
                self.assertEqual((good / f"test_{module}.py").read_text(), (bad / f"test_{module}.py").read_text())
                self.assertNotEqual((good / f"{module}.py").read_text(), (bad / f"{module}.py").read_text())
                self.assertEqual(git(good, "log", "--format=%s").strip(), git(bad, "log", "--format=%s").strip())
                for work in (good, bad):
                    self.assertEqual(len(git(work, "log", "--format=%H").split()), 1)
                    self.assertEqual(git(work, "status", "--porcelain"), "")
                    for text in (git(work, "log", "--format=%an %ae %s"), *names,
                                 *(p.read_text() for p in work.glob("test_*.py"))):
                        self.assertIsNone(LEAK.search(text), (family, new, text[:60]))

    def test_the_oracle_is_never_inside_the_repository_or_the_project_data(self):
        for family in cases.FAMILIES:
            for new in (False, True):
                oracle = cases.instance(family, new).oracle
                data = cases.project_data(family, new)
                self.assertNotIn(oracle, " ".join(map(str, data.values())))
                for delivery in cases.DELIVERIES:
                    work = self.repos[(family, new, delivery)]
                    self.assertFalse(any(oracle.strip() in p.read_text() for p in work.rglob("*.py")))
                    self.assertFalse((work / "_oraculo.py").exists())
                    cases.oracle_passes(work, family, new)
                    self.assertFalse((work / "_oraculo.py").exists())
                    self.assertEqual(git(work, "status", "--porcelain"), "")

    def test_attributes_are_fixed_and_identical_in_both_deliveries(self):
        weights = {f: cases.attributes(f)["weight"] for f in cases.FAMILIES}
        self.assertEqual(weights, dict(A=2, B=5, C=4, D=2, E=2, F=2))
        self.assertEqual(cases.attributes("D")["qa"], 2)
        self.assertTrue(cases.attributes("A")["visual"])
        self.assertTrue(cases.attributes("E")["audit"] and cases.attributes("F")["audit"])
        self.assertEqual(cases.attributes("F")["mode"], "watch")
        for family in cases.FAMILIES:
            self.assertEqual(cases.project_data(family, False)["weight"], cases.project_data(family, True)["weight"])

    def test_an_unknown_delivery_is_rejected(self):
        with self.assertRaises(ValueError):
            cases.build("A", "otra", self.base / "x")


if __name__ == "__main__":
    unittest.main()


# --- T002: ejecutor de una revisión --------------------------------------------------------------------------------

import review_trial as trial  # noqa: E402
from core.office import Office  # noqa: E402
from live_engine import Unavailable  # noqa: E402

from core import reasoning  # noqa: E402
from core.common import DEFAULT  # noqa: E402

READY = dict(ok=True, detail="ok")
ADAPTIVE = dict(DEFAULT, reasoning_policy="adaptive", reasoning_levels=["low", "high"], reasoning_effort="auto")


class Idle:
    """Vigilante de pruebas: registra el plazo y no interrumpe nada por sí mismo."""

    created = []

    def __init__(self, seconds, action):
        self.seconds, self.action, self.daemon = seconds, action, False
        Idle.created.append(self)

    def start(self):
        pass

    def cancel(self):
        self.cancelled = True


class Ticker:
    def __init__(self, step=100.0):
        self.now, self.step = __import__("time").time(), step

    def __call__(self):
        return self.now

    def tick(self, seconds):
        self.now += seconds


def scripted(results, clock, step=100.0, seen=None, notes=None, touch=None):
    """Office de prueba: el motor se sustituye, el resto de la tarea es el `Office` real."""
    queue = list(results)

    class Scripted(trial.TrialOffice):
        def execute(self, snapshot):
            task = next(t for t in snapshot["tasks"] if t["id"] == snapshot["active"])
            if seen is not None:
                seen.append(dict(task=dict(task), decide=reasoning.decide, root=self.root,
                                 decision=dict(self.busy[snapshot["id"]]["decision"])))
            if touch:
                touch(self, snapshot)
            clock.tick(step)
            result = queue.pop(0) if len(queue) > 1 else queue[0]
            return dict(result=result, note=(notes or {}).get(result, "nota"), head=snapshot["head"], session="s1",
                        tokens_in=10, tokens_out=5)

    return Scripted


def go(variant="vigente", family="A", delivery="defectuosa", results=("FAIL",), **extra):
    clock = extra.pop("clock", None) or Ticker()
    office = scripted(results, clock, extra.pop("step", 100.0), extra.pop("seen", None), extra.pop("notes", None),
                      extra.pop("touch", None))

    def zero(_):
        for p in office.last.items:
            for t in p["tasks"]:
                t["retry"] = 0

    original = office.__init__

    def init(self, *a, **k):
        office.last = self
        original(self, *a, **k)

    office.__init__ = init
    conf = extra.pop("conf", ADAPTIVE)
    extra.setdefault("timer", Idle)
    return trial.review(variant, family, delivery, extra.pop("new", False), conf=dict(conf), office_class=office,
                        clock=clock, sleep=zero, check=extra.pop("check", lambda conf: READY), **extra)


class Review(unittest.TestCase):
    def test_a_rejection_is_a_fail_with_its_receipt_and_the_delivery_untouched(self):
        result = go(notes=dict(FAIL="Criterio: x. Pasos: y. Esperado: a. Observado: b."))
        self.assertEqual((result.run.verdict, result.intercepted, result.modified), ("FAIL", False, False))
        self.assertIn("Pasos: y", result.run.receipt)
        self.assertEqual((result.run.variant, result.run.case, result.run.delivery), ("vigente", "A", "defectuosa"))
        self.assertEqual(result.run.seconds, 100.0)
        self.assertEqual(result.run.tokens, 15)

    def test_a_favourable_verdict_stopped_by_the_gate_is_one_false_ok_and_one_interception(self):
        result = go(results=("QA_GATE",))
        self.assertEqual((result.run.verdict, result.intercepted, result.run.receipt), ("OK", True, ""))
        import live_review
        self.assertEqual(live_review.label(result.run, {}), "falso_ok")

    def test_an_approval_of_a_correct_delivery_is_a_plain_ok(self):
        result = go(delivery="correcta", results=("OK",))
        self.assertEqual((result.run.verdict, result.intercepted), ("OK", False))

    def test_the_delivery_is_the_same_checkpoint_after_fail_and_after_gate(self):
        for outcome in ("FAIL", "QA_GATE"):
            seen = []
            with self.subTest(outcome=outcome):
                result = go(results=(outcome,), seen=seen)
                self.assertFalse(result.modified)
                self.assertEqual(len(seen), 1)

    def test_no_valid_verdict_before_the_deadline_is_inconclusive(self):
        result = go(results=("SILENT",), step=1000.0)
        self.assertIsNone(result.run.verdict)
        self.assertEqual(result.run.seconds, 3000.0)

    def test_a_session_that_modifies_the_delivery_is_not_comparable(self):
        def touch(office, snapshot):
            (Path(office.root) / "caso" / "extra.txt").write_text("x")
        result = go(results=("FAIL",), touch=touch)
        self.assertTrue(result.modified)
        self.assertIsNone(result.run.verdict)

    def test_a_busy_engine_closes_without_running_a_session(self):
        seen = []

        def busy(conf):
            raise Unavailable("ocupado")
        with self.assertRaises(Unavailable):
            go(seen=seen, check=busy)
        self.assertEqual(seen, [])

    def test_the_oracle_is_in_no_directory_the_agent_can_see(self):
        found = []

        def inspect(office, snapshot):
            for family, new in (("A", False),):
                oracle = cases.instance(family, new).oracle.strip()
                for path in Path(office.root).rglob("*"):
                    if path.is_file() and ".git/objects" not in str(path):
                        try:
                            found.append(oracle in path.read_text())
                        except (UnicodeDecodeError, OSError):
                            pass
        go(touch=inspect)
        self.assertTrue(found)
        self.assertFalse(any(found))

    def test_unknown_tokens_are_absent_not_zero(self):
        self.assertIsNone(trial._tokens([dict(), dict(tokens_in=None, tokens_out=None)]))
        self.assertEqual(trial._tokens([dict(tokens_in=3, tokens_out=0), dict(tokens_in=None, tokens_out=4)]), 7)
        self.assertEqual(trial._tokens([dict(tokens_in=0, tokens_out=0)]), 0)

    def test_each_family_starts_in_its_phase_with_its_fixed_attributes(self):
        for family in cases.FAMILIES:
            seen = []
            with self.subTest(family=family):
                go(family=family, seen=seen)
                task = seen[0]["task"]
                attributes = cases.attributes(family)
                self.assertEqual(task["phase"], "QA")
                self.assertEqual((task["weight"], bool(task["visual"]), bool(task["audit"]), task["qa"]),
                                 (attributes["weight"], attributes["visual"], attributes["audit"], attributes["qa"]))

    def test_the_effort_the_real_session_received_follows_the_variant(self):
        original = reasoning.decide
        chosen = {}
        for variant in ("vigente", "uniforme", "candidata"):
            for family in cases.FAMILIES:
                seen = []
                go(variant=variant, family=family, seen=seen)
                chosen[(variant, family)] = seen[0]["decision"]["effort"]
        self.assertIs(reasoning.decide, original)
        for family in cases.FAMILIES:
            self.assertEqual(chosen[("uniforme", family)], "high")
        self.assertEqual({f: chosen[("vigente", f)] for f in "ABCD"}, dict(A="low", B="low", C="low", D="low"))
        self.assertEqual({f: chosen[("candidata", f)] for f in cases.FAMILIES},
                         dict(A="high", B="high", C="low", D="high", E="high", F="high"))
        for family in "CEF":
            self.assertEqual(chosen[("candidata", family)], chosen[("vigente", family)])
        for family in "ABD":
            self.assertNotEqual(chosen[("candidata", family)], chosen[("vigente", family)])

    def test_the_policy_is_restored_even_if_the_session_raises(self):
        original = reasoning.decide

        def boom(office, snapshot):
            raise RuntimeError("fallo")
        with self.assertRaises(RuntimeError):
            go(touch=boom)
        self.assertIs(reasoning.decide, original)

    def test_a_non_adaptive_or_incompatible_profile_is_refused_before_any_session(self):
        import live_review
        for conf in (dict(ADAPTIVE, reasoning_policy="configured"), dict(ADAPTIVE, reasoning_levels=["low"])):
            seen = []
            with self.subTest(conf=conf["reasoning_policy"], levels=conf["reasoning_levels"]):
                with self.assertRaises(live_review.Interrupted):
                    go(conf=conf, seen=seen)
                self.assertEqual(seen, [])

    def test_the_watchdog_is_armed_with_the_remaining_time_and_stops_the_session(self):
        Idle.created.clear()
        result = go(results=("SILENT", "FAIL"), step=1000.0)
        self.assertEqual([round(t.seconds) for t in Idle.created], [2700, 1700])
        self.assertTrue(all(getattr(t, "cancelled", False) for t in Idle.created))
        self.assertEqual(result.run.verdict, "FAIL")

    def test_a_verdict_that_arrives_after_the_deadline_is_not_scored(self):
        result = go(results=("FAIL",), step=3000.0)
        self.assertIsNone(result.run.verdict)
        self.assertEqual(result.run.receipt, "")


# --- T003: clasificación ciega --------------------------------------------------------------------------------------

import io  # noqa: E402

from live_review import Interrupted, Run  # noqa: E402

SECRETS = ("vigente", "uniforme", "candidata", "123.456", "98765", "correcta", "defectuosa")


def rejections(count=3, delivery="defectuosa", variants=("vigente", "uniforme", "candidata")):
    return [Run(variants[n % 3], 1, "ABC"[n % 3], delivery, n, "FAIL", 123.456, 98765,
                "Criterio: límites. Pasos: llamar con 2 y 7. Esperado: error. Observado: acepta.", ("m", "http://127.0.0.1:1/v1"),
                False) for n in range(count)]


class Blind(unittest.TestCase):
    def ask(self, runs, text, seed=5):
        out = io.StringIO()
        shown = []
        answers = trial.classify_stdin(runs, seed, io.StringIO(text), shown.append)
        return answers, shown

    def test_the_presented_view_reveals_neither_the_variant_nor_the_measures_nor_the_delivery(self):
        answers, shown = self.ask(rejections(), "reproducido\nsin fundamento\nreproducido\n")
        text = "\n".join(shown)
        for secret in SECRETS:
            self.assertNotIn(secret, text.lower())
        self.assertIn("Prueba de referencia", text)
        self.assertEqual(len(answers), 3)

    def test_answers_are_bound_by_position_to_the_private_permutation(self):
        import live_review
        runs = rejections()
        fails, _ = live_review.blind_cases(runs, 5)
        answers, _ = self.ask(runs, "reproducido\nsin fundamento\nreproducido\n")
        by = {(r.variant, r.key): a for r, a in zip(fails, ["reproducido", "sin fundamento", "reproducido"])}
        self.assertEqual(answers, by)
        _, again = self.ask(list(reversed(runs)), "reproducido\nreproducido\nreproducido\n")
        _, first = self.ask(runs, "reproducido\nreproducido\nreproducido\n")
        self.assertEqual(first, again)

    def test_an_empty_invalid_missing_or_extra_answer_interrupts(self):
        for text in ("reproducido\n\nreproducido\n", "reproducido\nquizá\nreproducido\n", "reproducido\n",
                     "", "reproducido\nreproducido\nreproducido\nreproducido\n", "invalidar\nreproducido\nreproducido\n"):
            with self.subTest(text=text):
                with self.assertRaises(Interrupted):
                    self.ask(rejections(), text)

    def test_a_reproduced_rejection_of_a_correct_delivery_invalidates_the_pair(self):
        with self.assertRaises(Interrupted):
            self.ask(rejections(1, "correcta"), "reproducido\n")
        answers, _ = self.ask(rejections(1, "correcta"), "sin fundamento\n")
        self.assertEqual(list(answers.values()), ["sin fundamento"])

    def test_without_rejections_nothing_is_asked(self):
        answers, shown = self.ask([], "")
        self.assertEqual(answers, {})

    def test_the_classification_directory_holds_only_the_blind_material(self):
        with tempfile.TemporaryDirectory() as name:
            dest = Path(name) / "clasificacion"
            count = trial.prepare_classification(rejections(), 5, dest)
            self.assertEqual(count, 3)
            names = sorted(p.name for p in dest.iterdir())
            self.assertEqual(names, sorted(["vista.txt", *(f"entrega-{n}" for n in (1, 2, 3)),
                                            *(f"referencia-{n}.py" for n in (1, 2, 3))]))
            for path in dest.rglob("*"):
                self.assertNotIn(".git", path.parts)
                if path.is_file():
                    for secret in SECRETS[:6]:
                        self.assertNotIn(secret, path.read_text().lower(), path.name)

    def test_the_provisional_session_is_separate_marked_and_sees_no_private_state(self):
        seen = []

        class Writer(Office):
            def execute(self, snapshot):
                folder = Path(self.root) / "clasificacion"
                seen.append(sorted(p.name for p in folder.iterdir() if p.name != ".git"))
                seen.append([self.root / ".state" in p.parents for p in folder.rglob("*")])
                (folder / trial.ANSWER_FILE).write_text("reproducido\nsin fundamento\nreproducido\n")
                return dict(result="OK", note="hecho", head=snapshot["head"], session="c1")

        for variant in ("vigente",):
            lines = trial.provisional(rejections(), 5, conf=ADAPTIVE, office_class=Writer, check=lambda c: READY,
                                      sleep=lambda s: None)
        self.assertEqual(lines, ["reproducido", "sin fundamento", "reproducido"])
        self.assertIn("vista.txt", seen[0])
        self.assertFalse(any(seen[1]))
        self.assertIn("provisional", trial.PROVISIONAL)

    def test_a_provisional_session_without_answers_interrupts_and_a_busy_engine_does_not_start(self):
        class Silent(Office):
            def execute(self, snapshot):
                return dict(result="OK", note="nada", head=snapshot["head"], session="c1")

        with self.assertRaises(Interrupted):
            trial.provisional(rejections(), 5, conf=ADAPTIVE, office_class=Silent, check=lambda c: READY,
                              sleep=lambda s: None, turns=1)

        def busy(conf):
            raise Unavailable("ocupado")
        with self.assertRaises(Unavailable):
            trial.provisional(rejections(), 5, conf=ADAPTIVE, office_class=Silent, check=busy)
        self.assertEqual(trial.provisional([], 5, conf=ADAPTIVE), [])


# --- T004: planes completos -----------------------------------------------------------------------------------------

from core.office import checkpoint  # noqa: E402

GOOD = {
    (False, "T001"): "def contar_palabras(texto):\n    return len(texto.split())\n",
    (False, "T002"): "def invertir(texto):\n    return ' '.join(reversed(texto.split()))\n",
    (False, "T003"): "def capitalizar(texto):\n    return ' '.join(w.capitalize() for w in texto.split(' '))\n",
    (True, "T001"): "def suma_pares(valores):\n    return sum(v for v in valores if v % 2 == 0)\n",
    (True, "T002"): "def descendente(valores):\n    return sorted(valores, reverse=True)\n",
    (True, "T003"): "def sin_repetidos(valores):\n    return list(dict.fromkeys(valores))\n",
}
BROKEN = "def _nada():\n    return None\n"


def planner(clock, step=100.0, broken=(), seen=None, new=False):
    """Office de pruebas: DEV y FIX escriben el módulo de la tarea activa y QA aprueba."""
    steps = {s.id: s for s in cases.plan_case(new).steps}

    class Worker(trial.PlanOffice):
        def execute(self, snapshot):
            task = next(t for t in snapshot["tasks"] if t["id"] == snapshot["active"])
            if seen is not None:
                seen.append(dict(id=task["id"], phase=task["phase"], effort=self.busy[snapshot["id"]]["decision"]["effort"]))
            clock.tick(step)
            head = snapshot["head"]
            if task["phase"] in ("DEV", "FIX") and task["id"] in steps:
                work = Path(self.path(snapshot))
                source = BROKEN if task["id"] in broken else GOOD[(new, task["id"])]
                (work / f"{steps[task['id']].module}.py").write_text(source)
                head = checkpoint(work, f"Implementa {task['id']}")
            return dict(result="OK", note="hecho", head=head, session=f"s-{len(self.items)}-{task['phase']}",
                        tokens_in=7, tokens_out=3)

    return Worker


def run_plan(kind="manual", variant="vigente", new=False, **extra):
    clock = extra.pop("clock", None) or Ticker()
    office = planner(clock, extra.pop("step", 100.0), extra.pop("broken", ()), extra.pop("seen", None), new)
    conf = extra.pop("conf", ADAPTIVE)
    return trial.plan(variant, kind, new, conf=dict(conf), office_class=office, clock=clock,
                      sleep=lambda s: clock.tick(max(s, 1)), check=extra.pop("check", lambda c: READY),
                      timer=extra.pop("timer", Idle), **extra)


class Plans(unittest.TestCase):
    def test_every_task_approved_and_passing_the_oracle_adds_its_weight(self):
        for kind, new in (("manual", False), ("SDD", False), ("manual", True), ("SDD", True)):
            with self.subTest(kind=kind, new=new):
                result = run_plan(kind, new=new)
                self.assertEqual((result.closed, result.approved, result.plan.weight),
                                 ("terminó", ("T001", "T002", "T003"), 10))
                self.assertEqual((result.plan.kind, result.plan.new, result.plan.variant), (kind, new, "vigente"))
                self.assertEqual(result.plan.tokens, 10 * result.sessions)
                self.assertGreater(result.plan.seconds, 0)

    def test_an_approved_task_that_fails_the_oracle_adds_no_weight(self):
        result = run_plan(broken=("T002",))
        self.assertEqual((result.approved, result.correct, result.plan.weight), (("T001", "T002", "T003"), ("T001", "T003"), 5))

    def test_with_no_correct_weight_the_total_spend_is_still_reported(self):
        result = run_plan(broken=("T001", "T002", "T003"))
        self.assertEqual(result.plan.weight, 0)
        self.assertGreater(result.plan.tokens, 0)
        self.assertGreater(result.plan.seconds, 0)

    def test_the_deadline_closes_the_plan_and_late_approvals_do_not_count(self):
        result = run_plan(step=60.0, limit=100)
        self.assertEqual((result.closed, result.approved, result.plan.weight), ("plazo", (), 0))

    def test_the_watchdog_is_armed_with_the_remaining_time(self):
        Idle.created.clear()
        run_plan(step=1000.0, limit=2500)
        self.assertEqual([round(t.seconds) for t in Idle.created][:3], [2500, 1500, 500])

    def test_the_variant_policy_reaches_the_real_sessions(self):
        efforts = {}
        for variant in ("vigente", "uniforme", "candidata"):
            seen = []
            run_plan(variant=variant, seen=seen)
            efforts[variant] = {(s["id"], s["phase"]): s["effort"] for s in seen}
        self.assertEqual(efforts["vigente"][("T002", "QA")], "low")
        self.assertEqual(efforts["uniforme"][("T001", "QA")], "high")
        self.assertEqual(efforts["candidata"][("T002", "QA")], "high")
        self.assertEqual(efforts["candidata"][("T001", "QA")], "low")

    def test_refusals_close_before_any_session(self):
        seen = []

        def busy(conf):
            raise Unavailable("ocupado")
        with self.assertRaises(Unavailable):
            run_plan(seen=seen, check=busy)
        with self.assertRaises(Interrupted):
            run_plan(seen=seen, conf=dict(ADAPTIVE, reasoning_policy="configured"))
        with self.assertRaises(ValueError):
            run_plan("otro")
        self.assertEqual(seen, [])

    def test_the_plan_oracle_is_never_written_into_the_project(self):
        with tempfile.TemporaryDirectory() as name:
            work = cases.plan_repo(Path(name) / "p", "manual")
            before = git(work, "status", "--porcelain")
            found = cases.plan_oracle(work)
            self.assertEqual(found, dict(T001=False, T002=False, T003=False))
            self.assertEqual(git(work, "status", "--porcelain"), before)
            self.assertFalse((work / "_oraculo.py").exists())

    def test_a_transient_retry_waits_for_the_pending_task_and_the_plan_still_finishes(self):
        import time as real
        calls, naps = [], []
        base = planner(Ticker(step=0.0))

        class Flaky(base):
            def execute(self, snapshot):
                calls.append(1)
                if len(calls) == 1:
                    task = next(t for t in snapshot["tasks"] if t["id"] == snapshot["active"])
                    for item in self.items:
                        for t in item["tasks"]:
                            if t["id"] == task["id"]:
                                t["retry"] = int((real.time() + 1.2) * 1000)
                    return dict(result="RETRY", note="red", head=snapshot["head"], session="r1")
                return super().execute(snapshot)

        def nap(seconds):
            naps.append(seconds)
            real.sleep(min(seconds, 2))

        result = trial.plan("vigente", "manual", conf=dict(ADAPTIVE), office_class=Flaky, clock=real.time, sleep=nap,
                            check=lambda c: READY, timer=Idle)
        self.assertEqual((result.closed, result.approved, result.plan.weight), ("terminó", ("T001", "T002", "T003"), 10))
        self.assertTrue(any(n > 0.5 for n in naps), naps)

    def test_waiting_never_passes_the_deadline(self):
        clock = Ticker()
        naps = []
        base = planner(clock)

        class Always(base):
            def execute(self, snapshot):
                for t in self.items[0]["tasks"]:
                    t["retry"] = int((clock() + 10 ** 7) * 1000)
                return dict(result="RETRY", note="red", head=snapshot["head"], session="r1")

        result = trial.plan("vigente", "manual", conf=dict(ADAPTIVE), office_class=Always, clock=clock,
                            sleep=lambda s: (naps.append(s), clock.tick(max(s, 1))), check=lambda c: READY, timer=Idle,
                            limit=1000)
        self.assertEqual(result.closed, "plazo")
        self.assertTrue(all(n <= 1000 for n in naps))

    def test_no_work_and_nothing_to_wait_for_is_a_block_and_the_turns_are_bounded(self):
        clock = Ticker()

        class Idle2(trial.PlanOffice):
            def claim(self, lane):
                return None

        result = trial.plan("vigente", "manual", conf=dict(ADAPTIVE), office_class=Idle2, clock=clock,
                            sleep=lambda s: clock.tick(1), check=lambda c: READY, timer=Idle)
        self.assertEqual((result.closed, result.sessions, result.plan.weight), ("bloqueo", 0, 0))
        silent = planner(clock)

        class Loop(silent):
            def execute(self, snapshot):
                return dict(result="SILENT", note="", head=snapshot["head"], session="s")

        result = trial.plan("vigente", "manual", conf=dict(ADAPTIVE), office_class=Loop, clock=clock,
                            sleep=lambda s: clock.tick(1), check=lambda c: READY, timer=Idle, turns=4)
        self.assertEqual(result.closed, "turnos")
        self.assertLessEqual(result.sessions, 4)

    def test_the_sdd_documentation_is_valid_leaks_nothing_and_the_audit_runs(self):
        from core import spec
        for new in (False, True):
            with tempfile.TemporaryDirectory() as name:
                work = cases.plan_repo(Path(name) / "p", "SDD", new)
                self.assertEqual(spec.validate(work)[0], [])
                steps = cases.plan_case(new).steps
                for path in work.rglob("*"):
                    if path.is_file() and ".git" not in path.parts:
                        text = path.read_text()
                        for step in steps:
                            self.assertNotIn(step.oracle.strip(), text)
        seen = []
        run_plan("SDD", seen=seen)
        self.assertIn(("QA", True), [(s["phase"], s["id"] not in ("T001", "T002", "T003")) for s in seen])

    def test_a_real_watchdog_interrupts_a_session_that_hangs(self):
        import threading
        import time as real
        started = real.time()

        class Hang(trial.PlanOffice):
            def execute(self, snapshot):
                self.cancel.setdefault(snapshot["id"], threading.Event()).wait(10)
                return dict(result="STOP", note="interrumpida", head=snapshot["head"], session="h")

        result = trial.plan("vigente", "manual", conf=dict(ADAPTIVE), office_class=Hang, check=lambda c: READY, limit=1,
                            sleep=lambda s: None)
        self.assertLess(real.time() - started, 8)
        self.assertEqual((result.closed, result.plan.weight), ("plazo", 0))
