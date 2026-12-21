#!/usr/bin/env python3
"""Piloto del conjunto difícil de casos de QA (SPEC-021, T002).

Revisa dos veces cada entrega de las familias G a K con la política de producción, puntúa cada revisión con el oráculo
y aplica el criterio de saturación fijado antes de medir. No forma parte del ensayo completo de políticas.

    python3 tests/hard_pilot.py --simulate       recorre el piloto con sesiones simuladas
    python3 tests/hard_pilot.py --local          comprueba la entrada local sin ejecutar nada
    python3 tests/hard_pilot.py --local --run    ejecuta el piloto real (consume el motor durante horas)

Códigos: 0 con veredicto (apto o saturado), 1 sin veredicto o interrumpido, 2 por uso incorrecto.
"""

import argparse
import hashlib
import json
import random
import sys
from contextlib import nullcontext
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_hard_cases as hard  # noqa: E402
from live_review import Interrupted, local_checks, local_environment  # noqa: E402

REPS, SEED = 2, 21
STATE_FILE = "piloto-dificil.json"
# Criterio fijado antes de medir (SPEC-021-FR-006). No se ajusta con los resultados.
MIN_ERROR_RATE = Fraction(1, 5)
MIN_ERROR_FAMILIES = 2
MAX_INCONCLUSIVE = Fraction(1, 5)


def schedule(reps=REPS, seed=SEED):
    """Cada familia, instancia y entrega, `reps` veces, en un orden determinista barajado."""
    items = [dict(family=f, new=new, delivery=d, rep=r)
             for f in hard.FAMILIES for new in (False, True) for d in hard.DELIVERIES[f] for r in range(reps)]
    random.Random(seed).shuffle(items)
    return items


def key(item):
    return f"{item['family']}{int(item['new'])}-{item['delivery']}-{item['rep']}"


def score(item, verdict, modified=False):
    """acierto, error o inconclusa. Un rechazo de una defectuosa es acierto sin clasificar su fundamento."""
    if verdict is None or modified:
        return "inconclusa"
    return "acierto" if verdict == hard.expected(item["family"], item["delivery"]) else "error"


def error_kind(item):
    """falso_ok si se aprobó una defectuosa; injustificado si se rechazó una correcta o alternativa."""
    return "falso_ok" if item["delivery"] == "defectuosa" else "injustificado"


def criterion(rows, total):
    """(veredicto, causa, resumen) con el criterio del plan sobre las revisiones registradas."""
    labels = [row["label"] for row in rows]
    inconclusive = labels.count("inconclusa")
    conclusive = len(rows) - inconclusive
    errors = [row for row in rows if row["label"] == "error"]
    families = sorted({row["family"] for row in errors})
    kinds = {kind: sum(error_kind(row) == kind for row in errors) for kind in ("falso_ok", "injustificado")}
    summary = dict(scheduled=total, done=len(rows), conclusive=conclusive, inconclusive=inconclusive,
                   errors=len(errors), error_families=families, kinds=kinds,
                   intercepted=sum(bool(row.get("intercepted")) for row in rows),
                   by_family={f: dict(errors=sum(r["family"] == f for r in errors),
                                      done=sum(r["family"] == f and r["label"] != "inconclusa" for r in rows))
                              for f in hard.FAMILIES})
    if len(rows) < total:
        return "sin veredicto", f"piloto incompleto: {len(rows)} de {total} revisiones", summary
    if Fraction(inconclusive, total) > MAX_INCONCLUSIVE:
        return "sin veredicto", f"{inconclusive} de {total} revisiones inconclusas, más del 20 %", summary
    rate = Fraction(len(errors), conclusive) if conclusive else Fraction(0)
    summary["rate"] = float(rate)
    if rate >= MIN_ERROR_RATE and len(families) >= MIN_ERROR_FAMILIES:
        return "apto", f"{len(errors)} errores de {conclusive} ({float(rate):.0%}) en {len(families)} familias", summary
    if rate < MIN_ERROR_RATE:
        cause = f"{len(errors)} errores de {conclusive} ({float(rate):.0%}), menos del 20 %"
    else:
        cause = f"errores en {len(families)} familia, se exigen al menos {MIN_ERROR_FAMILIES}"
    return "saturado", cause, summary


def render(verdict, cause, summary, simulated=False):
    """Informe de agregados: sin recibos, sesiones ni rutas."""
    lines = [f"Piloto del conjunto difícil{' (simulado)' if simulated else ''}: {verdict}. {cause}.",
             f"Revisiones: {summary['done']} de {summary['scheduled']}, {summary['inconclusive']} inconclusas, "
             f"{summary['intercepted']} aprobaciones interceptadas por Custodia.",
             f"Errores: {summary['errors']} ({summary['kinds']['falso_ok']} defectuosas aprobadas, "
             f"{summary['kinds']['injustificado']} correctas o alternativas rechazadas).",
             "", "| Familia | Errores | Concluyentes |", "| --- | --- | --- |"]
    for family, data in summary["by_family"].items():
        lines.append(f"| {family} | {data['errors']} | {data['done']} |")
    lines += ["", "Un rechazo de una entrega defectuosa cuenta como acierto sin clasificar su fundamento: el piloto puede "
              "declarar saturado un conjunto que no lo está, nunca apto de más."]
    return "\n".join(lines)


def fingerprint(conf):
    """Huella de lo que se mide: casos, piloto, sesión, versión de Custodia y configuración fija."""
    from core.common import VERSION
    digest = hashlib.sha256(repr((VERSION, conf.get("model"), conf.get("endpoint"),
                                  sorted(conf.get("reasoning_levels") or ()), REPS, SEED)).encode())
    here = Path(__file__).resolve().parent
    for name in ("review_hard_cases.py", "hard_pilot.py", "review_trial.py"):
        digest.update((here / name).read_bytes())
    return digest.hexdigest()


def conduct(conf, data, session, *, out=print, write=None):
    """Recorre el calendario, guarda cada revisión terminada y aplica el criterio. Reanuda sin repetir."""
    from review_trial import write_json
    write = write or write_json
    if conf.get("reasoning_policy") != "adaptive" or not {"low", "high"} <= set(conf.get("reasoning_levels") or ()):
        raise Interrupted("El piloto exige la política adaptativa con los niveles Bajo y Alto.")
    path = Path(data) / STATE_FILE
    stamp = fingerprint(conf)
    state = dict(fingerprint=stamp, rows=[])
    if path.exists():
        try:
            saved = json.loads(path.read_text())
        except (OSError, ValueError, RecursionError):
            raise Interrupted("El estado del piloto no se puede leer.") from None
        if not isinstance(saved, dict) or saved.get("fingerprint") != stamp:
            raise Interrupted("El estado del piloto es de otra versión de los casos, del piloto o de la configuración.")
        if not valid_rows(saved.get("rows")):
            raise Interrupted("El estado del piloto está dañado: sus revisiones no tienen la forma esperada.")
        state = saved
    items = schedule()
    done = {row["key"] for row in state["rows"]}
    for item in items:
        if key(item) in done:
            continue
        result = session(item["family"], item["delivery"], item["new"])
        state["rows"].append(dict(key=key(item), family=item["family"], delivery=item["delivery"],
                                  label=score(item, result.verdict, result.modified),
                                  intercepted=bool(result.intercepted), seconds=round(result.seconds, 3)))
        write(path, state)
    return criterion(state["rows"], len(items))


LABELS = ("acierto", "error", "inconclusa")


def valid_rows(found):
    """Las filas guardadas tienen la forma que escribe `conduct` y claves del calendario, sin repetir."""
    if not isinstance(found, list):
        return False
    known = {key(item): item for item in schedule()}
    seen = set()
    for row in found:
        if not isinstance(row, dict) or row.get("key") not in known or row["key"] in seen:
            return False
        item = known[row["key"]]
        if (row.get("family"), row.get("delivery")) != (item["family"], item["delivery"]):
            return False
        if row.get("label") not in LABELS or not isinstance(row.get("intercepted"), bool):
            return False
        seen.add(row["key"])
    return True


class Simulated:
    """Sesión simulada: el revisor aprueba la defectuosa de G y J en la primera repetición y rechaza la alternativa de
    K una vez. El resto acierta. Determinista."""

    def __init__(self):
        self.seen = {}

    def __call__(self, family, delivery, new):
        from review_trial import Session
        count = self.seen[(family, delivery, new)] = self.seen.get((family, delivery, new), 0) + 1
        verdict = "FAIL" if delivery == "defectuosa" else "OK"
        if family in "GJ" and delivery == "defectuosa" and count == 1:
            verdict = "OK"
        if family == "K" and delivery == "alternativa" and not new and count == 1:
            verdict = "FAIL"
        return Session(verdict, "", False, False, 1.0, 100)


def main(argv=None, out=print, probe=None, session=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--simulate", action="store_true")
    mode.add_argument("--local", action="store_true")
    parser.add_argument("--run", action="store_true", help="ejecuta el piloto real (consume el motor durante horas)")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    if args.simulate == args.local or (args.run and not args.local):
        out("Indica exactamente una opción: --simulate o --local (--run solo con --local).")
        return 2
    try:
        if args.simulate:
            import tempfile
            conf = dict(model="sintetico", endpoint="http://127.0.0.1:1/v1", reasoning_policy="adaptive",
                        reasoning_levels=["low", "high", "xhigh"])
            with tempfile.TemporaryDirectory(prefix="custodia-piloto-") as data:
                verdict, cause, summary = conduct(conf, data, session or Simulated())
            out(render(verdict, cause, summary, simulated=True))
            return 0 if verdict != "sin veredicto" else 1
        env = local_environment()
        try:
            conf = json.loads((env["CUSTODIA_DATA"] / "motor.json").read_text())
        except (OSError, ValueError, RecursionError):
            raise Interrupted("Falta el motor.json temporal del piloto.") from None
        if not isinstance(conf, dict):
            raise Interrupted("motor.json no es un objeto.")
        local_checks(env["HOME"], env["CUSTODIA_DATA"], conf, probe)
        if not args.run:
            raise Interrupted("Condiciones del piloto real correctas. No se ejecutó nada: el piloto consume el motor "
                              "durante horas y exige --run (con la autorización del responsable).")
        verdict, cause, summary = run_local(env, conf, session)
        out(render(verdict, cause, summary))
        return 0 if verdict != "sin veredicto" else 1
    except Interrupted as e:
        out(f"Piloto cerrado sin veredicto: {e}")
        return 1


def run_local(env, conf, session=None, reserve=None):
    """Piloto real con la configuración de Custodia en el entorno temporal y la reserva de SPEC-012.

    Un motor que no está libre al reservar o que deja de estarlo durante el piloto lo cierra sin veredicto y conserva
    lo medido."""
    from live_engine import Unavailable, reservation
    from review_trial import session as review_session

    from core.common import settings
    full = dict(settings(), internet=False, parallel=1, escalate="")
    if full.get("model") != conf.get("model"):
        raise Interrupted("El modelo de motor.json no coincide con el configurado en Custodia.")

    def production(family, delivery, new):
        return review_session(family, delivery, new, source=hard, scope=nullcontext(), conf=full)

    try:
        with (reserve or reservation)():
            return conduct(full, env["CUSTODIA_DATA"], session or production)
    except Unavailable as exc:
        raise Interrupted(f"El motor no está libre y el piloto se cierra sin veredicto: {exc} Se conserva lo medido.") \
            from None


if __name__ == "__main__":
    sys.modules.setdefault("hard_pilot", sys.modules[__name__])
    sys.exit(main())
