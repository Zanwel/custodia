#!/usr/bin/env python3
"""Ensayo real del razonamiento adaptativo de tres niveles (SPEC-018).

Ejecuta los mismos planes con Bajo fijo, Muy alto fijo y Adaptativo en copias independientes, con el Office real y la
política de producción, en tríos emparejados con el orden de las variantes rotado. Al final aplica la regla fijada en
el plan y escribe solo agregados.

    python3 tests/adaptive_trial.py --simulate          recorre el ensayo completo con un motor falso
    python3 tests/adaptive_trial.py --local             comprueba la entrada local sin ejecutar nada
    python3 tests/adaptive_trial.py --local --run       ejecuta el ensayo real (consume el motor más de un día)

Códigos: 0 si termina con veredictos, 1 si se cierra sin veredicto o se interrumpe, 2 por uso incorrecto.
"""

import argparse
import hashlib
import json
import statistics
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field, fields
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import review_cases as cases  # noqa: E402
from live_engine import Unavailable, available  # noqa: E402
from live_evidence import Evidence  # noqa: E402
from live_review import Interrupted, engine_probe, local_checks, local_environment  # noqa: E402
from review_trial import PlanOffice, run_plan, seed_plan, write_json  # noqa: E402

from core import reasoning, sandbox  # noqa: E402
from core.office import checkpoint  # noqa: E402

VARIANTS = ("bajo", "muy-alto", "adaptativo")
FIXED = ("bajo", "muy-alto")
# Escenario: (tipo de plan, plan). Sencillo ejercita los tres niveles por peso, auditoría la revisión final y exigente
# los rechazos que hacen subir el nivel.
SCENARIOS = {
    "sencillo": ("manual", cases.PLANS[False]),
    "auditoria": ("SDD", cases.PLANS[True]),
    "exigente": ("manual", cases.EXIGENTE),
}
REPS = 3
TURNS = 300
LIMIT = 2 * 60 * 60  # plazo de cada plan fijado en el plan de SPEC-018 (el banco de QA usa cuatro horas)
BUDGET_HOURS = 72
STATE_FILE = "ensayo-adaptativo.json"
CLOSED = ("terminó", "plazo", "bloqueo", "turnos")
DEGRADED = ("fallback", "limited", "unknown")
RAISES = ("failure", "failures", "rejection", "rejections")
RANK = {"low": 0, "high": 1, "xhigh": 2}
MARGIN = Fraction(1, 10)  # una mediana favorable es al menos un 10 % menor; una desfavorable, más de un 10 % mayor
MIN_TERMINATED = 2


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
    """Agregados de un plan terminado. Solo números y nombres: ni rutas, ni sesiones, ni recibos, ni código."""
    scenario: str
    variant: str
    rep: int
    closed: str  # terminó, plazo, bloqueo o turnos
    approved: tuple  # tareas aprobadas en plazo
    correct: tuple  # aprobadas en plazo que además superan el oráculo
    weight_approved: int
    weight_correct: int
    active: float  # segundos de ejecución
    executions: int
    generated: int = 0  # tokens generados según stats.evaluation
    requests: int = 0
    measured: int = 0  # peticiones con uso medido
    rejections: int = 0
    refocus: int = 0  # relevos de continuación enfocada
    degraded: int = 0  # decisiones con nivel degradado
    increases: int = 0  # subidas de nivel por fallos o rechazos (Adaptativo)
    levels: dict = field(default_factory=dict)  # coste por nivel solicitado
    wall: float = 0.0  # segundos de reloj del plan, para el presupuesto

    @property
    def covered(self):
        return self.requests > 0 and self.measured == self.requests

    @property
    def oracle_failures(self):
        return len(self.approved) - len(self.correct)

    @property
    def time_unit(self):
        """Tiempo activo por unidad de peso correcto, o None en un plan sin completar."""
        return Fraction(self.active).limit_denominator(1000) / self.weight_correct if self.weight_correct else None

    @property
    def tokens_unit(self):
        return Fraction(self.generated, self.weight_correct) if self.weight_correct and self.covered else None


def to_row(run):
    row = asdict(run)
    row.update(key=key(row), approved=list(run.approved), correct=list(run.correct))
    return row


LEVEL_FIELDS = ("turns", "active_ms", "generated", "requests", "rejections")


def from_row(row):
    """PlanRun desde una fila guardada. Ignora los campos desconocidos y rechaza los valores inválidos."""
    if not isinstance(row, dict):
        raise ValueError("fila no válida")
    data = {f.name: row[f.name] for f in fields(PlanRun) if f.name in row}
    ints = ("rep", "weight_approved", "weight_correct", "executions", "generated", "requests", "measured",
            "rejections", "refocus", "degraded", "increases")
    if (data.get("scenario") not in SCENARIOS or data.get("variant") not in VARIANTS or data.get("closed") not in CLOSED
            or any(type(data.get(name, 0)) is not int or data.get(name, 0) < 0 for name in ints)
            or not all(isinstance(data.get(name, 0.0), (int, float)) and data.get(name, 0.0) >= 0
                       for name in ("active", "wall"))
            or not isinstance(data.get("approved"), list) or not isinstance(data.get("correct"), list)):
        raise ValueError("fila no válida")
    steps = {step.id: step.weight for step in SCENARIOS[data["scenario"]][1].steps}
    if (not set(data["correct"]) <= set(data["approved"]) <= set(steps)
            or data["weight_approved"] != sum(steps[i] for i in data["approved"])
            or data["weight_correct"] != sum(steps[i] for i in data["correct"])
            or data.get("measured", 0) > data.get("requests", 0)):
        raise ValueError("fila no válida")
    levels = data.get("levels", {})
    if not isinstance(levels, dict) or any(
            name not in reasoning.EFFORT_KEYS or not isinstance(level, dict)
            or any(type(level.get(f)) is not int or level.get(f) < 0 for f in LEVEL_FIELDS)
            for name, level in levels.items()):
        raise ValueError("fila no válida")
    data["levels"] = {name: {f: level[f] for f in LEVEL_FIELDS} for name, level in levels.items()}
    data["approved"], data["correct"] = tuple(data["approved"]), tuple(data["correct"])
    return PlanRun(**data)


@contextmanager
def observed():
    """Envuelve `reasoning.decide` sin alterar su resultado y cuenta decisiones degradadas y subidas de nivel.

    Una subida es una decisión de una fase de trabajo, por fallos o rechazos, cuyo nivel supera al que corresponde
    al peso de la tarea sin ese historial."""
    counts = dict(degraded=0, increases=0)
    original = reasoning.decide

    def watch(conf, task, rejected=False):
        found = original(conf, task, rejected)
        if found.get("reason") in DEGRADED:
            counts["degraded"] += 1
        if (found.get("policy") == "adaptive" and task is not None and task.get("phase") != "QA"
                and found.get("reason") in RAISES):
            plain = original(conf, dict(task, adaptive={}), False)
            if RANK.get(found.get("effort"), -1) > RANK.get(plain.get("effort"), -1):
                counts["increases"] += 1
        return found

    reasoning.decide = watch
    try:
        yield counts
    finally:
        reasoning.decide = original


def plan_levels(conf, stats, executions):
    """Coste por nivel solicitado: el desglose de Adaptativo o, en una variante fija, todo en su nivel."""
    if conf["reasoning_policy"] == "adaptive":
        data = reasoning.effort_stats(stats.get("adaptive_effort")) or {}
        return {name: {f: row[f] for f in LEVEL_FIELDS} for name, row in data.items()}
    costs = stats.get("evaluation") or {}
    if not executions:
        return {}
    return {conf["reasoning_effort"]: dict(turns=executions, active_ms=costs.get("active_ms", 0),
                                           generated=costs.get("generated", 0), requests=costs.get("requests", 0),
                                           rejections=costs.get("rejections", 0))}


def execute(item, base, *, office_class=PlanOffice, clock=time.time, sleep=time.sleep, check=available,
            limit=LIMIT, timer=threading.Timer, turns=TURNS, observe=None):
    """Un plan de una variante en una copia independiente, con la política de producción sin sustituir.

    `observe(office)` recibe el Office al terminar el bucle, antes de borrar la copia."""
    kind, case = SCENARIOS[item["scenario"]]
    conf = variant_conf(base, item["variant"])
    ids = {step.id for step in case.steps}
    began = clock()
    with tempfile.TemporaryDirectory(prefix="custodia-adaptativo-") as name, observed() as counts:
        root = Path(name)
        office = office_class(root, root / ".state", conf)
        office.evidence = Evidence()
        _, work = seed_plan(office, root, kind, False, case=case)
        loop = run_plan(office, conf, ids, clock=clock, sleep=sleep, check=check, limit=limit, timer=timer,
                        turns=turns)
        passed = cases.plan_oracle(work, case=case)
        stats = json.loads(json.dumps(office.items[0].get("stats") or {}))
        if observe:
            observe(office)
    correct = tuple(i for i in loop.approved if passed.get(i))
    weights = {step.id: step.weight for step in case.steps}
    costs = stats.get("evaluation") or {}
    return PlanRun(item["scenario"], item["variant"], item["rep"], loop.closed, loop.approved, correct,
                   sum(weights[i] for i in loop.approved), sum(weights[i] for i in correct), loop.active,
                   len(loop.outs), generated=costs.get("generated", 0), requests=costs.get("requests", 0),
                   measured=costs.get("measured", 0), rejections=costs.get("rejections", 0),
                   refocus=costs.get("refocus", 0), degraded=counts["degraded"], increases=counts["increases"],
                   levels=plan_levels(conf, stats, len(loop.outs)), wall=max(0.0, clock() - began))


# --- Estado ----------------------------------------------------------------------------------------------------------

def fingerprint(base, items):
    """Huella de lo que se mide: código del ensayo y de sus piezas, configuración base y calendario."""
    digest = hashlib.sha256(json.dumps(dict(base=base, items=items, limit=LIMIT, turns=TURNS),
                                       sort_keys=True, ensure_ascii=False).encode())
    here = Path(__file__).resolve().parent
    for name in ("adaptive_trial.py", "review_cases.py", "review_trial.py", "live_review.py", "live_engine.py"):
        digest.update((here / name).read_bytes())
    return digest.hexdigest()


def load(path, stamp, items):
    """Filas guardadas válidas del mismo ensayo, o un estado nuevo. Un estado ajeno o dañado se conserva intacto."""
    if not path.exists():
        return dict(fingerprint=stamp, runs=[])
    try:
        saved = json.loads(path.read_text())
    except (OSError, ValueError, RecursionError):
        raise Interrupted("El estado del ensayo no se puede leer. Usa otro directorio temporal.") from None
    if not isinstance(saved, dict) or saved.get("fingerprint") != stamp:
        raise Interrupted("El estado del ensayo es de otra versión del código, de la configuración o del calendario. "
                          "Usa otro directorio temporal.")
    rows, known, seen = saved.get("runs"), {key(item) for item in items}, set()
    try:
        if not isinstance(rows, list):
            raise ValueError
        for row in rows:
            if from_row(row) and (row.get("key") not in known or row["key"] in seen or row["key"] != key(row)):
                raise ValueError
            seen.add(row["key"])
    except ValueError:
        raise Interrupted("El estado del ensayo está dañado. Usa otro directorio temporal.") from None
    return saved


def conduct(base, run, data, items=None, out=print, budget_hours=BUDGET_HOURS):
    """Recorre el calendario con `run(item, base)`, guarda cada plan terminado y devuelve todos en orden.

    Un plan interrumpido no se guarda y se repite al reanudar. El presupuesto cuenta el reloj de los planes guardados."""
    items = items or schedule()
    path = Path(data) / STATE_FILE
    state = load(path, fingerprint(base, items), items)
    done = {row["key"] for row in state["runs"]}
    for number, item in enumerate(items, 1):
        if key(item) in done:
            continue
        spent = sum(row.get("wall", 0) for row in state["runs"])
        if spent >= budget_hours * 3600:
            raise Interrupted(f"Se agotó el presupuesto de {budget_hours:g} horas. Se conserva lo medido "
                              f"({len(state['runs'])}/{len(items)}).")
        state["runs"].append(to_row(run(item, base)))
        write_json(path, state)
        out(f"[{number}/{len(items)}] {item['scenario']} {item['variant']} repetición {item['rep'] + 1}")
    order = {key(item): n for n, item in enumerate(items)}
    return [from_row(row) for row in sorted(state["runs"], key=lambda row: order[row["key"]])]


# --- Resumen y regla -------------------------------------------------------------------------------------------------

def median(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def group(runs, scenario, variant):
    return [r for r in runs if r.scenario == scenario and r.variant == variant]


def summarize(runs):
    """Por escenario y variante: medianas y rangos por unidad, peso correcto mediano y contadores."""
    found = {}
    for scenario in SCENARIOS:
        for variant in VARIANTS:
            rows = group(runs, scenario, variant)
            done = [r for r in rows if r.weight_correct]
            times = [r.time_unit for r in done]
            tokens = [r.tokens_unit for r in done] if done and all(r.covered for r in done) else []
            found[(scenario, variant)] = dict(
                terminated=len(rows), time_median=median(times), time_range=(min(times), max(times)) if times else None,
                tokens_median=median(tokens), tokens_range=(min(tokens), max(tokens)) if tokens else None,
                weight_median=median([r.weight_correct for r in rows]),
                approved_median=median([r.weight_approved for r in rows]),
                covered=sum(r.covered for r in rows), requests=sum(r.requests for r in rows),
                measured=sum(r.measured for r in rows), generated=sum(r.generated for r in rows),
                active=sum(r.active for r in rows),
                unfinished=len(rows) - len(done), unfinished_active=sum(r.active for r in rows if not r.weight_correct),
                oracle_failures=sum(r.oracle_failures for r in rows), rejections=sum(r.rejections for r in rows),
                refocus=sum(r.refocus for r in rows), degraded=sum(r.degraded for r in rows),
                increases=sum(r.increases for r in rows), closed={c: sum(r.closed == c for r in rows) for c in CLOSED})
    return found


def vote(adaptive, fixed):
    """+1 si Adaptativo gana el trío, -1 si lo pierde, 0 si es neutro."""
    if adaptive.weight_correct and fixed.weight_correct:
        a, f = adaptive.time_unit, fixed.time_unit
        return (a < f) - (a > f)
    return (bool(adaptive.weight_correct) and not fixed.weight_correct) - (bool(fixed.weight_correct)
                                                                          and not adaptive.weight_correct)


def compare(runs, fixed):
    """Adaptativo frente a una variante fija con la regla del plan: (resultado, causa, detalle por escenario)."""
    if fixed not in FIXED:
        raise ValueError(fixed)
    detail, short = {}, []
    for scenario in SCENARIOS:
        a_rows, f_rows = group(runs, scenario, "adaptativo"), group(runs, scenario, fixed)
        if min(len(a_rows), len(f_rows)) < MIN_TERMINATED:
            short.append(scenario)
        trios = []
        for rep in sorted({r.rep for r in a_rows} & {r.rep for r in f_rows}):
            a = next(r for r in a_rows if r.rep == rep)
            f = next(r for r in f_rows if r.rep == rep)
            trios.append((a, f, vote(a, f)))
        wins = sum(v > 0 for *_, v in trios)
        losses = sum(v < 0 for *_, v in trios)
        a_med = median([r.time_unit for r in a_rows if r.weight_correct])
        f_med = median([r.time_unit for r in f_rows if r.weight_correct])
        favorable = (a_med is not None and f_med is not None and a_med <= (1 - MARGIN) * f_med and wins >= 2)
        unfavorable = (a_med is not None and f_med is not None and a_med > (1 + MARGIN) * f_med and losses >= 2)
        a_weight, f_weight = median([r.weight_correct for r in a_rows]), median([r.weight_correct for r in f_rows])
        regression = []
        if a_weight is not None and f_weight is not None and a_weight < f_weight:
            regression.append("menor peso correcto mediano")
        if any(a.oracle_failures and not f.oracle_failures for a, f, _ in trios):
            regression.append("un oráculo falla en un trío que la variante fija superó")
        detail[scenario] = dict(wins=wins, losses=losses, neutral=len(trios) - wins - losses, adaptive=a_med,
                                fixed=f_med, favorable=favorable, unfavorable=unfavorable, regression=regression)
    degraded = sum(r.degraded for r in runs if r.variant in ("adaptativo", fixed))
    if short:
        return "sin veredicto", f"menos de {MIN_TERMINATED} ejecuciones terminadas por variante en " + \
            ", ".join(short), detail
    if degraded:
        return "sin veredicto", f"{degraded} decisiones con nivel degradado", detail
    vetoes = [f"{s}: {', '.join(d['regression'])}" for s, d in detail.items() if d["regression"]]
    if vetoes:
        return "veto", "regresión en " + "; ".join(vetoes), detail
    good = [s for s, d in detail.items() if d["favorable"]]
    bad = [s for s, d in detail.items() if d["unfavorable"]]
    if len(good) >= 2 and not bad:
        return "ventaja", "escenarios favorables: " + ", ".join(good), detail
    cause = f"{len(good)} escenarios favorables"
    if bad:
        cause += "; desfavorables: " + ", ".join(bad)
    return "sin ventaja", cause, detail


def number(value, digits=1):
    return "—" if value is None else f"{float(value):.{digits}f}"


def span(pair, digits=1):
    return "—" if pair is None else f"{float(pair[0]):.{digits}f}–{float(pair[1]):.{digits}f}"


def report(rows, simulated=False):
    """Texto de agregados para el registro de validación a partir de las filas guardadas.

    Reconstruye cada plan solo con los campos numéricos y los nombres conocidos: cualquier otro dato de una fila
    (rutas, sesiones, recibos o código) se descarta."""
    runs = [from_row(row) for row in rows]
    summary = summarize(runs)
    lines = [f"Ensayo del razonamiento adaptativo{' (simulado)' if simulated else ''}: {len(runs)} planes terminados.",
             "", "| Escenario | Variante | Planes | Peso correcto mediano | Tiempo por unidad (s) | Rango | "
             "Tokens por unidad | Sin completar | Fallos de oráculo | Rechazos | Subidas | Degradadas |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for (scenario, variant), data in summary.items():
        lines.append(f"| {scenario} | {variant} | {data['terminated']} | {number(data['weight_median'])} | "
                     f"{number(data['time_median'])} | {span(data['time_range'])} | {number(data['tokens_median'])} | "
                     f"{data['unfinished']} | {data['oracle_failures']} | {data['rejections']} | "
                     f"{data['increases'] if variant == 'adaptativo' else '—'} | {data['degraded']} |")
    lines += ["", "| Escenario | Variante | Peso aprobado mediano | Terminó | Plazo | Bloqueo | Turnos | Relevos | "
              "Tiempo activo total (s) | Sin completar: tiempo activo (s) | Tokens generados | "
              "Cobertura de tokens (planes, peticiones) |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for (scenario, variant), data in summary.items():
        closed = data["closed"]
        lines.append(f"| {scenario} | {variant} | {number(data['approved_median'])} | {closed['terminó']} | "
                     f"{closed['plazo']} | {closed['bloqueo']} | {closed['turnos']} | {data['refocus']} | "
                     f"{data['active']:.0f} | {data['unfinished_active']:.0f} | {data['generated']} | "
                     f"{data['covered']}/{data['terminated']}, {data['measured']}/{data['requests']} |")
    lines += ["", "Coste por nivel solicitado (turnos, segundos activos, tokens generados):", ""]
    for variant in VARIANTS:
        totals = {}
        for run in runs:
            if run.variant == variant:
                for level, row in run.levels.items():
                    acc = totals.setdefault(level, dict.fromkeys(LEVEL_FIELDS, 0))
                    for name in LEVEL_FIELDS:
                        acc[name] += row[name]
        parts = [f"{level} {row['turns']} turnos, {row['active_ms'] / 1000:.0f} s, {row['generated']} tokens"
                 for level, row in sorted(totals.items(), key=lambda kv: RANK.get(kv[0], 9))]
        lines.append(f"- {variant}: " + ("; ".join(parts) if parts else "sin datos"))
    lines.append("")
    for scenario in SCENARIOS:
        if summary[(scenario, "adaptativo")]["terminated"] and not summary[(scenario, "adaptativo")]["increases"]:
            lines.append(f"Límite: en {scenario}, el escenario no provocó subidas de nivel.")
    for fixed in FIXED:
        result, cause, detail = compare(runs, fixed)
        lines.append(f"Adaptativo frente a {fixed}: {result}. {cause}.")
        for scenario, data in detail.items():
            lines.append(f"- {scenario}: {data['wins']} tríos ganados, {data['losses']} perdidos, {data['neutral']} "
                         f"neutros; mediana {number(data['adaptive'])} s frente a {number(data['fixed'])} s.")
    lines += ["", "Los tokens por unidad se informan como contexto y no deciden. Solo se cuentan los planes terminados."]
    return "\n".join(lines)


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


def simulate(data, out=print, seen=None, items=None):
    clock = Clock()
    office = simulated_office(clock, seen)

    def run(item, base):
        return execute(item, base, office_class=office, clock=clock, sleep=clock.sleep,
                       check=lambda conf: dict(ok=True, detail="ok"), timer=Timer)

    return conduct(dict(SIMULATED), run, data, items, out)


# --- Entrada local ---------------------------------------------------------------------------------------------------

def reference_check(stop=None):
    """Los oráculos de cada escenario deben pasar con su solución de referencia, en Bubblewrap."""
    with tempfile.TemporaryDirectory(prefix="custodia-referencia-") as name:
        for scenario, (kind, case) in SCENARIOS.items():
            work = cases.solve(cases.plan_repo(Path(name) / scenario, kind, case=case), cases.REFERENCE[case.name])
            failed = [i for i, ok in cases.plan_oracle(work, case=case, stop=stop).items() if not ok]
            if failed:
                raise Interrupted(f"El oráculo de {scenario} falla con la solución de referencia: {', '.join(failed)}.")


def entry(conf, home, data, probe=None, references=reference_check):
    """Condiciones de la entrada local antes de reservar: las del banco de QA, Muy alto y los oráculos."""
    found = {}

    def keep(conf):
        state = (probe or engine_probe)(conf)
        found.update(state)
        return state

    local_checks(home, data, conf, keep)
    if "xhigh" not in (found.get("levels") or ()):
        raise Interrupted("Custodia no resuelve el nivel Muy alto del perfil para ese modelo y servidor.")
    references()


def run_local(env, budget_hours, out=print, run=None, reserve=None):
    """Ensayo real con la configuración de Custodia en el entorno temporal y la reserva del motor de SPEC-012."""
    from live_engine import reservation

    from core.common import settings
    base = dict(settings(), internet=False, parallel=1, escalate="")
    try:
        with (reserve or reservation)():
            return conduct(base, run or execute, env["CUSTODIA_DATA"], out=out, budget_hours=budget_hours)
    except Unavailable as exc:
        raise Interrupted(f"El motor no está libre y el ensayo se cierra sin veredicto: {exc} Se conserva lo "
                          "medido.") from None


def verdicts(runs):
    return [compare(runs, fixed)[0] for fixed in FIXED]


def main(argv=None, out=print, probe=None, run=None, references=reference_check, reserve=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--simulate", action="store_true")
    mode.add_argument("--local", action="store_true")
    parser.add_argument("--run", action="store_true", help="ejecuta el ensayo real (consume el motor más de un día)")
    parser.add_argument("--budget-hours", type=float, default=BUDGET_HOURS)
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    if args.simulate == args.local or (args.run and not args.local) or args.budget_hours <= 0:
        out("Indica exactamente una opción: --simulate o --local (--run solo con --local), y un presupuesto positivo.")
        return 2
    try:
        if args.simulate:
            with tempfile.TemporaryDirectory(prefix="custodia-ensayo-adaptativo-") as data:
                runs = simulate(data, out=lambda *_: None)
            out(report([to_row(r) for r in runs], simulated=True))
            return 1 if "sin veredicto" in verdicts(runs) else 0
        env = local_environment()
        try:
            conf = json.loads((env["CUSTODIA_DATA"] / "motor.json").read_text())
        except (OSError, ValueError, RecursionError):
            raise Interrupted("Falta el motor.json temporal del ensayo.") from None
        if not isinstance(conf, dict):
            raise Interrupted("motor.json no es un objeto.")
        entry(conf, env["HOME"], env["CUSTODIA_DATA"], probe, references)
        if not args.run:
            raise Interrupted("Condiciones del ensayo real correctas. No se ejecutó nada: el ensayo consume el motor "
                              "más de un día y exige --run (con la autorización del responsable).")
        from core.common import settings
        if settings().get("model") != conf.get("model"):
            raise Interrupted("El modelo de motor.json no coincide con el configurado en Custodia.")
        runs = run_local(env, args.budget_hours, out, run, reserve)
        out(report([to_row(r) for r in runs]))
        return 1 if "sin veredicto" in verdicts(runs) else 0
    except Interrupted as e:
        out(f"Ensayo cerrado sin veredicto: {e}")
        return 1


if __name__ == "__main__":
    sys.modules.setdefault("adaptive_trial", sys.modules[__name__])
    sys.exit(main())
