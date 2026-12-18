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
