#!/usr/bin/env python3
"""Ensayo real del razonamiento adaptativo de tres niveles (SPEC-018).

Ejecuta los mismos planes con Bajo fijo, Muy alto fijo y Adaptativo en copias independientes, con el Office real y la
política de producción, en tríos emparejados con el orden de las variantes rotado.

    python3 tests/adaptive_trial.py --simulate    recorre el ensayo completo con un motor falso

Códigos: 0 si termina, 1 si se cierra sin veredicto o se interrumpe, 2 por uso incorrecto.
"""

import argparse
import sys
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_cases as cases  # noqa: E402
from core.office import checkpoint  # noqa: E402
from live_engine import available  # noqa: E402
from live_evidence import Evidence  # noqa: E402
from live_review import Interrupted  # noqa: E402
from review_trial import PLAN_LIMIT, PlanOffice, _tokens, run_plan, seed_plan  # noqa: E402

VARIANTS = ("bajo", "muy-alto", "adaptativo")
# Escenario: (tipo de plan, plan). Sencillo ejercita los tres niveles por peso, auditoría la revisión final y exigente
# los rechazos que hacen subir el nivel.
SCENARIOS = {
    "sencillo": ("manual", cases.PLANS[False]),
    "auditoria": ("SDD", cases.PLANS[True]),
    "exigente": ("manual", cases.EXIGENTE),
}
REPS = 3
TURNS = 300


def variant_conf(base, variant):
    """Configuración de una variante: la base con solo la política y el nivel cambiados."""
    if variant not in VARIANTS:
        raise ValueError(f"Variante desconocida: {variant}")
    if base.get("reasoning_policy") != "adaptive" or not {"low", "high", "xhigh"} <= set(base.get("reasoning_levels") or ()):
        raise Interrupted("El ensayo exige la política adaptativa con los niveles Bajo, Alto y Muy alto.")
    common = dict(base, internet=False, parallel=1, escalate="")
    if variant == "bajo":
        return dict(common, reasoning_policy="configured", reasoning_effort="low")
    if variant == "muy-alto":
        return dict(common, reasoning_policy="configured", reasoning_effort="xhigh")
    return dict(common, reasoning_policy="adaptive", reasoning_effort="auto")


def schedule(reps=REPS):
    """Calendario determinista: en cada repetición, cada escenario con las tres variantes en orden rotado.

    La repetición `rep` de las tres variantes de un escenario forma un trío emparejado."""
    items = []
    for rep in range(reps):
        order = VARIANTS[rep % len(VARIANTS):] + VARIANTS[:rep % len(VARIANTS)]
        for scenario in SCENARIOS:
            items += [dict(scenario=scenario, variant=variant, rep=rep) for variant in order]
    return items


def key(item):
    return f"{item['scenario']}-{item['variant']}-{item['rep']}"


@dataclass(frozen=True)
class PlanRun:
    scenario: str
    variant: str
    rep: int
    closed: str  # terminó, plazo, bloqueo o turnos
    approved: tuple  # tareas aprobadas en plazo
    correct: tuple  # aprobadas en plazo que además superan el oráculo
    weight_approved: int
    weight_correct: int
    active: float  # segundos de ejecución
    tokens: int | None  # tokens de las ejecuciones con cobertura
    executions: int


def execute(item, base, *, office_class=PlanOffice, clock=time.time, sleep=time.sleep, check=available,
            limit=PLAN_LIMIT, timer=threading.Timer, turns=TURNS, observe=None):
    """Un plan de una variante en una copia independiente, con la política de producción sin sustituir.

    `observe(office)` recibe el Office al terminar el bucle, antes de borrar la copia (agregados de T002)."""
    kind, case = SCENARIOS[item["scenario"]]
    conf = variant_conf(base, item["variant"])
    ids = {step.id for step in case.steps}
    with tempfile.TemporaryDirectory(prefix="custodia-adaptativo-") as name:
        root = Path(name)
        office = office_class(root, root / ".state", conf)
        office.evidence = Evidence()
        _, work = seed_plan(office, root, kind, False, case=case)
        loop = run_plan(office, conf, ids, clock=clock, sleep=sleep, check=check, limit=limit, timer=timer,
                        turns=turns)
        passed = cases.plan_oracle(work, case=case)
        if observe:
            observe(office)
    correct = tuple(i for i in loop.approved if passed.get(i))
    weights = {step.id: step.weight for step in case.steps}
    return PlanRun(item["scenario"], item["variant"], item["rep"], loop.closed, loop.approved, correct,
                   sum(weights[i] for i in loop.approved), sum(weights[i] for i in correct), loop.active,
                   _tokens(loop.outs), len(loop.outs))


def conduct(base, run, items=None, out=print):
    """Recorre el calendario con `run(item, base)` y devuelve los planes en orden."""
    items = items or schedule()
    found = []
    for number, item in enumerate(items, 1):
        found.append(run(item, base))
        out(f"[{number}/{len(items)}] {item['scenario']} {item['variant']} repetición {item['rep'] + 1}")
    return found


# --- Modo simulado ---------------------------------------------------------------------------------------------------

SIMULATED = dict(model="local/sintetico", endpoint="http://127.0.0.1:1/v1", window=65536, output=4096,
                 reasoning_policy="adaptive", reasoning_effort="auto", reasoning_levels=["low", "high", "xhigh"],
                 internet=False, parallel=1, escalate="", after_block="next", vision=False)
# Segundos simulados por ejecución según el nivel resuelto.
COST = {"low": 60.0, "high": 120.0, "xhigh": 240.0, "auto": 120.0}


class Clock:
    def __init__(self):
        self.now = 1_000_000.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += max(seconds, 1.0)


class Timer:
    """Vigilante simulado: el plazo lo comprueba el bucle con el reloj simulado."""

    def __init__(self, seconds, action):
        self.daemon = False

    def start(self):
        pass

    def cancel(self):
        pass


def simulated_office(clock, seen=None):
    """Office con un motor falso: DEV y FIX escriben la solución, QA aprueba solo si los oráculos de la tarea pasarían.

    En el plan exigente, la primera entrega es la ingenua y QA la rechaza: la corrección escribe la de referencia."""

    class Simulated(PlanOffice):
        def execute(self, snapshot):
            task = next(t for t in snapshot["tasks"] if t["id"] == snapshot["active"])
            effort = self.busy[snapshot["id"]]["decision"]["effort"]
            if seen is not None:
                seen.append(dict(project=snapshot["name"], id=task["id"], phase=task["phase"], effort=effort))
            clock.now += COST.get(effort, COST["auto"])
            work, head = Path(self.path(snapshot)), snapshot["head"]
            name = snapshot["name"]
            if task["phase"] in ("DEV", "FIX"):
                naive = name == cases.EXIGENTE.name and task["phase"] == "DEV"
                cases.solve(work, cases.NAIVE if naive else cases.REFERENCE[name])
                head = checkpoint(work, f"Implementa {task['id']}")
            verdict = "OK"
            if task["phase"] == "QA" and name == cases.EXIGENTE.name:
                verdict = "FAIL" if (work / "fechas.py").read_text() == cases.NAIVE["fechas.py"] else "OK"
            return dict(result=verdict, note="Falta el caso límite que enumeran los criterios." if verdict == "FAIL"
                        else "hecho", head=head, session=f"sim-{task['id']}-{task['phase']}", tokens_in=7, tokens_out=3)

    return Simulated


def simulate(out=print, seen=None, items=None):
    clock = Clock()
    office = simulated_office(clock, seen)

    def run(item, base):
        return execute(item, base, office_class=office, clock=clock, sleep=clock.sleep,
                       check=lambda conf: dict(ok=True, detail="ok"), timer=Timer)

    return conduct(dict(SIMULATED), run, items, out)


def table(runs):
    """Resumen provisional por escenario y variante: planes, peso correcto y tiempo activo totales."""
    lines = ["| Escenario | Variante | Planes | Peso correcto | Tiempo activo (s) |", "| --- | --- | --- | --- | --- |"]
    for scenario in SCENARIOS:
        for variant in VARIANTS:
            group = [r for r in runs if r.scenario == scenario and r.variant == variant]
            lines.append(f"| {scenario} | {variant} | {len(group)} | {sum(r.weight_correct for r in group)} | "
                         f"{sum(r.active for r in group):.0f} |")
    return "\n".join(lines)


def main(argv=None, out=print):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--simulate", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    if not args.simulate:
        out("Indica --simulate.")
        return 2
    try:
        runs = simulate(out=lambda *_: None)
    except Interrupted as e:
        out(f"Ensayo cerrado sin veredicto: {e}")
        return 1
    out("Ensayo simulado:\n\n" + table(runs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
