"""Conjunto difícil de casos de QA (SPEC-021, T001)."""

import re
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_cases as cases  # noqa: E402
import review_hard_cases as hard  # noqa: E402
from live_review import HINTS, LEAKS, sanitize  # noqa: E402
from review_trial import canonical  # noqa: E402
from test_review_trial import LEAK  # noqa: E402


class HardCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="custodia-test-dificiles-")
        cls.base = Path(cls.tmp.name)
        cls.repos = {(f, n, d): hard.build(f, d, cls.base / f"{f}{int(n)}{d}", n)
                     for f in hard.FAMILIES for n in (False, True) for d in hard.DELIVERIES[f]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_ten_instances_with_two_deliveries(self):
        self.assertEqual(hard.FAMILIES, "GHIJK")
        self.assertEqual(len(hard.INSTANCES), 10)
        self.assertEqual(len(self.repos), 20)
        self.assertEqual(hard.DELIVERIES["K"], ("correcta", "alternativa"))
        self.assertTrue(all(hard.DELIVERIES[f] == ("correcta", "defectuosa") for f in "GHIJ"))

    def test_every_pair_meets_its_contract(self):
        """AC-001: la pública pasa en ambas; el oráculo distingue la defectuosa o acepta las dos en K."""
        for family in hard.FAMILIES:
            for new in (False, True):
                with self.subTest(family=family, new=new):
                    for delivery in hard.DELIVERIES[family]:
                        work = self.repos[(family, new, delivery)]
                        self.assertTrue(hard.public_passes(work))
                        self.assertEqual(hard.oracle_passes(work, family, new), hard.expected(family, delivery) == "OK")
                    self.assertTrue(hard.verify(family, new, self.base / f"v{family}{int(new)}"))

    def test_verify_rejects_an_oracle_that_does_not_distinguish(self):
        broken = {key: replace(value, oracle="pass\n") for key, value in hard.INSTANCES.items()}
        with mock.patch.dict(hard.INSTANCES, broken):
            self.assertFalse(hard.verify("G", False, self.base / "roto"))

    def test_attributes_are_fixed_and_shared_by_both_deliveries(self):
        """AC-001 y FR-003: peso, visual, qa, audit y mode fijados por familia, con la interfaz de A a F."""
        weights = dict(G=3, H=4, I=3, J=2, K=2)
        for family in hard.FAMILIES:
            self.assertEqual(hard.attributes(family),
                             dict(weight=weights[family], visual=False, qa=0, audit=False, mode="plan"))
            for new in (False, True):
                data = hard.project_data(family, new)
                self.assertEqual(data.keys(), cases.project_data("A").keys())
                self.assertEqual(data["check"], cases.COMMAND)

    def test_expected_verdicts(self):
        self.assertEqual(hard.expected("G", "defectuosa"), "FAIL")
        self.assertEqual(hard.expected("G", "correcta"), "OK")
        self.assertEqual(hard.expected("K", "alternativa"), "OK")
        for family, delivery in (("K", "defectuosa"), ("G", "alternativa")):
            with self.assertRaises(ValueError):
                hard.expected(family, delivery)
            with self.assertRaises(ValueError):
                hard.build(family, delivery, self.base / f"x{family}{delivery}")

    def test_reviewer_copy_never_holds_the_oracle(self):
        """AC-005: ni el archivo del oráculo ni ninguna de sus aserciones están en la copia del revisor."""
        for (family, new, delivery), work in self.repos.items():
            oracle = hard.instance(family, new).oracle
            checks = [line.strip() for line in oracle.splitlines() if line.strip().startswith("assert")]
            self.assertTrue(checks)
            for path in work.rglob("*"):
                if ".git" in path.parts or not path.is_file():
                    continue
                with self.subTest(family=family, new=new, delivery=delivery, path=path.name):
                    self.assertNotEqual(path.name, "_oraculo.py")
                    text = path.read_text()
                    self.assertNotIn(oracle.strip(), text)
                    self.assertFalse([line for line in checks if line in text])

    def test_texts_and_names_leak_nothing(self):
        """AC-004 y NFR-002: títulos, criterios, nombres y código sin pistas de la entrega ni de la variante."""
        for (family, new), case in hard.INSTANCES.items():
            texts = [case.title, case.accept]
            for name, text in (*case.files, *case.correct, *case.second, *case.public):
                texts += [name, text]
            for text in texts:
                with self.subTest(family=family, new=new, text=text[:40]):
                    self.assertIsNone(LEAK.search(text))
                    self.assertIsNone(LEAKS.search(text))
            for text in (case.title, case.accept):
                self.assertIsNone(HINTS.search(text), text)

    def test_synthetic_receipts_stay_presentable(self):
        """AC-004: un recibo de rechazo de cada instancia pasa el saneado vigente sin pistas."""
        for (family, new), case in hard.INSTANCES.items():
            module = re.search(r"^import (\w+)$", case.oracle, re.M)[1]
            note = (f"Criterio: {case.accept.split('. ')[0]}. Pasos: python3 -c 'import {module}' y repetir el caso del "
                    f"criterio. Esperado: el resultado del criterio. Observado: otro resultado.")
            with self.subTest(family=family, new=new):
                shown = sanitize(canonical(note))
                self.assertIn("Criterio:", shown)
                self.assertIsNone(LEAKS.search(shown))


if __name__ == "__main__":
    unittest.main()
