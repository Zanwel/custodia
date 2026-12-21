"""Ensayo real del razonamiento adaptativo (SPEC-018): variantes, escenarios, calendario y modo simulado."""

import io
import sys
import tempfile
import threading
import unittest
import unittest.mock
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import adaptive_trial as at  # noqa: E402
import review_cases as cases  # noqa: E402
from live_review import Interrupted  # noqa: E402

from core import sandbox  # noqa: E402


class Variants(unittest.TestCase):
    def test_variants_change_only_policy_and_effort(self):
        base = dict(at.SIMULATED, window=12345, output=678)
        found = {v: at.variant_conf(base, v) for v in at.VARIANTS}
        self.assertEqual((found["bajo"]["reasoning_policy"], found["bajo"]["reasoning_effort"]), ("configured", "low"))
        self.assertEqual((found["muy-alto"]["reasoning_policy"], found["muy-alto"]["reasoning_effort"]),
                         ("configured", "xhigh"))
        self.assertEqual((found["adaptativo"]["reasoning_policy"], found["adaptativo"]["reasoning_effort"]),
                         ("adaptive", "auto"))
        for conf in found.values():
            rest = {k: v for k, v in conf.items() if k not in ("reasoning_policy", "reasoning_effort")}
            self.assertEqual(rest, {k: v for k, v in found["bajo"].items()
                                    if k not in ("reasoning_policy", "reasoning_effort")})
            self.assertEqual((conf["internet"], conf["parallel"], conf["escalate"], conf["window"]),
                             (False, 1, "", 12345))

    def test_base_must_offer_the_three_levels_with_the_adaptive_policy(self):
        for change in (dict(reasoning_levels=["low", "high"]), dict(reasoning_policy="configured"),
                       dict(reasoning_levels=None)):
            with self.subTest(change=change), self.assertRaisesRegex(Interrupted, "Muy alto"):
                at.variant_conf(dict(at.SIMULATED, **change), "bajo")
        with self.assertRaises(ValueError):
            at.variant_conf(dict(at.SIMULATED), "predeterminado")


class Schedule(unittest.TestCase):
    def test_paired_trios_with_rotated_order(self):
        items = at.schedule()
        self.assertEqual(len(items), 27)
        self.assertEqual(len({at.key(i) for i in items}), 27)
        self.assertEqual(items, at.schedule())
        firsts = Counter()
        for scenario in at.SCENARIOS:
            for rep in range(at.REPS):
                trio = [i for i in items if i["scenario"] == scenario and i["rep"] == rep]
                self.assertEqual(sorted(i["variant"] for i in trio), sorted(at.VARIANTS))
                position = items.index(trio[0])
                self.assertEqual(items[position:position + 3], trio)  # el trío se ejecuta seguido
                firsts[trio[0]["variant"]] += 1
        self.assertEqual(set(firsts.values()), {3})  # cada variante abre un trío de cada escenario


class References(unittest.TestCase):
    def test_oracles_pass_with_the_references_and_exigente_rejects_the_naive_delivery(self):
        with tempfile.TemporaryDirectory() as name:
            base = Path(name)
            for scenario, (kind, case) in at.SCENARIOS.items():
                work = cases.solve(cases.plan_repo(base / scenario, kind, case=case), cases.REFERENCE[case.name])
                with self.subTest(scenario=scenario):
                    self.assertEqual(cases.plan_oracle(work, case=case), {s.id: True for s in case.steps})
            naive = cases.solve(cases.plan_repo(base / "ingenua", "manual", case=cases.EXIGENTE), cases.NAIVE)
            sandbox.check(naive, base / "salida.log", cases.PLAN_COMMAND, threading.Event())  # pasa las pruebas
            self.assertEqual(cases.plan_oracle(naive, case=cases.EXIGENTE), {s.id: False for s in cases.EXIGENTE.steps})

    def test_exigente_is_a_manual_plan_of_three_tasks_of_weight_two(self):
        self.assertEqual([s.weight for s in cases.EXIGENTE.steps], [2, 2, 2])
        self.assertEqual(at.SCENARIOS["exigente"][0], "manual")
        self.assertEqual([s.weight for s in at.SCENARIOS["sencillo"][1].steps], [3, 5, 2])
        self.assertEqual(at.SCENARIOS["auditoria"][0], "SDD")


class Simulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seen, cls.lines = [], []
        cls.runs = at.simulate(out=cls.lines.append, seen=cls.seen)

    def test_every_plan_runs_in_the_scheduled_order(self):
        self.assertEqual([(r.scenario, r.variant, r.rep) for r in self.runs],
                         [(i["scenario"], i["variant"], i["rep"]) for i in at.schedule()])
        self.assertEqual(len(self.lines), 27)
        self.assertTrue(all(r.closed == "terminó" for r in self.runs))
        weights = {s: sum(step.weight for step in case.steps) for s, (_, case) in at.SCENARIOS.items()}
        self.assertTrue(all(r.weight_correct == r.weight_approved == weights[r.scenario] for r in self.runs))

    def test_each_variant_uses_its_own_configuration(self):
        efforts = {variant: Counter() for variant in at.VARIANTS}
        executions = iter(self.seen)
        for run in self.runs:
            for _ in range(run.executions):
                efforts[run.variant][next(executions)["effort"]] += 1
        self.assertEqual(set(efforts["bajo"]), {"low"})
        self.assertEqual(set(efforts["muy-alto"]), {"xhigh"})
        self.assertLessEqual({"low", "high", "xhigh"}, set(efforts["adaptativo"]))

    def test_copies_are_independent_and_removed(self):
        """Cada plan empieza en un repositorio nuevo: ninguna ejecución ve trabajo de otro plan."""
        found = []

        def observe(office):
            found.append(Path(office.items[0]["path"]))

        clock = at.Clock()
        office = at.simulated_office(clock)
        for item in at.schedule()[:3]:
            run = at.execute(item, dict(at.SIMULATED), office_class=office, clock=clock, sleep=clock.sleep,
                             check=lambda conf: dict(ok=True, detail="ok"), timer=at.Timer, observe=observe)
            self.assertEqual(run.weight_correct, 10)
        self.assertEqual(len(set(found)), 3)
        self.assertFalse(any(path.exists() for path in found))

    def test_exigente_provokes_rejections_in_every_variant(self):
        rejected = Counter(row["project"] for row in self.seen if row["phase"] == "FIX")
        self.assertGreater(rejected[cases.EXIGENTE.name], 0)
        self.assertEqual(rejected[cases.PLANS[False].name], 0)

    def test_main(self):
        out = io.StringIO()
        self.assertEqual(at.main(["--simulate"], out=out.write), 0)
        self.assertIn("| exigente | adaptativo | 3 |", out.getvalue())
        for argv in ([], ["--desconocida"]):
            with self.subTest(argv=argv), unittest.mock.patch("sys.stderr"):
                self.assertEqual(at.main(argv, out=lambda *_: None), 2)


if __name__ == "__main__":
    unittest.main()
