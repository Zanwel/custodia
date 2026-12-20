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
        original = reasoning.decide, reasoning.quality, reasoning.intervene
        chosen = {}
        for variant in ("vigente", "uniforme", "candidata"):
            for family in cases.FAMILIES:
                seen = []
                go(variant=variant, family=family, seen=seen)
                chosen[(variant, family)] = seen[0]["decision"]["effort"]
        self.assertEqual((reasoning.decide, reasoning.quality, reasoning.intervene), original)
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
        original = reasoning.decide, reasoning.quality, reasoning.intervene

        def boom(office, snapshot):
            raise RuntimeError("fallo")
        with self.assertRaises(RuntimeError):
            go(touch=boom)
        self.assertEqual((reasoning.decide, reasoning.quality, reasoning.intervene), original)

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


# --- T005: orquestación -----------------------------------------------------------------------------------------------

import contextlib  # noqa: E402
from unittest.mock import patch  # noqa: E402
import json  # noqa: E402

import live_review  # noqa: E402

CONF = dict(model="local/m", endpoint="http://127.0.0.1:1/v1", reasoning_levels=["low", "high"],
            reasoning_policy="adaptive")
PROFILE = ("local/m", "http://127.0.0.1:1/v1")
SPEED = dict(vigente=60.0, uniforme=95.0, candidata=52.0)


class Fakes:
    """Revisión y plan sustituidos: resultados deterministas y recuento de llamadas."""

    def __init__(self, fail_at=None, intercept=0, pilot=60.0):
        self.runs, self.plans, self.fail_at, self.intercept, self.pilot = [], [], fail_at, intercept, pilot
        self.calls = 0
        self.hit = 0

    def review(self, variant, family, delivery, new=False, *, round=1, rep=0, conf=None, check=None, **extra):
        self.calls += 1
        if self.fail_at == self.calls:
            raise Unavailable("ocupado")
        defect = delivery == "defectuosa"
        verdict = "FAIL" if defect else "OK"
        intercepted = False
        if defect and self.intercept > self.hit and variant == "vigente" and round == 1 and rep == 0:
            verdict, intercepted = "OK", True
            self.hit += 1
        seconds = self.pilot if round == 0 else SPEED[variant] + rep
        run = Run(variant, round, family, delivery, rep, verdict, seconds, 1000 + rep,
                  "Criterio: límites. Pasos: llamar con el valor límite. Esperado: el valor. Observado: otro." if verdict == "FAIL" else "",
                  PROFILE, new)
        self.runs.append(run)
        return trial.Result(run, intercepted, False)

    def plan(self, variant, kind, new=False, *, round=1, conf=None, check=None, **extra):
        self.calls += 1
        if self.fail_at == self.calls:
            raise Unavailable("ocupado")
        from live_review import Plan
        done = Plan(variant, round, kind, 5, self.pilot if round == 0 else SPEED[variant] * 10, 5000, new)
        self.plans.append(done)
        return trial.PlanResult(done, ("T001",), ("T001",), "terminó", 4)


def conduct(data, fakes, **extra):
    extra.setdefault("stdin", io.StringIO("reproducido\n" * (180 - fakes.intercept)))
    extra.setdefault("out", lambda text: None)
    return trial.conduct(dict(CONF), data, review=fakes.review, plan=fakes.plan, guard=contextlib.nullcontext,
                         check=lambda c: READY, **extra)


class Trial(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.data = Path(self.temp.name)
        self.state = self.data / trial.STATE_FILE

    def test_pilot_resumes_and_stops_before_measuring_an_unusable_matrix(self):
        class Plain(Fakes):
            def review(self, *args, **kwargs):
                from dataclasses import replace
                result = super().review(*args, **kwargs)
                return replace(result, run=replace(result.run, receipt=""))

        for failure, calls, pattern in ((16, 16, "ocupado"), (None, 25, "0/12"), (None, 0, "0/12")):
            fake = Plain(fail_at=failure)
            with self.assertRaisesRegex(Interrupted, pattern):
                conduct(self.data, fake)
            self.assertEqual(fake.calls, calls)
        saved = json.loads(self.state.read_text())
        self.assertEqual((len(saved["viability"]), saved["runs"], saved["plans"]), (36, [], []))

    def test_pending_and_saved_classifications_are_bound_to_the_actual_view(self):
        with patch.object(trial, "prepare_classification", return_value=180):
            with self.assertRaisesRegex(Interrupted, "180 recibos pendientes"):
                conduct(self.data, Fakes(), stdin=io.StringIO(""))
            for value in (8, 9):
                saved = json.loads(self.state.read_text())
                row = next(r for r in saved["runs"] if r["verdict"] == "FAIL")
                row["receipt"] = f"Criterio: límites. Pasos: usar {value}."
                trial.write_json(self.state, saved)
                batch = io.StringIO("reproducido\n" * 180)
                fake = Fakes()
                before = self.state.read_bytes()
                with patch.object(trial, "prepare_classification", side_effect=KeyboardInterrupt):
                    with self.assertRaises(KeyboardInterrupt):
                        conduct(self.data, fake, stdin=batch)
                self.assertEqual(self.state.read_bytes(), before)
                with self.assertRaisesRegex(Interrupted, "vista ha cambiado"):
                    conduct(self.data, fake, stdin=batch)
                self.assertEqual(batch.tell(), 0)
                self.assertTrue(conduct(self.data, fake)["verdict"])
                self.assertEqual(fake.calls, 0)
                self.assertNotIn("pending", json.loads(self.state.read_text()))

    def test_a_truncated_batch_blocks_switching_classifier_before_reserving(self):
        with patch.object(trial, "prepare_classification", return_value=180):
            conduct(self.data, Fakes())
        saved = json.loads(self.state.read_text())
        saved["classification"]["answers"].pop()
        trial.write_json(self.state, saved)
        before = self.state.read_bytes()
        with self.assertRaisesRegex(Interrupted, "Falta la clasificación"):
            trial.conduct(dict(CONF), self.data, guard=lambda: self.fail("reserva inesperada"),
                          classifier="provisional", provisional_run=lambda *a, **k: self.fail("inferencia"))
        self.assertEqual(before, self.state.read_bytes())

    def test_invalid_times_and_pilot_order_are_refused_before_reserving(self):
        with self.assertRaises(Interrupted):
            conduct(self.data, Fakes(fail_at=7))
        good = json.loads(self.state.read_text())
        for times in ([], [1, 2], [1, 2, -1], [1, 2, True], [1, 2, float("inf")], ["a", 1, 2], None,
                      good["pilot"]["review_seconds"]):
            bad = dict(good, pilot=dict(good["pilot"], review_seconds=times))
            if times == good["pilot"]["review_seconds"]:
                bad["viability"] = good["viability"][::-1]
            trial.write_json(self.state, bad)
            before = self.state.read_bytes()
            fake = Fakes()
            with self.assertRaises(Interrupted):
                conduct(self.data, fake)
            self.assertEqual(fake.calls, 0)
            self.assertEqual(before, self.state.read_bytes())

    def test_sanitizer_source_is_part_of_configuration(self):
        original = Path.read_bytes
        initial = trial.fingerprint()
        with patch.object(Path, "read_bytes", lambda p: original(p) + (b" " if p.name == "live_review.py" else b"")):
            self.assertNotEqual(initial, trial.fingerprint())

    def test_the_schedule_is_complete_balanced_and_rotated(self):
        items = trial.schedule()
        runs = [i for i in items if i["kind"] == "run"]
        plans = [i for i in items if i["kind"] == "plan"]
        self.assertEqual((len(runs), len(plans)), (360, 24))
        self.assertEqual(len({trial.item_key(i) for i in items}), 384)
        for variant in live_review.VARIANTS:
            self.assertEqual(sum(i["variant"] == variant for i in runs), 120)
        self.assertEqual({(i["round"], i["new"]) for i in runs}, {(1, False), (2, False), (3, False), (4, True)})
        self.assertTrue(all(i["rep"] == 0 for i in runs if i["new"]))
        first = [i["variant"] for i in runs if i["round"] == 1 and i["rep"] == 0][:3]
        second = [i["variant"] for i in runs if i["round"] == 1 and i["rep"] == 1][:3]
        self.assertNotEqual(first, second)
        order = [i["delivery"] for i in runs if i["round"] == 1 and i["rep"] == 0 and i["variant"] == "vigente"]
        self.assertEqual(order[:4], ["correcta", "defectuosa", "defectuosa", "correcta"])
        self.assertEqual(items, trial.schedule())

    def test_a_complete_run_gives_the_verdict_of_the_same_matrix_under_spec_014(self):
        fakes = Fakes()
        result = conduct(self.data, fakes)
        self.assertIn(result["verdict"], ("adoptar candidata", "adoptar uniforme", "conservar la vigente"))
        self.assertFalse(result["provisional"])
        self.assertNotIn(trial.PROVISIONAL, result["text"])
        matrix = live_review.Matrix(fakes.runs[3:] if False else [r for r in fakes.runs if r.round > 0],
                                    [p for p in fakes.plans if p.round > 0],
                                    dict(model=CONF["model"], endpoint=CONF["endpoint"], levels=["high", "low"], present=True))
        classes = live_review.classify(matrix.runs, ["reproducido"] * len([r for r in matrix.runs if r.verdict == "FAIL"]), 7)
        self.assertEqual(live_review.recommend(matrix, classes)[0], result["verdict"])
        saved = json.loads((self.data / trial.RESULT_FILE).read_text())
        self.assertEqual(saved["verdict"], result["verdict"])
        self.assertNotIn("Pasos:", json.dumps(saved))

    def test_the_fixed_configuration_is_recorded_before_anything_runs(self):
        def busy(conf):
            raise Unavailable("ocupado")
        with self.assertRaises(Interrupted):
            trial.conduct(dict(CONF), self.data, review=Fakes().review, plan=Fakes().plan, guard=contextlib.nullcontext,
                          check=busy, out=lambda t: None)
        saved = json.loads(self.state.read_text())
        self.assertEqual(saved["runs"], [])
        self.assertEqual((saved["config"]["model"], saved["config"]["lanes"], saved["config"]["review_limit"],
                          saved["config"]["plan_limit"], saved["config"]["internet"]),
                         ("local/m", 1, 2700, 14400, False))

    def test_a_different_configuration_invalidates_the_state_without_touching_it(self):
        conduct(self.data, Fakes(fail_at=5)) if False else None
        with self.assertRaises(Interrupted):
            conduct(self.data, Fakes(fail_at=5))
        before = self.state.read_bytes()
        with self.assertRaises(Interrupted) as raised:
            trial.conduct(dict(CONF, model="local/otro"), self.data, review=Fakes().review, plan=Fakes().plan,
                          guard=contextlib.nullcontext, check=lambda c: READY, out=lambda t: None)
        self.assertIn("configuración fija", str(raised.exception))
        self.assertEqual(self.state.read_bytes(), before)

    def test_an_interruption_keeps_what_was_measured_and_resuming_does_not_repeat_it(self):
        first = Fakes(fail_at=66)
        with self.assertRaises(Interrupted) as raised:
            conduct(self.data, first)
        self.assertIn("sin veredicto", str(raised.exception))
        self.assertFalse((self.data / trial.RESULT_FILE).exists())
        saved = json.loads(self.state.read_text())
        self.assertEqual(len(saved["runs"]) + len(saved["plans"]), 25)  # el piloto no cuenta
        second = Fakes()
        result = conduct(self.data, second)
        self.assertEqual(second.calls, 384 - 25)
        self.assertTrue(result["verdict"])

    def test_a_busy_engine_in_the_middle_of_a_plan_closes_without_a_verdict(self):
        fakes = Fakes()
        plans = trial.schedule()
        index = next(n for n, i in enumerate(plans) if i["kind"] == "plan")
        fakes.fail_at = 40 + index + 1  # tras ambos pilotos
        with self.assertRaises(Interrupted):
            conduct(self.data, fakes)
        self.assertFalse((self.data / trial.RESULT_FILE).exists())

    def test_a_projection_over_the_budget_closes_after_the_pilot_without_running_the_trial(self):
        fakes = Fakes(pilot=3600.0)
        with self.assertRaises(Interrupted) as raised:
            conduct(self.data, fakes)
        self.assertIn("supera el límite", str(raised.exception))
        self.assertEqual(fakes.calls, 4)
        self.assertEqual(json.loads(self.state.read_text())["pilot"]["plan_seconds"], 3600.0)
        again = Fakes(pilot=3600.0)
        with self.assertRaises(Interrupted):
            conduct(self.data, again)
        self.assertEqual(again.calls, 0)

    def test_an_invalid_missing_or_extra_classification_interrupts_and_is_not_saved(self):
        for text in ("quizá\n" * 180, "reproducido\n", "reproducido\n" * 500):
            with self.subTest(text=text[:12]):
                with self.assertRaises(Interrupted):
                    conduct(self.data, Fakes(), stdin=io.StringIO(text))
                self.assertIsNone(json.loads(self.state.read_text())["classification"])
                self.assertFalse((self.data / trial.RESULT_FILE).exists())

    def test_a_provisional_classification_marks_the_verdict(self):
        def ask(runs, seed, **kw):
            return ["reproducido"] * len([r for r in runs if r.verdict == "FAIL"])
        result = conduct(self.data, Fakes(), classifier="provisional", provisional_run=ask)
        self.assertTrue(result["provisional"])
        self.assertIn(trial.PROVISIONAL, result["text"])
        self.assertTrue(json.loads((self.data / trial.RESULT_FILE).read_text())["provisional"])
        self.assertTrue(json.loads(self.state.read_text())["classification"]["provisional"])

    def test_intercepted_false_oks_are_reported_apart_and_stay_in_the_reviewer_total(self):
        result = conduct(self.data, Fakes(intercept=2))
        self.assertIn("interceptados por las comprobaciones de Custodia (incluidos en los falsos OK): 2", result["text"])

    def test_the_cli_requires_run_and_only_with_local(self):
        out = io.StringIO()
        self.assertEqual(live_review.main(["--simulate", "--run"], out=out.write), 2)

    def test_the_cli_runs_the_trial_only_with_run_and_prints_its_text(self):
        import os
        calls = []

        def stub(env, conf, args, stdin=None, out=print):
            calls.append((args.classifier, args.budget_hours))
            return dict(text="Recomendación: conservar la vigente.", verdict="conservar la vigente", provisional=False)
        out = io.StringIO()
        with patch.object(live_review, "local_environment", return_value=dict(HOME=self.data, CUSTODIA_DATA=self.data,
                                                                               CUSTODIA_ROOT=self.data)), \
                patch.object(live_review, "local_checks", return_value="local"):
            (self.data / "motor.json").write_text("{}")
            self.assertEqual(live_review.main(["--local"], out=out.write, trial=stub), 1)
            self.assertEqual(calls, [])
            self.assertEqual(live_review.main(["--local", "--run", "--classifier", "provisional"], out=out.write,
                                              trial=stub), 0)
        self.assertEqual(calls, [("provisional", 72.0)])
        self.assertIn("Recomendación", out.getvalue())

    def test_reproduce_runs_in_bubblewrap_on_a_copy_of_the_blind_material(self):
        dest = self.data / "clasificacion"
        trial.prepare_classification(rejections(2), 5, dest)
        ok, tail = trial.reproduce(dest, 1, "PYTHONPATH=. python3 _referencia.py")
        self.assertIsInstance(ok, bool)
        self.assertFalse((dest / "entrega-1" / "_referencia.py").exists())
        with self.assertRaises(Interrupted):
            trial.reproduce(dest, 9, "true")
        self.assertTrue(trial.reproduce(dest, 1, "true")[0])
        self.assertFalse(trial.reproduce(dest, 1, "false")[0])

    def test_a_busy_engine_for_the_provisional_classifier_closes_with_a_message(self):
        def ask(runs, seed, **kw):
            raise Unavailable("ocupado")
        with self.assertRaises(Interrupted) as raised:
            conduct(self.data, Fakes(), classifier="provisional", provisional_run=ask)
        self.assertIn("sin veredicto", str(raised.exception))
        saved = json.loads(self.state.read_text())
        self.assertEqual(len(saved["runs"]) + len(saved["plans"]), 384)
        self.assertIsNone(saved["classification"])

    def test_the_reservation_is_sequential_never_nested_and_works_with_the_real_locks(self):
        depth, peak = [0], [0]

        @contextlib.contextmanager
        def guard():
            depth[0] += 1
            peak[0] = max(peak[0], depth[0])
            try:
                yield
            finally:
                depth[0] -= 1

        def ask(runs, seed, **kw):
            return ["reproducido"] * len([r for r in runs if r.verdict == "FAIL"])
        trial.conduct(dict(CONF), self.data, review=Fakes().review, plan=Fakes().plan, guard=guard,
                      check=lambda c: READY, classifier="provisional", provisional_run=ask, out=lambda t: None)
        self.assertEqual((peak[0], depth[0]), (1, 0))
        from live_engine import reservation

        from core import common
        (self.data / "r").mkdir()
        with patch.object(common, "DATA", self.data / "d"), patch.object(common, "ROOT", self.data / "r"):
            with reservation(previous=False):
                with self.assertRaises(Unavailable):
                    with reservation(previous=False):
                        pass
            with reservation(previous=False):
                pass

    def test_a_state_with_missing_keys_or_malformed_rows_is_refused_and_kept(self):
        good = {"config": trial.fixed_config(CONF, 3, 3, 7), "runs": [], "plans": [], "pilot": None, "classification": None}
        for bad in (dict(good, runs=[{"variant": "vigente"}]), dict(good, plans=[1]), dict(good, pilot={"x": 1}),
                    dict(good, classification={"answers": []}), dict(good, config=[]), [1], dict(good, runs="x")):
            with self.subTest(bad=str(bad)[:40]):
                self.state.write_text(json.dumps(bad))
                before = self.state.read_bytes()
                with self.assertRaises(Interrupted):
                    conduct(self.data, Fakes())
                self.assertEqual(self.state.read_bytes(), before)
        self.state.write_text(json.dumps({k: v for k, v in good.items() if k not in ("pilot", "classification")}))
        with self.assertRaises(Interrupted):
            conduct(self.data, Fakes(fail_at=2))  # sin pilot ni classification se completan y el ensayo avanza

    def test_state_and_result_files_are_private_to_the_owner(self):
        import stat
        conduct(self.data, Fakes())
        for name in (trial.STATE_FILE, trial.RESULT_FILE):
            self.assertEqual(stat.S_IMODE((self.data / name).stat().st_mode), 0o600)

    def test_reproduce_rejects_a_non_numeric_entry(self):
        for number in ("x", "1; ls", "-1", ""):
            with self.assertRaises(Interrupted):
                trial.reproduce(self.data, number, "true")

    def test_unpresentable_receipts_close_cleanly_without_a_verdict_and_keep_the_measurements(self):
        class Plain(Fakes):
            def review(self, *a, **k):
                result = super().review(*a, **k)
                if result.run.round and result.run.verdict == "FAIL":
                    from dataclasses import replace
                    run = replace(result.run, receipt="Se comporta mal en el límite.")
                    return trial.Result(run, result.intercepted, result.modified)
                return result

        with self.assertRaises(Interrupted) as raised:
            conduct(self.data, Plain())
        self.assertIn("menos de dos tercios", str(raised.exception))
        self.assertIn("sin veredicto", str(raised.exception))
        saved = json.loads(self.state.read_text())
        self.assertEqual(len(saved["runs"]), 360)
        self.assertIsNone(saved["classification"])
        self.assertFalse((self.data / trial.RESULT_FILE).exists())

    def test_sentences_and_level_separators_in_blind_receipts(self):
        base = "Criterio: límites. Pasos: usar 3.5."
        for sentence in ("¡Falla!", "¿Acepta enteros?", "Falla."):
            receipt = trial.canonical(f"{base} Observado: {sentence} solución: modificar el filtro.")
            self.assertEqual(receipt, f"{base} Observado: {sentence}")
            self.assertEqual(live_review.sanitize(receipt), receipt)
        for hint in ("QA_ALTO", "QA\talto", "qa_bajo", "QA＿ALTO"):
            self.assertEqual(live_review.sanitize(trial.canonical(f"{base} Observado: {hint}.")), base)
            for note in (f"Criterio: {hint}. Pasos: usar 3.", f"Criterio: límites. Pasos: {hint}."):
                with self.assertRaises(Interrupted):
                    live_review.sanitize(trial.canonical(note))

    def test_canonical_receipts_keep_only_the_first_sentence_of_each_labelled_field(self):
        note = ("Criterio: debe lanzar error. Solución: cambiar la línea. Pasos: llamar con 2 y 7.\nOtra frase suelta. "
                "Esperado: error. Observado: acepta. Comentario final sobre mi proceso.")
        self.assertEqual(trial.canonical(note), "Criterio: debe lanzar error. Pasos: llamar con 2 y 7. "
                                                "Esperado: error. Observado: acepta.")
        self.assertEqual(trial.canonical("sin etiquetas"), "")
        self.assertEqual(trial.canonical("Paso: uno. Pasos: dos."), "Pasos: uno.")

    def test_the_fingerprint_of_what_is_measured_invalidates_a_stale_state(self):
        with self.assertRaises(Interrupted):
            conduct(self.data, Fakes(fail_at=5))
        before = self.state.read_bytes()
        self.assertEqual(json.loads(before)["config"]["fingerprint"], trial.fingerprint())
        for name, value in (("NOTE", trial.NOTE + " Otra instrucción."), ("CANONICAL_VERSION", trial.CANONICAL_VERSION + 1)):
            with self.subTest(name=name), patch.object(trial, name, value):
                self.assertNotEqual(trial.fingerprint(), json.loads(before)["config"]["fingerprint"])
                with self.assertRaises(Interrupted) as raised:
                    conduct(self.data, Fakes())
                self.assertIn("configuración fija", str(raised.exception))
                self.assertEqual(self.state.read_bytes(), before)
        changed = dict(cases.INSTANCES)
        key = ("A", False)
        changed[key] = cases.Instance(*(cases.INSTANCES[key].__dict__[f] if f != "accept" else "otro criterio"
                                         for f in cases.Instance.__dataclass_fields__))
        with patch.object(cases, "INSTANCES", changed):
            self.assertNotEqual(trial.fingerprint(), json.loads(before)["config"]["fingerprint"])
