"""Ensayo real del razonamiento adaptativo (SPEC-018): variantes, escenarios, calendario y modo simulado."""

import contextlib
import dataclasses
import io
import json
import os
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
from live_engine import Unavailable  # noqa: E402
from live_review import Interrupted  # noqa: E402

from core import reasoning, sandbox  # noqa: E402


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
        with tempfile.TemporaryDirectory() as data:
            cls.runs = at.simulate(data, out=cls.lines.append, seen=cls.seen)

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
        """R1-01 de T001: los rechazos se cuentan por variante, no por proyecto."""
        fixes = Counter()
        executions = iter(self.seen)
        for run in self.runs:
            for _ in range(run.executions):
                row = next(executions)
                fixes[(run.scenario, run.variant)] += row["phase"] == "FIX"
        for variant in at.VARIANTS:
            with self.subTest(variant=variant):
                self.assertGreater(fixes[("exigente", variant)], 0)
                self.assertEqual(fixes[("sencillo", variant)], 0)
        self.assertTrue(all(r.rejections == 3 for r in self.runs if r.scenario == "exigente"))

    def test_observer_counts_increases_only_in_adaptive(self):
        increases = {v: sum(r.increases for r in self.runs if r.variant == v) for v in at.VARIANTS}
        self.assertEqual((increases["bajo"], increases["muy-alto"]), (0, 0))
        self.assertEqual(sum(r.increases for r in self.runs if r.variant == "adaptativo" and r.scenario == "exigente"), 9)
        self.assertEqual(sum(r.increases for r in self.runs if r.variant == "adaptativo" and r.scenario != "exigente"), 0)
        self.assertTrue(all(r.degraded == 0 for r in self.runs))

    def test_cost_per_level(self):
        for run in self.runs:
            with self.subTest(run=at.key(at.to_row(run))):
                expected = {"bajo": {"low"}, "muy-alto": {"xhigh"}}.get(run.variant)
                if expected:
                    self.assertEqual(set(run.levels), expected)
                    self.assertEqual(run.levels[next(iter(expected))]["turns"], run.executions)
                else:
                    self.assertEqual(sum(row["turns"] for row in run.levels.values()), run.executions)

    def test_each_plan_has_a_two_hour_limit(self):
        clock = at.Clock()

        class Slow(at.simulated_office(clock)):
            def execute(self, snapshot):
                clock.now += 3000
                return super().execute(snapshot)

        run = at.execute(dict(scenario="sencillo", variant="muy-alto", rep=0), dict(at.SIMULATED), office_class=Slow,
                         clock=clock, sleep=clock.sleep, check=lambda conf: dict(ok=True, detail="ok"), timer=at.Timer)
        self.assertEqual(run.closed, "plazo")
        self.assertLessEqual(run.active, at.LIMIT + 3240)  # la ejecución en curso al vencer el plazo termina

    def test_main(self):
        out = io.StringIO()
        self.assertEqual(at.main(["--simulate"], out=out.write), 0)
        text = out.getvalue()
        self.assertIn("| exigente | adaptativo | 3 |", text)
        self.assertIn("Adaptativo frente a muy-alto: ventaja.", text)
        self.assertIn("Adaptativo frente a bajo: sin ventaja.", text)
        self.assertIn("Límite: en sencillo, el escenario no provocó subidas de nivel.", text)
        self.assertNotIn("Límite: en exigente", text)
        for argv in ([], ["--desconocida"], ["--run"], ["--simulate", "--run"], ["--simulate", "--local"],
                     ["--simulate", "--budget-hours", "0"]):
            with self.subTest(argv=argv), unittest.mock.patch("sys.stderr"):
                self.assertEqual(at.main(argv, out=lambda *_: None), 2)


# --- T002: regla, resumen, informe, estado y entrada local ------------------------------------------------------------

def made(scenario, variant, rep, time_unit, *, weight=None, failures=0, generated=None, degraded=0, increases=0):
    """Plan sintético con el tiempo por unidad indicado. weight=0 da un plan sin completar."""
    steps = at.SCENARIOS[scenario][1].steps
    approved = tuple(s.id for s in steps) if weight != 0 else ()
    correct = approved[:len(approved) - failures]
    total = sum(s.weight for s in steps if s.id in correct)
    active = float(time_unit * total) if total else float(time_unit)
    tokens = dict(generated=generated * total, requests=4, measured=4) if generated is not None and total else {}
    return at.PlanRun(scenario, variant, rep, "terminó" if weight != 0 else "plazo", approved, correct,
                      sum(s.weight for s in steps if s.id in approved), total, active, 6, degraded=degraded,
                      increases=increases, **tokens)


def matrix(times, extra=None, scenarios=None):
    """times[variant] = lista de tiempos por unidad, uno por repetición, iguales en todos los escenarios."""
    extra = extra or {}
    return [made(scenario, variant, rep, value, **extra.get((scenario, variant, rep), {}))
            for scenario in (scenarios or at.SCENARIOS) for variant, values in times.items()
            for rep, value in enumerate(values)]


BASE = dict(bajo=[100, 100, 100], **{"muy-alto": [100, 100, 100]})


class Rule(unittest.TestCase):
    """AC-002."""

    def result(self, runs, fixed="bajo"):
        return at.compare(runs, fixed)[:2]

    def test_consistent_advantage(self):
        self.assertEqual(self.result(matrix(dict(BASE, adaptativo=[80, 85, 70])))[0], "ventaja")

    def test_tie(self):
        self.assertEqual(self.result(matrix(dict(BASE, adaptativo=[100, 100, 100])))[0], "sin ventaja")

    def test_median_advantage_without_paired_majority(self):
        # Mediana de Adaptativo 45 frente a 50 (10 % menor), pero solo gana el primer trío.
        runs = matrix(dict(bajo=[50, 40, 55], adaptativo=[10, 45, 60], **{"muy-alto": [100] * 3}))
        detail = at.compare(runs, "bajo")[2]["sencillo"]
        self.assertEqual((detail["adaptive"], detail["fixed"]), (45, 50))
        self.assertEqual((detail["wins"], detail["losses"], detail["favorable"], detail["unfavorable"]),
                         (1, 2, False, False))
        self.assertEqual(self.result(runs)[0], "sin ventaja")

    def test_unfinished_trios_vote_by_the_plan_rule(self):
        extra = {(s, "bajo", r): dict(weight=0) for s in at.SCENARIOS for r in (0, 1)}
        runs = matrix(dict(BASE, adaptativo=[150, 150, 80]), extra)
        detail = at.compare(runs, "bajo")[2]["sencillo"]
        self.assertEqual((detail["wins"], detail["losses"]), (3, 0))  # gana los dos tríos en que Bajo no completó
        both = {(s, v, 0): dict(weight=0) for s in at.SCENARIOS for v in ("bajo", "adaptativo")}
        detail = at.compare(matrix(dict(BASE, adaptativo=[80, 80, 80]), both), "bajo")[2]["sencillo"]
        self.assertEqual((detail["wins"], detail["neutral"]), (2, 1))
        self.assertEqual(at.vote(made("sencillo", "adaptativo", 0, 1, weight=0), made("sencillo", "bajo", 0, 1)), -1)

    def test_lower_time_with_more_tokens_is_still_an_advantage(self):
        extra = {(s, v, r): dict(generated=50 if v == "adaptativo" else 10)
                 for s in at.SCENARIOS for v in at.VARIANTS for r in range(3)}
        runs = matrix(dict(BASE, adaptativo=[80, 80, 80]), extra)
        self.assertEqual(self.result(runs)[0], "ventaja")
        summary = at.summarize(runs)
        self.assertGreater(summary[("sencillo", "adaptativo")]["tokens_median"],
                           summary[("sencillo", "bajo")]["tokens_median"])

    def test_oracle_regression_is_a_veto(self):
        runs = matrix(dict(BASE, adaptativo=[50, 50, 50]), {("exigente", "adaptativo", 1): dict(failures=1)})
        verdict, cause = self.result(runs)
        self.assertEqual(verdict, "veto")
        self.assertIn("oráculo", cause)

    def test_adaptive_without_correct_weight_in_two_of_three_is_a_veto(self):
        extra = {("auditoria", "adaptativo", r): dict(weight=0) for r in (0, 2)}
        verdict, cause = self.result(matrix(dict(BASE, adaptativo=[50, 50, 50]), extra))
        self.assertEqual(verdict, "veto")
        self.assertIn("peso correcto", cause)

    def test_insufficient_or_degraded_measurements_give_no_verdict(self):
        runs = [r for r in matrix(dict(BASE, adaptativo=[50, 50, 50]))
                if not (r.scenario == "exigente" and r.variant == "adaptativo" and r.rep > 0)]
        verdict, cause = self.result(runs)
        self.assertEqual(verdict, "sin veredicto")
        self.assertIn("exigente", cause)
        runs = matrix(dict(BASE, adaptativo=[50, 50, 50]), {("sencillo", "adaptativo", 0): dict(degraded=1)})
        self.assertEqual(self.result(runs), ("sin veredicto", "1 decisiones con nivel degradado"))
        self.assertEqual(self.result(runs, "muy-alto")[0], "sin veredicto")


class Observer(unittest.TestCase):
    CONF = dict(at.SIMULATED)

    def decide(self, task, conf=None):
        with at.observed() as counts:
            reasoning.decide(conf or self.CONF, task)
        return counts

    def test_first_increase_after_a_rejection(self):
        task = dict(id="T001", phase="FIX", weight=2, adaptive=dict(rejections=1))
        self.assertEqual(self.decide(task), dict(degraded=0, increases=1))
        self.assertEqual(self.decide(dict(task, weight=3))["increases"], 0)  # el peso ya pedía Alto
        self.assertEqual(self.decide(dict(task, phase="QA"))["increases"], 0)
        self.assertEqual(self.decide(dict(task, adaptive={}))["increases"], 0)
        self.assertEqual(self.decide(task, dict(self.CONF, reasoning_policy="configured", reasoning_effort="low")),
                         dict(degraded=0, increases=0))

    def test_degraded_decisions(self):
        limited = dict(self.CONF, reasoning_levels=["low", "high"])
        self.assertEqual(self.decide(dict(id="T001", phase="DEV", weight=5), limited)["degraded"], 1)
        self.assertEqual(self.decide(dict(id="T001", phase="DEV", weight=5))["degraded"], 0)

    def test_the_decision_is_not_altered_and_is_restored(self):
        original = reasoning.decide
        task = dict(id="T001", phase="FIX", weight=2, adaptive=dict(rejections=1))
        expected = reasoning.decide(self.CONF, task)
        with at.observed():
            self.assertEqual(reasoning.decide(self.CONF, task), expected)
        self.assertIs(reasoning.decide, original)


class Report(unittest.TestCase):
    def test_report_has_no_paths_sessions_receipts_or_code(self):
        """AC-005."""
        rows = [at.to_row(r) for r in matrix(dict(BASE, adaptativo=[80, 80, 80]))]
        for row in rows:
            row.update(path="/home/persona/proyecto", session="ses_0123456789abcdef", note="Criterio: falta X. Pasos: y",
                       code="def dias_entre(a, b):\n    return 0\n", log="/tmp/custodia-plan-x/salida.log")
        text = at.report(rows, simulated=True)
        for private in ("/home", "/tmp", "ses_", "Criterio:", "def ", "return", "persona", "salida.log"):
            self.assertNotIn(private, text)
        self.assertIn("Adaptativo frente a bajo: ventaja.", text)

    def test_report_publishes_every_measure_of_the_plan(self):
        """R1-01 de T002: peso aprobado, cierres, relevos, consumo sin completar y cobertura de tokens."""
        extra = {("auditoria", "bajo", 1): dict(weight=0), ("sencillo", "adaptativo", 0): dict(generated=20)}
        runs = matrix(dict(BASE, adaptativo=[80, 80, 80]), extra)
        runs = [dataclasses.replace(r, refocus=2, closed="bloqueo") if (r.scenario, r.variant, r.rep) ==
                ("exigente", "muy-alto", 2) else r for r in runs]
        text = at.report([at.to_row(r) for r in runs])
        row = next(line for line in text.splitlines() if line.startswith("| auditoria | bajo | 10.0 | 2 | 1 |"))
        self.assertIn("| 100 |", row)  # tiempo activo del plan sin completar
        row = next(line for line in text.splitlines() if line.startswith("| exigente | muy-alto | 6.0 | 2 | 0 | 1 | 0 | 2 |"))
        self.assertTrue(row.endswith("| 0 | 0/3, 0/0 |"))
        row = next(line for line in text.splitlines() if line.startswith("| sencillo | adaptativo | 10.0 | 3 |"))
        self.assertTrue(row.endswith("| 200 | 1/3, 4/4 |"))

    def test_unknown_names_are_rejected(self):
        row = at.to_row(made("sencillo", "bajo", 0, 10))
        for change in (dict(scenario="/home/persona"), dict(variant="ses_1"), dict(closed="x"), dict(rep=-1),
                       dict(correct=["T009"]), dict(weight_correct=99), dict(levels={"low": dict(turns="a")}),
                       dict(measured=99)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                at.from_row(dict(row, **change))

    def test_limit_when_a_scenario_has_no_increases(self):
        runs = matrix(dict(BASE, adaptativo=[80, 80, 80]), {("exigente", "adaptativo", 0): dict(increases=1)})
        text = at.report([at.to_row(r) for r in runs])
        self.assertIn("Límite: en sencillo, el escenario no provocó subidas de nivel.", text)
        self.assertNotIn("Límite: en exigente", text)


class State(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.data = Path(self.temp.name)
        self.calls = []

    def run_item(self, item, base, fail_at=None):
        self.calls.append(at.key(item))
        if fail_at is not None and len(self.calls) == fail_at:
            raise Interrupted("interrupción simulada")
        return made(item["scenario"], item["variant"], item["rep"], 10)

    def test_resume_does_not_repeat_finished_plans(self):
        with self.assertRaises(Interrupted):
            at.conduct(dict(at.SIMULATED), lambda i, b: self.run_item(i, b, fail_at=5), self.data, out=lambda *_: None)
        saved = json.loads((self.data / at.STATE_FILE).read_text())
        self.assertEqual(len(saved["runs"]), 4)  # el plan interrumpido no se guarda
        self.calls.clear()
        runs = at.conduct(dict(at.SIMULATED), self.run_item, self.data, out=lambda *_: None)
        self.assertEqual(len(self.calls), 23)
        self.assertEqual([at.key(at.to_row(r)) for r in runs], [at.key(i) for i in at.schedule()])

    def test_foreign_or_damaged_state_is_kept_and_refused(self):
        path = self.data / at.STATE_FILE
        for text in ("{", json.dumps(dict(fingerprint="otra", runs=[])),
                     json.dumps(dict(fingerprint=at.fingerprint(dict(at.SIMULATED), at.schedule()), runs=[{}])),
                     json.dumps(dict(fingerprint=at.fingerprint(dict(at.SIMULATED), at.schedule()), runs="x"))):
            path.write_text(text)
            with self.subTest(text=text[:30]), self.assertRaises(Interrupted):
                at.conduct(dict(at.SIMULATED), self.run_item, self.data, out=lambda *_: None)
            self.assertEqual(path.read_text(), text)
        self.assertEqual(self.calls, [])

    def test_budget(self):
        def slow(item, base):
            return dataclasses.replace(self.run_item(item, base), wall=3600.0)

        with self.assertRaisesRegex(Interrupted, "presupuesto de 2 horas"):
            at.conduct(dict(at.SIMULATED), slow, self.data, out=lambda *_: None, budget_hours=2)
        self.assertEqual(len(self.calls), 2)


class LocalEntry(unittest.TestCase):
    """AC-003: la entrada se rechaza antes de reservar el motor."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.home, self.data = base / "home", base / "datos"
        self.data.mkdir()
        (base / "raiz").mkdir()
        patcher = unittest.mock.patch.dict(os.environ, CUSTODIA_DATA=str(self.data), CUSTODIA_ROOT=str(base / "raiz"),
                                           HOME=str(self.home))
        patcher.start()
        self.addCleanup(patcher.stop)
        conf = dict(auto=False, reasoning_policy="adaptive", model="local/modelo", endpoint="http://127.0.0.1:18080/v1",
                    window=65536)
        (self.data / "motor.json").write_text(json.dumps(conf))
        provider = dict(options=dict(baseURL="http://127.0.0.1:18080/v1"),
                        models={"modelo": dict(variants={"low": {}, "high": {}, "xhigh": {}})})
        self.profile = self.home / ".config/opencode/opencode.json"
        self.profile.parent.mkdir(parents=True)
        self.profile.write_text(json.dumps(dict(provider={"local": provider})))
        self.reserved = []

    def probe(self, **changes):
        state = dict(opencode=self.profile, ok=True, free=True, levels=["low", "high", "xhigh"], invalid="")
        return lambda conf: dict(state, **changes)

    def reserve(self):
        @contextlib.contextmanager
        def held():
            self.reserved.append(True)
            yield

        return held()

    def main(self, argv, probe, references=lambda: None):
        out = io.StringIO()
        code = at.main(argv, out=out.write, probe=probe, references=references, reserve=self.reserve,
                       run=lambda item, base: self.fail("no debe ejecutar"))
        return code, out.getvalue()

    def test_refused_before_reserving(self):
        def broken():
            raise Interrupted("El oráculo de exigente falla con la solución de referencia: T001.")

        cases_ = ((self.probe(free=False), None, "ocupados"), (self.probe(ok=False), None, "no está disponible"),
                  (self.probe(levels=["low", "high"]), None, "Muy alto"), (self.probe(), broken, "referencia"))
        for probe, references, text in cases_:
            with self.subTest(text=text):
                code, out = self.main(["--local", "--run"], probe, references or (lambda: None))
                self.assertEqual(code, 1)
                self.assertIn(text, out)
        with unittest.mock.patch.dict(os.environ, HOME="/home/persona"):
            code, out = self.main(["--local", "--run"], self.probe())
        self.assertEqual(code, 1)
        self.assertIn("temporales", out)
        self.assertEqual(self.reserved, [])

    def test_without_run_nothing_is_executed(self):
        code, out = self.main(["--local"], self.probe())
        self.assertEqual(code, 1)
        self.assertIn("No se ejecutó nada", out)
        self.assertEqual(self.reserved, [])

    def test_engine_lost_during_the_trial_keeps_the_measurements(self):
        calls = []

        def stops(item, base):
            calls.append(item)
            if len(calls) == 3:
                raise Unavailable("lo tomó otra sesión.")
            return made(item["scenario"], item["variant"], item["rep"], 10)

        full = dict(at.SIMULATED)
        with unittest.mock.patch("core.common.settings", return_value=full):
            with self.assertRaisesRegex(Interrupted, "Se conserva lo medido"):
                at.run_local(dict(CUSTODIA_DATA=self.data), 72, out=lambda *_: None, run=stops, reserve=self.reserve)
        self.assertEqual(len(json.loads((self.data / at.STATE_FILE).read_text())["runs"]), 2)

    def test_reference_check_passes_with_the_real_oracles(self):
        at.reference_check()


if __name__ == "__main__":
    unittest.main()
