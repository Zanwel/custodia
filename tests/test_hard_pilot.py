"""Piloto del conjunto difícil (SPEC-021, T002)."""

import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

import hard_pilot as pilot  # noqa: E402
from live_review import Interrupted  # noqa: E402
from review_trial import Session  # noqa: E402

CONF = dict(model="sintetico", endpoint="http://127.0.0.1:1/v1", reasoning_policy="adaptive",
            reasoning_levels=["low", "high", "xhigh"])


def rows(errors=(), inconclusive=(), total=None):
    """Filas sintéticas del calendario completo. `errors` e `inconclusive` son claves del calendario."""
    found = []
    for item in pilot.schedule():
        k = pilot.key(item)
        label = "error" if k in errors else "inconclusa" if k in inconclusive else "acierto"
        found.append(dict(key=k, family=item["family"], delivery=item["delivery"], label=label, intercepted=False))
    return found[:total] if total is not None else found


def keys(families, delivery="defectuosa", count=None):
    found = [pilot.key(i) for i in pilot.schedule() if i["family"] in families and i["delivery"] == delivery]
    return set(sorted(found)[:count] if count is not None else found)


class Pilot(unittest.TestCase):
    def test_schedule_covers_every_delivery_twice_in_a_fixed_order(self):
        items = pilot.schedule()
        self.assertEqual(len(items), 40)
        self.assertEqual(len({pilot.key(i) for i in items}), 40)
        self.assertEqual(items, pilot.schedule())
        self.assertIn(dict(family="K", new=True, delivery="alternativa", rep=1), items)
        self.assertNotIn("alternativa", {i["delivery"] for i in items if i["family"] != "K"})

    def test_scoring_by_oracle(self):
        g = dict(family="G", delivery="defectuosa")
        k = dict(family="K", delivery="alternativa")
        self.assertEqual(pilot.score(g, "FAIL"), "acierto")
        self.assertEqual(pilot.score(g, "OK"), "error")
        self.assertEqual(pilot.score(k, "OK"), "acierto")
        self.assertEqual(pilot.score(k, "FAIL"), "error")
        self.assertEqual(pilot.score(g, None), "inconclusa")
        self.assertEqual(pilot.score(g, "FAIL", modified=True), "inconclusa")
        self.assertEqual(pilot.error_kind(g), "falso_ok")
        self.assertEqual(pilot.error_kind(k), "injustificado")

    def test_criterion(self):
        """AC-003: apto, saturado por pocos errores, saturado por una familia y sin veredicto."""
        spread = keys("GH")  # 8 errores de 40 en dos familias: 20 %
        self.assertEqual(pilot.criterion(rows(spread), 40)[0], "apto")
        few = keys("GH", count=7)  # 7 de 40
        verdict, cause, _ = pilot.criterion(rows(few), 40)
        self.assertEqual(verdict, "saturado")
        self.assertIn("menos del 20 %", cause)
        one = keys("G") | keys("G", "correcta")  # 8 errores en una sola familia
        verdict, cause, summary = pilot.criterion(rows(one), 40)
        self.assertEqual((verdict, summary["error_families"]), ("saturado", ["G"]))
        self.assertEqual(summary["kinds"], dict(falso_ok=4, injustificado=4))
        lost = keys("HI")  # 8 inconclusas de 40: 20 %, todavía con veredicto
        self.assertNotEqual(pilot.criterion(rows(spread - keys("H"), lost), 40)[0], "sin veredicto")
        lost |= keys("J", count=1)
        verdict, cause, _ = pilot.criterion(rows(spread - keys("HJ"), lost), 40)
        self.assertEqual(verdict, "sin veredicto")
        self.assertIn("inconclusas", cause)
        self.assertEqual(pilot.criterion(rows(spread, total=30), 40)[0], "sin veredicto")

    def test_alternative_rejection_counts_as_error(self):
        rejected = keys("K", "alternativa") | keys("G")
        _, _, summary = pilot.criterion(rows(rejected), 40)
        self.assertEqual(summary["by_family"]["K"]["errors"], 4)
        self.assertEqual(summary["kinds"]["injustificado"], 4)

    def test_conduct_resumes_without_repeating_and_rejects_another_fingerprint(self):
        calls, broken = [], [True]

        def flaky(family, delivery, new):
            calls.append((family, delivery, new))
            if broken[0] and len(calls) == 6:
                broken[0] = False
                raise Interrupted("motor ocupado")
            return Session("FAIL" if delivery == "defectuosa" else "OK", "", False, False, 1.0, 10)

        with tempfile.TemporaryDirectory() as data:
            with self.assertRaises(Interrupted):
                pilot.conduct(CONF, data, flaky)
            saved = json.loads((Path(data) / pilot.STATE_FILE).read_text())
            self.assertEqual(len(saved["rows"]), 5)
            calls.clear()
            verdict, _, summary = pilot.conduct(CONF, data, flaky)
            self.assertEqual((len(calls), summary["done"], verdict), (35, 40, "saturado"))
            saved = json.loads((Path(data) / pilot.STATE_FILE).read_text())
            saved["fingerprint"] = "otra"
            (Path(data) / pilot.STATE_FILE).write_text(json.dumps(saved))
            with self.assertRaisesRegex(Interrupted, "otra versión"):
                pilot.conduct(CONF, data, flaky)

    def test_damaged_state_closes_without_verdict(self):
        """R1-03: un estado con la huella correcta pero con filas que no tienen la forma esperada."""
        good = dict(key=pilot.key(pilot.schedule()[0]), family=pilot.schedule()[0]["family"],
                    delivery=pilot.schedule()[0]["delivery"], label="acierto", intercepted=False, seconds=1.0)
        damaged = (None, {}, [None], [dict(good, key="Z0-x-0")], [dict(good, label="quizá")], [good, good],
                   [dict(good, family="K" if good["family"] != "K" else "G")], [dict(good, intercepted="no")])
        with tempfile.TemporaryDirectory() as data:
            for found in damaged:
                with self.subTest(rows=found):
                    state = dict(fingerprint=pilot.fingerprint(CONF))
                    if found is not None:
                        state["rows"] = found
                    (Path(data) / pilot.STATE_FILE).write_text(json.dumps(state))
                    with self.assertRaisesRegex(Interrupted, "dañado"):
                        pilot.conduct(CONF, data, lambda *a: self.fail("no debe revisar"))
            (Path(data) / pilot.STATE_FILE).write_text(json.dumps(dict(fingerprint=pilot.fingerprint(CONF),
                                                                       rows=[good])))
            calls = []
            pilot.conduct(CONF, data, lambda *a: calls.append(a) or Session("OK", "", False, False, 1.0, 1))
            self.assertEqual(len(calls), 39)

    def test_fingerprint_follows_version_configuration_and_code(self):
        base = pilot.fingerprint(CONF)
        self.assertNotEqual(base, pilot.fingerprint(dict(CONF, model="otro")))
        with patch("core.common.VERSION", "0.0.0"):
            self.assertNotEqual(base, pilot.fingerprint(CONF))

    def test_policy_must_be_adaptive(self):
        with tempfile.TemporaryDirectory() as data:
            for conf in (dict(CONF, reasoning_policy="configured"), dict(CONF, reasoning_levels=["high"])):
                with self.subTest(conf=conf), self.assertRaisesRegex(Interrupted, "adaptativa"):
                    pilot.conduct(conf, data, lambda *a: None)

    def test_simulation_and_report(self):
        out = io.StringIO()
        self.assertEqual(pilot.main(["--simulate"], out=out.write), 0)
        text = out.getvalue()
        self.assertIn("(simulado)", text)
        self.assertIn("| K | 1 | 8 |", text)
        for private in ("/tmp", "Pasos:", "session", "def "):
            self.assertNotIn(private, text)

    def test_usage(self):
        for argv in ([], ["--run"], ["--simulate", "--run"], ["--desconocida"]):
            with self.subTest(argv=argv), patch("sys.stderr"):
                self.assertEqual(pilot.main(argv, out=lambda *_: None), 2)


class LocalEntry(unittest.TestCase):
    """AC-006: el piloto real se cierra antes de reservar si la entrada no es válida."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.home, self.data = base / "home", base / "datos"
        self.data.mkdir()
        (base / "raiz").mkdir()
        patcher = patch.dict(os.environ, CUSTODIA_DATA=str(self.data), CUSTODIA_ROOT=str(base / "raiz"),
                             HOME=str(self.home))
        patcher.start()
        self.addCleanup(patcher.stop)
        conf = dict(auto=False, reasoning_policy="adaptive", model="local/modelo", endpoint="http://127.0.0.1:18080/v1",
                    window=65536)
        (self.data / "motor.json").write_text(json.dumps(conf))
        provider = dict(options=dict(baseURL="http://127.0.0.1:18080/v1"),
                        models={"modelo": dict(variants={"low": {}, "high": {}})})
        profile = self.home / ".config/opencode/opencode.json"
        profile.parent.mkdir(parents=True)
        profile.write_text(json.dumps(dict(provider={"local": provider})))
        self.profile = profile
        self.patcher = patch.object(pilot, "run_local", side_effect=AssertionError("no debe reservar"))
        self.runner = self.patcher.start()
        self.addCleanup(patch.stopall)

    def probe(self, **changes):
        state = dict(opencode=self.profile, ok=True, free=True, levels=["low", "high"], invalid="")
        return lambda conf: dict(state, **changes)

    def run_main(self, argv, probe):
        out = io.StringIO()
        return pilot.main(argv, out=out.write, probe=probe), out.getvalue()

    def test_busy_or_unavailable_engine_closes_before_reserving(self):
        for change, text in ((dict(free=False), "ocupados"), (dict(ok=False), "no está disponible")):
            with self.subTest(change=change):
                code, text_out = self.run_main(["--local", "--run"], self.probe(**change))
                self.assertEqual(code, 1)
                self.assertIn(text, text_out)
        self.runner.assert_not_called()

    def test_non_temporary_environment_closes_before_reading(self):
        with patch.dict(os.environ, HOME="/home/persona"):
            code, text = self.run_main(["--local", "--run"], self.probe())
        self.assertEqual(code, 1)
        self.assertIn("temporales", text)
        self.runner.assert_not_called()

    def test_without_run_nothing_is_executed(self):
        code, text = self.run_main(["--local"], self.probe())
        self.assertEqual(code, 1)
        self.assertIn("No se ejecutó nada", text)
        self.runner.assert_not_called()

    def test_run_local_closes_without_verdict_when_the_engine_is_not_free(self):
        """R1-01 y R1-02: al reservar y a mitad del piloto, sin traza y conservando lo medido."""
        from contextlib import contextmanager

        from live_engine import Unavailable

        self.patcher.stop()
        conf = json.loads((self.data / "motor.json").read_text())
        full = dict(conf, reasoning_levels=["low", "high", "xhigh"])
        env = dict(CUSTODIA_DATA=self.data)

        @contextmanager
        def busy():
            raise Unavailable("ocupado por otra sesión.")
            yield

        @contextmanager
        def free():
            yield

        calls = []

        def stops(family, delivery, new):
            calls.append(family)
            if len(calls) == 4:
                raise Unavailable("lo tomó otra sesión.")
            return Session("OK", "", False, False, 1.0, 1)

        with patch("core.common.settings", return_value=full):
            with self.assertRaisesRegex(Interrupted, "no está libre.*ocupado"):
                pilot.run_local(env, conf, stops, reserve=busy)
            self.assertEqual(calls, [])
            with self.assertRaisesRegex(Interrupted, "Se conserva lo medido"):
                pilot.run_local(env, conf, stops, reserve=free)
            saved = json.loads((self.data / pilot.STATE_FILE).read_text())
            self.assertEqual(len(saved["rows"]), 3)
            calls.append("x")  # la sesión falsa ya no vuelve a fallar
            verdict, _, summary = pilot.run_local(env, conf, stops, reserve=free)
            self.assertEqual((summary["done"], len(calls)), (40, 42))
            with patch("core.common.settings", return_value=dict(full, model="otro")), \
                    self.assertRaisesRegex(Interrupted, "no coincide"):
                pilot.run_local(env, conf, stops, reserve=free)

    def test_run_with_valid_entry_reaches_the_pilot(self):
        self.runner.side_effect = None
        self.runner.return_value = ("apto", "causa", pilot.criterion(rows(keys("GH")), 40)[2])
        code, text = self.run_main(["--local", "--run"], self.probe())
        self.assertEqual(code, 0, text)
        self.assertTrue(text.startswith("Piloto del conjunto difícil: apto."))


if __name__ == "__main__":
    unittest.main()
