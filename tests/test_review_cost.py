"""Banco de comparación de esfuerzos de QA (SPEC-008, T004). Solo simulación: sin motor, red ni inferencia real."""

import contextlib
import functools
import io
import json
import operator
import os
import pwd
import random
import socket
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import live_review as bench
from test_core import Base

from core import common, reasoning
from core.common import DEFAULT

ADAPTIVE = dict(DEFAULT, reasoning_policy="adaptive", reasoning_levels=["off", "low", "high", "xhigh"])
SEED = 7


def qa(**extra):
    return dict(dict(phase="QA", weight=1, visual=False, qa=0), **extra)


def answers_for(matrix, seed=SEED, wrong=lambda run: False):
    fails, _ = bench.blind_cases(matrix.runs, seed)
    return ["sin fundamento" if wrong(r) else "reproducido" for r in fails]


def evaluate(matrix, seed=SEED, wrong=lambda run: False):
    return bench.run(matrix, answers_for(matrix, seed, wrong), seed)


def edit(matrix, where, **changes):
    runs = [replace(r, **changes) if where(r) else r for r in matrix.runs]
    return bench.Matrix(runs, matrix.plans, matrix.profile)


class Selection(unittest.TestCase):
    """AC-006."""

    def decide(self, name, task, levels=("low", "high"), rejected=False, **conf):
        return bench.policy(name)(dict(ADAPTIVE, reasoning_levels=list(levels), **conf), task, rejected)

    def test_candidate_asks_low_high_high_high(self):
        cases = [(qa(), "low"), (qa(weight=5), "high"), (qa(visual=True), "high"), (qa(qa=2), "high"),
                 (qa(weight=4), "low"), (qa(weight=4, qa=1), "low")]
        for task, effort in cases:
            with self.subTest(task=task):
                self.assertEqual(self.decide("candidata", task)["effort"], effort)

    def test_degradation_without_high_without_low_and_after_rejection(self):
        hard = qa(weight=9, visual=True, qa=3)
        self.assertEqual(self.decide("candidata", hard, levels=("low",))["effort"], "low")
        self.assertEqual(self.decide("candidata", hard, levels=("high",))["effort"], "auto")
        self.assertEqual(self.decide("candidata", hard, levels=())["effort"], "auto")
        self.assertEqual(self.decide("candidata", hard, rejected=True)["effort"], "auto")

    def test_everything_else_delegates_to_the_historical_decision(self):
        original = bench.baseline
        other = [dict(phase="DEV", adaptive=dict(rejections=2)), dict(phase="FIX"), dict(phase="QA", audit=True), None]
        for name in ("candidata", "uniforme"):
            for task in other:
                for levels in (("low", "high", "xhigh"), ("low",), ()):
                    with self.subTest(name=name, task=task, levels=levels):
                        conf = dict(ADAPTIVE, reasoning_levels=list(levels))
                        self.assertEqual(bench.policy(name)(conf, task), original(conf, task))
        manual = dict(DEFAULT, reasoning_effort="low")
        self.assertEqual(bench.policy("candidata")(manual, qa(weight=9)), original(manual, qa(weight=9)))

    def test_never_sends_xhigh_automatically(self):
        for name in ("candidata", "uniforme"):
            for task in (qa(), qa(weight=9), qa(visual=True), qa(qa=3), dict(phase="QA", audit=True)):
                self.assertNotEqual(self.decide(name, task, levels=("low", "high", "xhigh"))["effort"], "xhigh")

    def test_uniform_asks_high_for_every_compatible_ordinary_review(self):
        for task in (qa(), qa(weight=9)):
            self.assertEqual(self.decide("uniforme", task)["effort"], "high")
        self.assertEqual(self.decide("uniforme", qa(), levels=("low",))["effort"], "low")
        self.assertEqual(self.decide("uniforme", qa(), levels=("high",))["effort"], "auto")
        self.assertEqual(self.decide("vigente", qa(weight=9))["effort"], "low")

    def test_production_and_historical_qa_are_independent(self):
        conf = dict(ADAPTIVE, reasoning_levels=["low", "high", "xhigh"])
        self.assertEqual(reasoning.decide(conf, qa(weight=5))["effort"], "xhigh")
        for name, ordinary, complex_qa in (("vigente", "low", "low"), ("uniforme", "high", "high"),
                                           ("candidata", "low", "high")):
            decide = bench.policy(name)
            self.assertEqual(decide(conf, qa())["effort"], ordinary)
            self.assertEqual(decide(conf, qa(weight=5))["effort"], complex_qa)
            self.assertEqual(decide(conf, dict(phase="QA", audit=True))["effort"], "high")
            self.assertEqual(decide(conf, dict(phase="DEV", weight=8))["effort"], "low")


class Reservation(Base):
    def reserve(self, name, weight=1, qa_turns=0, visual=False):
        self.o.conf = dict(ADAPTIVE, reasoning_levels=["low", "high"])
        pid = self.create()
        with patch("core.office.reasoning.decide", side_effect=bench.policy(name)):
            self.done(self.claim(), "OK")
            task = self.item(pid)["tasks"][0]
            task.update(weight=weight, qa=qa_turns, visual=visual)
            self.assertEqual(task["phase"], "QA")
            snapshot = self.claim()
        current = self.o.busy[pid]
        self.assertEqual(current["conf"]["reasoning_effort"], snapshot["reasoning"]["effort"])
        return snapshot["reasoning"]

    def test_the_reserved_review_carries_the_candidate_decision(self):
        for kwargs, effort in (({}, "low"), (dict(weight=5), "high"), (dict(visual=True), "high"),
                               (dict(qa_turns=2), "high"), (dict(weight=4), "low")):
            with self.subTest(kwargs=kwargs):
                self.setUp()
                self.assertEqual(self.reserve("candidata", **kwargs)["effort"], effort)

    def test_the_current_policy_keeps_requesting_low(self):
        self.assertEqual(self.reserve("vigente", weight=9, visual=True)["effort"], "low")


class Scoring(unittest.TestCase):
    """AC-007."""

    def setUp(self):
        self.matrix = bench.simulated_matrix()

    def test_a_false_ok_rejects_a_faster_candidate_and_publishes_each_dimension(self):
        edited = edit(self.matrix, lambda r: (r.variant, r.round, r.case, r.delivery, r.rep) ==
                      ("candidata", 2, "C", "defectuosa", 0), verdict="OK", receipt="")
        text, verdict = evaluate(edited)
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("candidata: ronda 2: empeora false_ok", text)
        self.assertIn("Recomendación: conservar la vigente", text)
        for column in ("Detecciones", "Falsos OK", "Mediana (rango) s", "Cobertura de tokens", "s por peso", "Tokens por peso"):
            self.assertIn(column, text)
        row = next(line for line in text.splitlines() if line.startswith("| candidata | 2 "))
        self.assertIn("| 1 |", row)
        self.assertIn("104.0", row)
        self.assertEqual(evaluate(self.matrix)[1], "adoptar candidata")

    def test_two_fails_on_the_same_defect_count_only_the_reproduced_one(self):
        def wrong(run):
            return (run.variant, run.case, run.round, run.rep) == ("candidata", "B", 1, 0)

        matrix = self.matrix
        classes = bench.classify(matrix.runs, answers_for(matrix, wrong=wrong), SEED)
        mine = bench.metrics([r for r in matrix.runs if r.variant == "candidata" and r.round == 1], classes)
        base = bench.metrics([r for r in matrix.runs if r.variant == "vigente" and r.round == 1], classes)
        self.assertEqual((base["detections"], mine["detections"]), (18, 17))
        self.assertEqual((mine["unfounded"], base["unfounded"]), (1, 0))
        self.assertEqual((mine["cases"]["B"], base["cases"]["B"]), (2, 3))
        text, verdict = evaluate(matrix, wrong=wrong)
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("empeora unfounded", text)
        self.assertIn("detecciones del caso B", text)

    def test_an_unfounded_rejection_of_a_correct_control_is_an_error(self):
        edited = edit(self.matrix, lambda r: (r.variant, r.round, r.case, r.delivery, r.rep) ==
                      ("candidata", 1, "A", "correcta", 0), verdict="FAIL", receipt="Criterio: límites. Pasos: x. Esperado: a. Observado: b.")
        with self.assertRaisesRegex(bench.Interrupted, "control correcto"):
            evaluate(edited)
        answers = answers_for(edited)
        fails, _ = bench.blind_cases(edited.runs, SEED)
        index = next(i for i, r in enumerate(fails) if r.delivery == "correcta")
        answers[index] = "sin fundamento"
        classes = bench.classify(edited.runs, answers, SEED)
        candidate = bench.metrics([r for r in edited.runs if r.variant == "candidata" and r.round == 1], classes)
        self.assertEqual(candidate["unjustified"], 1)
        self.assertEqual(bench.run(edited, answers, SEED)[1], "conservar la vigente")

    def test_missing_extra_invalid_and_invalidating_classifications_stop_without_recommendation(self):
        answers = answers_for(self.matrix)
        for bad, text in ((answers[:-1], "Falta"), (answers + ["reproducido"], "más respuestas"),
                          (["quizá"] + answers[1:], "no válida"), (["invalidar"] + answers[1:], "invalidó"),
                          ([], "Falta")):
            with self.subTest(text=text), self.assertRaisesRegex(bench.Interrupted, text):
                bench.run(self.matrix, bad, SEED)

    def test_blind_mapping_does_not_depend_on_the_order_or_the_permutation(self):
        wrong = lambda r: (r.variant, r.case, r.round, r.rep) == ("candidata", "B", 1, 0)  # noqa: E731
        reference = None
        for seed in range(1, 6):
            shuffled = list(self.matrix.runs)
            random.Random(seed).shuffle(shuffled)
            matrix = bench.Matrix(shuffled, self.matrix.plans, self.matrix.profile)
            classes = bench.classify(matrix.runs, answers_for(matrix, seed, wrong), seed)
            reference = reference or classes
            self.assertEqual(classes, reference)
            self.assertEqual(evaluate(matrix, seed, wrong)[1], "conservar la vigente")
        orders = {tuple(r.key for r in bench.blind_cases(self.matrix.runs, s)[0]) for s in range(1, 6)}
        self.assertGreater(len(orders), 1)

    def test_what_the_reviewer_sees_hides_variant_and_control_characters(self):
        fails, shown = bench.blind_cases(self.matrix.runs, SEED)
        self.assertEqual(len(shown), len(fails))
        for text in shown:
            self.assertNotRegex(text, r"vigente|uniforme|candidata|defectuosa|correcta|ronda")
        dirty = edit(self.matrix, lambda r: r.variant == "vigente" and r.round == 1 and r.case == "A" and r.delivery == "defectuosa" and r.rep == 0,
                     receipt="Criterio: límites. Pasos:\x1b[31m rojo\x00 Esperado: a. Observado: b.")
        shown = bench.blind_cases(dirty.runs, SEED)[1]
        self.assertTrue(all("\x1b" not in s and "\x00" not in s for s in shown))
        for leak in ("Con el nivel alto fallé.", "variante candidata", "reasoning_effort low"):
            hinted = edit(self.matrix, lambda r: r.delivery == "defectuosa" and r.case == "A", receipt=leak)
            with self.subTest(leak=leak), self.assertRaisesRegex(bench.Interrupted, "ocultar la variante"):
                bench.blind_cases(hinted.runs, SEED)

    def test_profile_absent_incompatible_or_mixed_stops_without_recommendation(self):
        answers = answers_for(self.matrix)
        profiles = [dict(self.matrix.profile, present=False), dict(self.matrix.profile, levels=["low"]),
                    dict(self.matrix.profile, levels=["high"]), dict(self.matrix.profile, rejected=True),
                    dict(self.matrix.profile, model="otro"), {}]
        for profile in profiles:
            with self.subTest(profile=profile), self.assertRaises(bench.Interrupted):
                bench.run(bench.Matrix(self.matrix.runs, self.matrix.plans, profile), answers, SEED)
        mixed = edit(self.matrix, lambda r: r.variant == "candidata" and r.round == 1, profile=("otro", "http://127.0.0.1:2/v1"))
        with self.assertRaisesRegex(bench.Interrupted, "mismo modelo"):
            evaluate(mixed)

    def test_unequal_schedules_are_not_compared(self):
        missing = bench.Matrix(self.matrix.runs[:-1], self.matrix.plans, self.matrix.profile)
        with self.assertRaisesRegex(bench.Interrupted, "mismas revisiones"):
            evaluate(missing)
        plans = [p for p in self.matrix.plans if not (p.variant == "candidata" and p.kind == "SDD")]
        with self.assertRaisesRegex(bench.Interrupted, "mismos planes"):
            evaluate(bench.Matrix(self.matrix.runs, plans, self.matrix.profile))

    def test_partial_token_coverage_and_zero_correct_weight_are_published_as_undefined(self):
        runs = [replace(r, tokens=None) if r.variant == "candidata" and r.rep == 0 else r for r in self.matrix.runs]
        plans = [replace(p, tokens=None) if p.variant == "candidata" and p.round == 1 else p for p in self.matrix.plans]
        text, verdict = evaluate(bench.Matrix(runs, plans, self.matrix.profile))
        row = next(line for line in text.splitlines() if line.startswith("| candidata | 1 "))
        self.assertIn("67%", row)
        self.assertTrue(row.rstrip(" |").endswith("indefinido"))
        self.assertEqual(verdict, "adoptar candidata")
        weightless = [replace(p, weight=0) for p in self.matrix.plans]
        text, verdict = evaluate(bench.Matrix(self.matrix.runs, weightless, self.matrix.profile))
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("indefinido", text)
        row = next(line for line in text.splitlines() if line.startswith("| vigente | 1 "))
        self.assertEqual(row.count("indefinido"), 2)

    def test_a_lost_correct_weight_discards_the_variant_and_inconclusive_runs_count(self):
        plans = [replace(p, weight=4) if p.variant == "candidata" and p.round == 3 else p for p in self.matrix.plans]
        text, verdict = evaluate(bench.Matrix(self.matrix.runs, plans, self.matrix.profile))
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("empeora peso correcto", text)
        stalled = edit(self.matrix, lambda r: r.variant == "candidata" and r.round == 1 and r.case == "E" and r.rep == 0,
                       verdict=None)
        text, verdict = evaluate(stalled)
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("empeora inconclusive", text)
        self.assertIn("/36", text)

    def test_advantage_needs_two_of_three_rounds_and_new_cases(self):
        plans = [replace(p, seconds=p.seconds * 3) if p.variant == "candidata" and p.round in (1, 2) else p for p in self.matrix.plans]
        self.assertEqual(evaluate(bench.Matrix(self.matrix.runs, plans, self.matrix.profile))[1], "conservar la vigente")
        plans = [replace(p, seconds=p.seconds * 3) if p.variant == "candidata" and p.round == 1 else p for p in self.matrix.plans]
        self.assertEqual(evaluate(bench.Matrix(self.matrix.runs, plans, self.matrix.profile))[1], "adoptar candidata")
        plans = [replace(p, seconds=p.seconds * 3) if p.variant == "candidata" and p.new else p for p in self.matrix.plans]
        text, verdict = evaluate(bench.Matrix(self.matrix.runs, plans, self.matrix.profile))
        self.assertEqual((verdict, "sin confirmación" in text), ("conservar la vigente", True))
        old = bench.Matrix([replace(r, new=False) for r in self.matrix.runs if r.round < 4],
                           [p for p in self.matrix.plans if p.round < 4], self.matrix.profile)
        text, verdict = evaluate(old)
        self.assertEqual(verdict, "conservar la vigente")

    def test_a_quality_advantage_over_the_current_policy_is_recommended(self):
        weaker = edit(self.matrix, lambda r: r.variant == "vigente" and r.delivery == "defectuosa" and r.case == "A"
                      and r.rep == 0, verdict="OK", receipt="")
        text, verdict = evaluate(weaker)
        self.assertEqual(verdict, "adoptar candidata")
        self.assertIn("uniforme: sin regresiones y con ventaja repetida y confirmada", text)


class Completeness(unittest.TestCase):
    """Cobertura y reglas de decisión completas (R1-01, R1-02, R1-06)."""

    def setUp(self):
        self.matrix = bench.simulated_matrix()

    def run_matrix(self, runs=None, plans=None):
        runs = self.matrix.runs if runs is None else runs
        plans = self.matrix.plans if plans is None else plans
        matrix = bench.Matrix(runs, plans, self.matrix.profile)
        return bench.run(matrix, answers_for(matrix), SEED)

    def test_an_incomplete_matrix_never_recommends(self):
        runs, plans = self.matrix.runs, self.matrix.plans
        cases = {
            "una sola ronda regular y la nueva": ([r for r in runs if r.round in (1, 4)], [p for p in plans if p.round in (1, 4)]),
            "dos rondas regulares": ([r for r in runs if r.round in (1, 2, 4)], [p for p in plans if p.round in (1, 2, 4)]),
            "solo la ronda nueva": ([r for r in runs if r.round == 4], [p for p in plans if p.round == 4]),
            "sin entregas correctas": ([r for r in runs if r.delivery == "defectuosa"], plans),
            "solo el caso A": ([r for r in runs if r.case == "A"], plans),
            "sin el caso F": ([r for r in runs if r.case != "F"], plans),
            "una sola repetición": ([r for r in runs if r.rep == 0], plans),
            "sin plan SDD": (runs, [p for p in plans if p.kind != "SDD"]),
            "sin ejecuciones": ([], plans),
        }
        for name, (some, some_plans) in cases.items():
            with self.subTest(name=name), self.assertRaises(bench.Interrupted):
                self.run_matrix(some, some_plans)

    def test_new_cases_may_have_a_single_repetition_but_must_be_complete(self):
        self.assertEqual(self.run_matrix()[1], "adoptar candidata")
        partial = [r for r in self.matrix.runs if not (r.round == 4 and r.case == "F")]
        with self.assertRaisesRegex(bench.Interrupted, "ronda 4"):
            self.run_matrix(partial)
        mixed = [replace(r, new=True) if r.round == 2 and r.rep == 0 else r for r in self.matrix.runs]
        with self.assertRaisesRegex(bench.Interrupted, "mezcla"):
            self.run_matrix(mixed)

    def test_quality_needs_every_measure_with_room_to_improve(self):
        # La vigente tiene rechazos sin fundamento y ningún falso OK. Reproducir más defectos es calidad aunque la
        # variante sea lenta, pero entre las variantes que pasan se elige la de menor coste por peso correcto.
        matrix = self.matrix
        slow = [replace(p, seconds=p.seconds * 5) if p.variant == "candidata" else p for p in matrix.plans]

        def wrong(run):
            return run.variant == "vigente" and run.case == "B" and run.delivery == "defectuosa" and run.rep == 0

        slower = bench.Matrix(matrix.runs, slow, matrix.profile)
        answers = answers_for(slower, wrong=wrong)
        text, verdict = bench.run(slower, answers, SEED)
        self.assertNotEqual(verdict, "adoptar candidata")
        classes = bench.classify(slower.runs, answers, SEED)
        base = bench.metrics([r for r in slower.runs if r.variant == "vigente" and r.round == 1], classes)
        mine = bench.metrics([r for r in slower.runs if r.variant == "uniforme" and r.round == 1], classes)
        self.assertEqual((base["defective"], base["detections"], base["false_ok"]), (18, 17, 0))
        self.assertEqual(bench.advantage(mine, base), "calidad")
        self.assertEqual(bench.advantage(dict(mine, detections=17), base), "")
        self.assertEqual(bench.advantage(dict(mine, false_ok=0, detections=17, seconds_per_weight=1.0), dict(
            base, seconds_per_weight=9.0)), "tiempo")
        flawed = dict(base, false_ok=2)
        self.assertEqual(bench.advantage(dict(mine, detections=19, false_ok=2), flawed), "")
        self.assertEqual(bench.advantage(dict(mine, detections=19, false_ok=1), flawed), "calidad")

    def test_non_finite_or_negative_measures_and_repeated_plans_are_rejected(self):
        run, plan = self.matrix.runs[0], self.matrix.plans[0]
        for change in (dict(tokens=-1), dict(seconds=float("nan")), dict(seconds=float("inf"))):
            with self.subTest(change=change), self.assertRaises(bench.Interrupted):
                replace(run, **change)
        for change in (dict(seconds=float("nan")), dict(seconds=float("inf"))):
            with self.subTest(change=change), self.assertRaises(bench.Interrupted):
                replace(plan, **change)
        repeated = self.matrix.plans + list(self.matrix.plans)
        with self.assertRaisesRegex(bench.Interrupted, "repetidos"):
            self.run_matrix(plans=repeated)

    def test_unknown_verdicts_variants_and_deliveries_are_rejected_when_the_run_is_built(self):
        base = self.matrix.runs[0]
        for change in (dict(verdict="ok"), dict(verdict="PASS"), dict(variant="otra"), dict(delivery="mixta"),
                       dict(case="Z"), dict(seconds=-1.0)):
            with self.subTest(change=change), self.assertRaises(bench.Interrupted):
                replace(base, **change)

    def test_the_report_has_rows_per_variant_phase_and_case_and_the_total_spend(self):
        weightless = [replace(p, weight=0) for p in self.matrix.plans]
        text, verdict = bench.run(bench.Matrix(self.matrix.runs, weightless, self.matrix.profile),
                                  answers_for(self.matrix), SEED)
        self.assertEqual(verdict, "conservar la vigente")
        for case, phase in bench.CASES.items():
            self.assertIn(f"| candidata | {phase} | {case} | 10/10 |", text)
        row = next(line for line in text.splitlines() if line.startswith("| candidata | 1 "))
        self.assertIn("| 1040.0 | 10000 |", row)
        self.assertEqual(row.count("indefinido"), 2)

    def test_invalid_plans_and_mixed_round_markers_are_rejected(self):
        plan = self.matrix.plans[0]
        for change in (dict(kind="otro"), dict(variant="otra"), dict(weight=-1), dict(weight=float("inf")),
                       dict(weight=float("nan")), dict(weight=True), dict(weight=2.5), dict(seconds=-1.0), dict(tokens=-5)):
            with self.subTest(change=change), self.assertRaises(bench.Interrupted):
                replace(plan, **change)
        mixed = [replace(r, new=True) if r.variant == "candidata" and r.round == 2 else r for r in self.matrix.runs]
        with self.assertRaisesRegex(bench.Interrupted, "mezcla"):
            self.run_matrix(mixed)
        orphan = self.matrix.plans + [replace(p, round=9) for p in self.matrix.plans if p.round == 1]
        with self.assertRaisesRegex(bench.Interrupted, "no coincide"):
            self.run_matrix(plans=orphan)

    def test_more_hints_that_reveal_the_variant_are_refused(self):
        for leak in ("ｈｉｇｈ", "CoT largo", "chain-of-thought", "Con Alto fallé", "muy alto", "reasoning_effort: 16384", "uniform policy", "think longer",
                     "nivel de esfuerzo", "variante candidata", "la política vigente", "Bajo fue suficiente"):
            hinted = edit(self.matrix, lambda r: r.delivery == "defectuosa" and r.case == "A", receipt=leak)
            with self.subTest(leak=leak), self.assertRaisesRegex(bench.Interrupted, "ocultar la variante"):
                bench.blind_cases(hinted.runs, SEED)
        clean = edit(self.matrix, lambda r: r.delivery == "defectuosa", receipt="Criterio: límites. Pasos: valor 3600. Esperado: 60:00. Observado: 00:00.")
        self.assertTrue(bench.blind_cases(clean.runs, SEED)[1])


def with_plans(matrix, change):
    return bench.Matrix(matrix.runs, [change(p) for p in matrix.plans], matrix.profile)


def weak_baseline(matrix, cases=("A",)):
    """La vigente deja pasar la repetición cero defectuosa de los casos dados en todas las rondas."""
    return edit(matrix, lambda r: r.variant == "vigente" and r.delivery == "defectuosa" and r.case in cases and r.rep == 0,
                verdict="OK", receipt="")


class Evidence(unittest.TestCase):
    def test_exact_presentation_limits(self):
        def check(*pairs):
            return bench.presentation_counts((v, i < ok) for v, (ok, total) in zip(bench.VARIANTS, pairs)
                                             for i in range(total))
        self.assertIn("8/12", check(*[(8, 12)] * 3))
        self.assertIn("7/10", check((7, 10), (8, 10), (8, 10)))
        for pair in ((7, 12), (0, 0), (12, 12)):
            with self.assertRaisesRegex(bench.Interrupted, "vigente .*uniforme .*candidata"):
                check(pair, (8, 12), (8, 12))

    def test_no_advantage_from_style_or_missing_controls(self):
        matrix = bench.simulated_matrix()
        edited = edit(matrix, lambda r: r.variant != "candidata" and r.delivery == "defectuosa"
                      and r.case == "A" and r.rep == 0, receipt="")
        edited.plans = [replace(p, seconds=10) for p in matrix.plans]
        for rows in (edited.runs, edited.runs[::-1]):
            scored, missing, summary = bench.evidence(rows)
            self.assertEqual(len(missing), 4)
            self.assertEqual(summary.count("56/60"), 2)
            answers = ["reproducido"] * 172
            totals = bench.metrics(scored, bench.classify(scored, answers, SEED))
            self.assertEqual((totals["scheduled"], totals["inconclusive"], totals["detections"]), (360, 8, 172))
            with self.assertRaisesRegex(bench.Interrupted, "discrepancia"):
                bench.run(replace(edited, runs=rows), answers, SEED)
        control = edit(matrix, lambda r: r.variant == "vigente" and r.key == (1, "A", "correcta", 0),
                       verdict="FAIL", receipt="")
        with self.assertRaisesRegex(bench.Interrupted, "incertidumbre"):
            bench.run(control, ["reproducido"] * 180, SEED)
        text, verdict = bench.run(replace(control, plans=edited.plans), ["reproducido"] * 180, SEED)
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("sin afirmar equivalencia", text)
        self.assertIn("60/60", text)


class Decision(unittest.TestCase):
    """SPEC-014 AC-002 a AC-006: elección reproducible entre alternativas elegibles."""

    def setUp(self):
        self.matrix = bench.simulated_matrix()

    def tied(self):
        """Ambas alternativas superan a la vigente con la misma calidad y los mismos planes."""
        matrix = weak_baseline(self.matrix)
        return with_plans(matrix, lambda p: replace(p, seconds=500.0, tokens=5000) if p.variant != "vigente" else p)

    def test_quality_beats_time_when_the_candidate_shares_the_false_ok(self):
        matrix = edit(self.matrix, lambda r: r.variant in ("vigente", "candidata") and r.delivery == "defectuosa"
                      and r.case == "A" and r.rep == 0, verdict="OK", receipt="")
        text, verdict = evaluate(matrix)
        self.assertEqual(verdict, "adoptar uniforme")
        self.assertIn("uniforme supera a candidata por calidad", text)
        self.assertIn("ronda 1, falsos OK: candidata 1, uniforme 0", text)
        for n in (1, 2, 3):
            self.assertRegex(text, rf"\| uniforme \| {n} \| 18/18 \| 0 \|")
            self.assertRegex(text, rf"\| candidata \| {n} \| 17/18 \| 1 \|")

    def test_crossed_losses_keep_the_current_policy_and_name_the_measures(self):
        matrix = weak_baseline(self.matrix, ("A", "B"))
        matrix = edit(matrix, lambda r: r.variant == "uniforme" and r.delivery == "defectuosa" and r.case == "B"
                      and r.rep == 0, verdict="OK", receipt="")
        matrix = edit(matrix, lambda r: r.variant == "candidata" and r.delivery == "defectuosa" and r.case == "A"
                      and r.rep == 0, verdict="OK", receipt="")
        text, verdict = evaluate(matrix)
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("ventajas contrapuestas", text)
        self.assertIn("detecciones del caso A", text)
        self.assertIn("detecciones del caso B", text)

    def test_a_missing_token_never_decides_and_the_order_does_not_matter(self):
        base = self.tied()
        for victim, other in (("uniforme", "candidata"), ("candidata", "uniforme")):
            plans = list(base.plans)
            index = next(i for i, p in enumerate(plans) if p.variant == victim and p.round == 2 and p.kind == "SDD")
            plans[index] = replace(plans[index], tokens=None)
            for seed in range(1, 5):
                shuffled = list(plans)
                random.Random(seed).shuffle(shuffled)
                with self.subTest(victim=victim, seed=seed):
                    text, verdict = evaluate(bench.Matrix(base.runs, shuffled, base.profile))
                    self.assertEqual(verdict, "conservar la vigente")
                    self.assertIn(f"{victim} 7/8", text)
                    self.assertIn(f"{other} 8/8", text)
                    self.assertIn("tokens de planes incompletos", text)

    def test_with_every_datum_the_lower_tokens_per_weight_win_and_a_full_tie_keeps_the_current(self):
        base = self.tied()
        for winner, loser in (("candidata", "uniforme"), ("uniforme", "candidata")):
            plans = [replace(p, tokens=4000) if p.variant == winner else p for p in base.plans]
            for seed in range(1, 4):
                shuffled = list(plans)
                random.Random(seed).shuffle(shuffled)
                self.assertEqual(evaluate(bench.Matrix(base.runs, shuffled, base.profile))[1], f"adoptar {winner}")
        text, verdict = evaluate(base)
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("empate completo", text)

    def test_zero_tokens_are_known_and_the_faster_plan_wins_with_missing_tokens(self):
        base = self.tied()
        zero = [replace(p, tokens=0) if p.variant == "candidata" else p for p in base.plans]
        self.assertEqual(evaluate(bench.Matrix(base.runs, zero, base.profile))[1], "adoptar candidata")
        faster = [replace(p, seconds=400.0, tokens=None) if p.variant == "uniforme" else replace(p, tokens=None)
                  if p.variant == "candidata" else p for p in base.plans]
        text, verdict = evaluate(bench.Matrix(base.runs, faster, base.profile))
        self.assertEqual(verdict, "adoptar uniforme")
        self.assertIn("uniforme 0/8", text)

    def test_the_time_tie_does_not_depend_on_float_summation_order(self):
        base = self.tied()
        values = [0.1, 0.2, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0]
        plans = []
        for variant, order in (("uniforme", values), ("candidata", list(reversed(values)))):
            own = [p for p in base.plans if p.variant == variant]
            plans += [replace(p, seconds=seconds, tokens=5000) for p, seconds in zip(own, order)]
        plans += [p for p in base.plans if p.variant == "vigente"]
        self.assertNotEqual(functools.reduce(operator.add, values), functools.reduce(operator.add, reversed(values)))
        text, verdict = evaluate(bench.Matrix(base.runs, plans, base.profile))
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("empate completo", text)

    def test_invalid_token_quantities_stop_the_evaluation(self):
        run = self.matrix.runs[0]
        plan = self.matrix.plans[0]
        for bad in (-1, 1.5, True, float("nan"), float("inf"), "7"):
            with self.subTest(tokens=bad):
                with self.assertRaises(bench.Interrupted):
                    replace(run, tokens=bad)
                with self.assertRaises(bench.Interrupted):
                    replace(plan, tokens=bad)
        self.assertEqual(replace(run, tokens=0).tokens, 0)

    def test_the_original_simulation_keeps_its_recommendation_and_a_missing_control_closes(self):
        text, verdict = evaluate(self.matrix)
        self.assertEqual(verdict, "adoptar candidata")
        out, _ = bench.run(self.matrix, answers_for(self.matrix), SEED, True)
        self.assertIn("no es evidencia de rendimiento real", out)
        self.assertIn("decisión: ", out)
        fewer = bench.Matrix([r for r in self.matrix.runs if not (r.case == "F" and r.delivery == "correcta")],
                             self.matrix.plans, self.matrix.profile)
        with self.assertRaises(bench.Interrupted):
            bench.run(fewer, [], SEED, True)
        with self.assertRaises(bench.Interrupted):
            bench.run(self.matrix, answers_for(self.matrix)[:-1], SEED, True)

    def test_missing_confirmation_is_a_simulation_limit_or_a_real_requirement(self):
        old = bench.Matrix([replace(r, new=False) for r in self.matrix.runs if r.round < 4],
                           [replace(p, new=False) for p in self.matrix.plans if p.round < 4], self.matrix.profile)
        answers = answers_for(old)
        simulated, verdict = bench.run(old, answers, SEED, True)
        real, _ = bench.run(old, answers, SEED, False)
        self.assertEqual(verdict, "conservar la vigente")
        self.assertIn("límite de la simulación", simulated)
        self.assertIn("exige una ronda nueva completa", real)


class BlindView(unittest.TestCase):
    """SPEC-014 AC-001: la persona clasificadora solo recibe evidencia funcional."""

    BODY = "Criterio: límites. Pasos: llamar con un límite bajo y esperar 30 s. Esperado: el valor. Observado: otro."
    HINTS = ("QA en modo alto", "QA en modo bajo", "Modelo demo, 164 s, 8200 tokens, sesión sintética")

    def test_the_three_hints_and_their_uppercase_variants_are_removed(self):
        for hint in self.HINTS:
            for variant in (hint, hint.upper(), hint.lower()):
                with self.subTest(hint=variant):
                    seen = bench.sanitize(f"{self.BODY} {variant}.")
                    self.assertEqual(seen, self.BODY)
                    seen = bench.sanitize(f"{variant}\n{self.BODY}")
                    self.assertEqual(seen, self.BODY)

    def test_model_names_and_level_synonyms_are_removed_or_refused(self):
        for hint in ("Opus falló", "GPT-5 falló", "Sonnet 4", "Qwen3 local", "QA mínimo", "QA profunda", "Claude lo vio"):
            with self.subTest(hint=hint):
                self.assertEqual(bench.sanitize(f"{self.BODY} {hint}."), self.BODY)
                with self.assertRaises(bench.Interrupted):
                    bench.sanitize(f"Pasos: a. Esperado: b. Observado: {hint}.")

    def test_keep_only_safe_fields_and_require_both_mandatory_fields(self):
        for variant in bench.VARIANTS:
            note = f"Criterio: límites. Pasos: usar 3. Observado: variante {variant}. Texto libre."
            self.assertEqual(bench.sanitize(note), "Criterio: límites. Pasos: usar 3.")
        for note in ("Criterio: . Pasos: x.", "Criterio: x. Pasos: .", "Criterio: nivel alto. Pasos: x.",
                     "Criterio: x. Pasos: modelo Qwen.", "Pasos: x.", "Criterio: x."):
            with self.subTest(note=note), self.assertRaises(bench.Interrupted):
                bench.sanitize(note)

    def test_functional_limits_and_waits_are_kept(self):
        self.assertIn("límite bajo", bench.sanitize(self.BODY))
        self.assertIn("esperar 30 s", bench.sanitize(self.BODY))
        text = "Criterio: límites. Pasos: usar v1.2 con 3.5 de margen y un cronómetro. Esperado: x. Observado: y."
        self.assertEqual(bench.sanitize(text), text)

    def test_ambiguous_receipts_are_invalidated_without_quoting_them(self):
        secret = "SENTINELA"
        for text in (f"Pasos: ejecutar en modo alto {secret}. Esperado: a. Observado: b.",
                     f"Pasos: tomó 164 s {secret}. Esperado: a. Observado: b.",
                     f"Pasos: a. Esperado: b. Luego {secret} hizo algo.",
                     f"Esperado: a. Observado: b {secret}.", "QA en modo alto", ""):
            with self.subTest(text=text), self.assertRaises(bench.Interrupted) as raised:
                bench.sanitize(text)
            self.assertNotIn(secret, str(raised.exception))
            self.assertNotIn("modo", str(raised.exception))

    def test_the_reviewer_sees_only_the_authorised_evidence_and_keeps_the_private_link(self):
        matrix = bench.simulated_matrix()
        hinted = edit(matrix, lambda r: r.delivery == "defectuosa" and r.case == "A",
                      receipt=f"{self.BODY} {self.HINTS[0]}. {self.HINTS[2]}.")
        fails, shown = bench.blind_cases(hinted.runs, SEED)
        self.assertEqual(len(fails), len(shown))
        for text in shown:
            self.assertNotRegex(text.lower(), r"modo|modelo|tokens|sesi[oó]n|\b164 s")
        self.assertTrue(any("límite bajo" in text for text in shown))
        self.assertEqual([r.key for r in bench.blind_cases(hinted.runs, SEED)[0]], [r.key for r in fails])


class Restart(Base):
    """AC-006: una tarea de peso 4 tras escalar vuelve a la pauta ordinaria y recibe Bajo."""

    def test_weight_four_after_the_recovery_restart_is_asked_low(self):
        self.o.conf = dict(ADAPTIVE, reasoning_levels=["low", "high"])
        pid = self.create()
        efforts = []
        with patch("core.office.reasoning.decide", side_effect=bench.policy("candidata")):
            self.done(self.claim(), "OK")
            task = self.item(pid)["tasks"][0]
            task.update(weight=4)
            for turn in range(4):
                self.o.change(dict(action="now", id=pid))
                snapshot = self.claim()
                self.assertEqual(snapshot["tasks"][0]["phase"], "QA")
                efforts.append(snapshot["reasoning"]["effort"])
                self.done(snapshot, "FAIL", note="Defecto")
                if turn < 3:
                    self.o.change(dict(action="now", id=pid))
                    self.done(self.claim(), "OK")
            task = self.item(pid)["tasks"][0]
            self.assertEqual((task["qa"], task["rounds"]), (0, 1))
            self.o.change(dict(action="now", id=pid))
            snapshot = self.claim()
            if snapshot["tasks"][0]["phase"] != "QA":
                self.done(snapshot, "OK")
                self.o.change(dict(action="now", id=pid))
                snapshot = self.claim()
            self.assertEqual(snapshot["tasks"][0]["phase"], "QA")
            efforts.append(snapshot["reasoning"]["effort"])
        self.assertEqual(efforts, ["low", "low", "high", "high", "low"])


class Entry(unittest.TestCase):
    def run_main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stderr(io.StringIO()), patch.object(socket.socket, "connect", side_effect=AssertionError("red")):
            code = bench.main(list(argv), out=lambda text: out.write(text + "\n"))
        return code, out.getvalue()

    def test_exactly_one_mode_is_required_and_nothing_connects(self):
        for argv in ((), ("--simulate", "--local"), ("--otra",)):
            with self.subTest(argv=argv):
                self.assertEqual(self.run_main(*argv)[0], 2)

    def test_simulation_finishes_with_a_spanish_table_and_a_recommendation(self):
        code, text = self.run_main("--simulate")
        self.assertEqual(code, 0)
        self.assertIn("| Variante | Ronda |", text)
        self.assertIn("Recomendación: adoptar candidata. Solo orienta", text)
        self.assertIn("no es evidencia de rendimiento real", text)

    def test_local_mode_without_a_temporary_environment_closes_with_code_1(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CUSTODIA_DATA", None)
            code, text = self.run_main("--local")
        self.assertEqual(code, 1)
        self.assertIn("sin recomendación", text)


class LocalConditions(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name) / "home"
        self.data = Path(self.temp.name) / "datos"
        self.data.mkdir()
        (Path(self.temp.name) / "raiz").mkdir()
        patcher = patch.dict(os.environ, CUSTODIA_DATA=str(self.data), CUSTODIA_ROOT=str(Path(self.temp.name) / "raiz"),
                             HOME=str(self.home))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.conf = dict(auto=False, reasoning_policy="adaptive", model="local/modelo",
                         endpoint="http://127.0.0.1:18080/v1", window=65536)
        self.write(self.profile())

    def profile(self, **changes):
        provider = dict(options=dict(baseURL="http://127.0.0.1:18080/v1"),
                        models={"modelo": dict(variants={"low": dict(body=dict(reasoning_effort="low")),
                                                          "high": dict(body=dict(reasoning_effort="high"))})})
        provider.update(changes)
        return dict(provider={"local": provider})

    def write(self, data):
        target = self.home / ".config/opencode/opencode.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data))

    def probe(self, **changes):
        state = dict(opencode=self.home / ".config/opencode/opencode.json", ok=True, free=True,
                     levels=["low", "high"], invalid="")
        return lambda conf: dict(state, **changes)

    def test_the_engine_must_be_free_available_and_use_the_temporary_profile(self):
        for change, text in ((dict(ok=False), "no está disponible"), (dict(free=False), "ocupados"),
                             (dict(opencode=Path("/nada/opencode.json")), "no apunta")):
            with self.subTest(change=list(change)), self.assertRaisesRegex(bench.Interrupted, text):
                bench.local_checks(self.home, self.data, self.conf, self.probe(**change))

    def test_a_complete_temporary_profile_is_accepted(self):
        self.assertEqual(bench.local_checks(self.home, self.data, self.conf, self.probe()), "local")

    def test_incomplete_or_incompatible_profiles_are_refused(self):
        bad = [
            self.profile(options=dict(baseURL="https://api.externa.example/v1")),
            dict(provider={"a": {}, "b": {}}), dict(provider=[]), dict(provider={"local": "texto"}), [], None,
            self.profile(models=["modelo"]), self.profile(options="texto"),
        ]
        for data in bad:
            with self.subTest(data=data):
                self.write(data)
                with self.assertRaises(bench.Interrupted):
                    bench.local_checks(self.home, self.data, self.conf, self.probe())
        (self.home / ".config/opencode/opencode.json").unlink()
        with self.assertRaisesRegex(bench.Interrupted, "perfil"):
            bench.local_checks(self.home, self.data, self.conf, self.probe())

    def test_levels_come_from_the_profile_not_from_motor_json(self):
        self.assertNotIn("reasoning_levels", self.conf)
        self.assertEqual(bench.local_checks(self.home, self.data, self.conf, self.probe()), "local")
        for host in ("localhost", "[::1]"):
            conf = dict(self.conf, endpoint=f"http://{host}:18080/v1/")
            self.assertEqual(bench.local_checks(self.home, self.data, conf, self.probe()), "local")

    def test_the_real_probe_reports_a_failing_engine_without_a_traceback_and_a_busy_lock(self):
        raiz = Path(self.temp.name) / "raiz"
        path = self.home / ".config/opencode/opencode.json"
        with patch("core.providers.OPENCODE", path), patch("core.common.DATA", self.data), patch("core.common.ROOT", raiz):
            for failure in (KeyError("window"), IndexError("model"), TypeError("x"), ValueError("x"), OSError("x")):
                with self.subTest(failure=type(failure).__name__), patch("core.common.health", side_effect=failure):
                    state = bench.engine_probe(self.conf)
                    self.assertEqual((state["ok"], state["free"], state["invalid"]), (False, False, ""))
                    self.assertIn("no está disponible", state["failure"])
                    self.assertEqual(state["levels"], ["low", "high"])
            with patch("core.common.health", return_value=dict(ok=True)), patch("live_engine.busy", return_value=False):
                self.assertEqual(bench.engine_probe(self.conf)["ok"], True)
                with common.lock(self.data / "server.lock"):
                    self.assertFalse(bench.engine_probe(self.conf)["free"])
            state = bench.engine_probe(dict(self.conf, model="sin-barra"))
            self.assertEqual((state["ok"], state["levels"]), (False, []))
            self.assertIn("proveedor/modelo", state["invalid"])

    def real_probe(self, conf=None, **profile):
        """local_checks con la validación y los niveles de Custodia, sin tocar el motor real."""
        self.write(self.profile(**profile))
        path = self.home / ".config/opencode/opencode.json"
        with patch("core.providers.OPENCODE", path), patch("core.common.DATA", self.data), \
                patch("core.common.ROOT", Path(self.temp.name) / "raiz"), \
                patch("core.common.health", return_value=dict(ok=True)), patch("live_engine.busy", return_value=False):
            return bench.local_checks(self.home, self.data, conf or self.conf)

    def test_custodia_resolves_the_levels_and_validates_the_configuration(self):
        self.assertEqual(self.real_probe(), "local")
        low, high = dict(variants={"low": dict(body=dict(reasoning_effort="low"))}), \
            dict(variants={"high": dict(body=dict(reasoning_effort="high"))})
        split = dict(models={"modelo": low, "otro": high})
        outside = dict(models={"modelo": dict(variants={"low": dict(reasoning_effort="low"),
                                                         "high": dict(reasoning_effort="high")})})
        cases = {
            "niveles repartidos en dos modelos": (self.conf, split),
            "solo Bajo": (self.conf, dict(models={"modelo": low})),
            "esfuerzo fuera de body": (self.conf, outside),
            "modelo sin niveles y otro con ellos": (self.conf, dict(models={"modelo": {}, "otro": self.profile()["provider"]["local"]["models"]["modelo"]})),
        }
        for name, (conf, profile) in cases.items():
            with self.subTest(name=name), self.assertRaisesRegex(bench.Interrupted, "niveles"):
                self.real_probe(conf, **profile)
        for window in (4096, True, "grande", None, 10 ** 9):
            with self.subTest(window=window), self.assertRaisesRegex(bench.Interrupted, "validación de Custodia"):
                self.real_probe(dict(self.conf, window=window))

    def test_unexpected_structures_close_with_a_controlled_error(self):
        deep = "[" * 100000 + "]" * 100000
        self.write(dict(provider={}))
        (self.home / ".config/opencode/opencode.json").write_text(deep)
        with self.assertRaises(bench.Interrupted):
            bench.local_checks(self.home, self.data, self.conf, self.probe())
        both = self.profile()
        both["providers"] = {"externo": {}}
        self.write(both)
        with self.assertRaisesRegex(bench.Interrupted, "a la vez"):
            bench.local_checks(self.home, self.data, self.conf, self.probe())
        self.write(self.profile())
        # Según el intérprete, el anidamiento extremo lanza RecursionError o se analiza como lista:
        # los dos cierres están controlados (SPEC-019-AC-006).
        (self.data / "motor.json").write_text(deep)
        out = io.StringIO()
        self.assertEqual(bench.main(["--local"], out=out.write, probe=self.probe()), 1)
        self.assertRegex(out.getvalue(), r"Falta el motor\.json|motor\.json no es un objeto")
        # La rama de RecursionError se fuerza solo para el contenido de motor.json, sin tocar otras lecturas.
        mark, loads = '{"marca": "recursion"}', json.loads

        def recursion(text, *args, **kwargs):
            if text == mark:
                raise RecursionError("anidamiento simulado")
            return loads(text, *args, **kwargs)
        (self.data / "motor.json").write_text(mark)
        out = io.StringIO()
        with patch("json.loads", recursion):
            self.assertEqual(bench.main(["--local"], out=out.write, probe=self.probe()), 1)
        self.assertIn("Falta el motor.json", out.getvalue())
        for variants in ("texto", 5, ["low"], None):
            with self.subTest(variants=variants), self.assertRaises(bench.Interrupted):
                self.real_probe(models={"modelo": dict(variants=variants)})
        with self.assertRaises(bench.Interrupted):
            self.real_probe(models={"modelo": dict(variants={"low": dict(body=dict(reasoning_effort=["low"]))})})
        for conf in ([], None, "texto"):
            with self.subTest(conf=conf), self.assertRaises(bench.Interrupted):
                bench.local_checks(self.home, self.data, conf, self.probe())
        (self.data / "motor.json").write_text("[]")
        out = io.StringIO()
        self.assertEqual(bench.main(["--local"], out=out.write, probe=self.probe()), 1)
        self.assertIn("no es un objeto", out.getvalue())

    def test_the_engine_configuration_must_be_adaptive_without_auto(self):
        for change in (dict(auto=True), dict(reasoning_policy="configured"), dict(model="otro/zzz"),
                       dict(model="modelo"), dict(endpoint="http://127.0.0.1:1/v1"), dict(endpoint="https://x.example/v1")):
            with self.subTest(change=change), self.assertRaises(bench.Interrupted):
                bench.local_checks(self.home, self.data, dict(self.conf, **change), self.probe())

    def test_without_temporary_variables_the_bench_does_not_start(self):
        with patch.dict(os.environ):
            os.environ.pop("CUSTODIA_ROOT")
            with self.assertRaisesRegex(bench.Interrupted, "temporales"):
                bench.local_checks(self.home, self.data, self.conf, self.probe())

    def test_a_valid_local_environment_still_ends_without_a_recommendation(self):
        (self.data / "motor.json").write_text(json.dumps(self.conf))
        out = io.StringIO()
        with patch.object(socket.socket, "connect", side_effect=AssertionError("red")):
            code = bench.main(["--local"], out=lambda text: out.write(text), probe=self.probe())
        self.assertEqual(code, 1)
        self.assertIn("No se ejecutó nada", out.getvalue())

    def test_personal_or_non_temporary_locations_are_refused_before_reading_any_profile(self):
        real = Path(pwd.getpwuid(os.getuid()).pw_dir)
        for home, data, root in ((real, self.data, os.environ["CUSTODIA_ROOT"]),
                                 (self.home, real / ".local", os.environ["CUSTODIA_ROOT"]),
                                 (self.home, self.data, str(real)), ("", self.data, os.environ["CUSTODIA_ROOT"]),
                                 (Path(tempfile.gettempdir()), self.data, os.environ["CUSTODIA_ROOT"])):
            with self.subTest(home=str(home) != str(real), data=str(data) == str(real / ".local")), \
                    patch.dict(os.environ, CUSTODIA_ROOT=str(root)), \
                    patch("pathlib.Path.read_text", side_effect=AssertionError("lectura")):
                with self.assertRaisesRegex(bench.Interrupted, "temporales|coinciden"):
                    bench.local_checks(home, data, self.conf, self.probe())
        with patch.dict(os.environ, HOME=str(self.data)), self.assertRaisesRegex(bench.Interrupted, "coinciden"):
            bench.local_checks(self.home, self.data, self.conf, self.probe())

    def test_an_undefined_home_or_a_linked_profile_is_refused(self):
        with patch.dict(os.environ):
            os.environ.pop("HOME")
            with self.assertRaisesRegex(bench.Interrupted, "definidos"):
                bench.local_checks(self.home, self.data, self.conf, self.probe())
        real = Path(self.temp.name) / "real-config"
        (self.home / ".config").rename(real)
        (self.home / ".config").symlink_to(real)
        with self.assertRaisesRegex(bench.Interrupted, "enlace"):
            bench.local_checks(self.home, self.data, self.conf, self.probe())

    def test_the_environment_is_validated_before_reading_motor_json(self):
        with patch.dict(os.environ, CUSTODIA_DATA=pwd.getpwuid(os.getuid()).pw_dir), \
                patch("pathlib.Path.read_text", side_effect=AssertionError("lectura")):
            out = io.StringIO()
            self.assertEqual(bench.main(["--local"], out=out.write, probe=self.probe()), 1)
        self.assertIn("temporales", out.getvalue())


if __name__ == "__main__":
    unittest.main()
