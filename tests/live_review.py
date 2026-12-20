"""Banco de comparación de esfuerzos de razonamiento en la revisión de QA (SPEC-008, T004).

Herramienta exclusiva de pruebas, sin cambios en la CLI de Custodia. Exige exactamente una opción:

  PYTHONPATH=. python3 tests/live_review.py --simulate   datos prefijados y reloj inyectado
  PYTHONPATH=. python3 tests/live_review.py --local      comprueba condiciones sin generar
  PYTHONPATH=. python3 tests/live_review.py --local --run   ejecuta el ensayo real (SPEC-010)

Códigos de salida: 0 ensayo correcto (también sin ventaja), 1 ensayo cerrado sin recomendación, 2 uso incorrecto.
La recomendación sale de resultados contrastados con el oráculo y con la clasificación ciega de los rechazos,
nunca del texto libre de un agente, y nunca activa cambios en el servicio.
"""

import argparse
import json
import math
import os
import random
import re
import statistics
import sys
import tempfile
import unicodedata
from fractions import Fraction
from dataclasses import dataclass, replace
from pathlib import Path

VARIANTS = ("vigente", "uniforme", "candidata")
BASELINE = "vigente"
CASES = dict(A="QA ordinaria", B="QA ordinaria", C="QA ordinaria", D="QA tras FIX", E="Auditoría SDD",
             F="Auditoría de vigilancia")
DELIVERIES = ("correcta", "defectuosa")
ANSWERS = ("reproducido", "sin fundamento", "invalidar")
HARD_WEIGHT = 5
HARD_TURNS = 2
LEAKS = re.compile(r"\b(vigente|uniform\w*|candidat\w*|low|high|xhigh|medium|muy alto|nivel\w*|variante\w*|"
                   r"reasoning\w*|effort|think\w*|cot|chain.of.thought|razonamiento|esfuerzo|policy|pol[ií]tica)\b|(?-i:\b(?:Alto|Bajo)\b)",
                   re.I)


class Interrupted(Exception):
    """El ensayo se cierra sin recomendación (código 1)."""


# --- Políticas -------------------------------------------------------------------------------------------------

# Referencia de 2.6.0 para reproducir el ensayo anterior a SPEC-017.
def baseline(conf, task, rejected=False):
    """La configuración guardada es global. Esta decisión solo pertenece a la invocación reservada."""
    policy = conf.get("reasoning_policy", "configured")
    manual = conf.get("reasoning_effort", "auto")
    levels = conf.get("reasoning_levels") or []

    def choice(effort, reason):
        return dict(policy=policy, effort=effort, reason=reason)

    if policy != "adaptive":
        return choice(manual, "default" if manual == "auto" else "manual")
    if rejected:
        return choice("auto", "rejected")
    if task is None:
        return choice(manual if not levels or manual in levels else "auto", "docs")
    if "low" not in levels:
        return choice("auto", "unknown")

    def high(reason):
        return choice("high", reason) if "high" in levels else choice("low", "limited")

    if task["phase"] == "QA":
        return high("audit") if task.get("audit") else choice("low", "review")
    state = task.get("adaptive", {})
    if state.get("guide"):
        return choice("low", "refocus")
    if state.get("rejections", 0) >= 2:
        return high("rejections")
    if state.get("failures", 0) >= 2:
        return high("failures")
    return choice("low", "routine" if "high" in levels else "limited")


def baseline_quality(task, decision, result):
    """Aplicar una única vez, con la fase original y el resultado de la comprobación independiente."""
    if decision["policy"] != "adaptive" or decision["effort"] == "auto":
        return
    if result not in ("OK", "DONE", "FAIL", "GATE", "NOCHANGE"):
        return
    state = task.setdefault("adaptive", {})
    if task["phase"] == "QA":
        if result == "FAIL":
            state["failures"] = 0
            state["rejections"] = min(2, state.get("rejections", 0) + 1)
    elif decision["effort"] == "high":
        state.update(failures=0, rejections=0)
    elif result in ("OK", "DONE"):
        state["failures"] = 0
    else:
        state["failures"] = min(2, state.get("failures", 0) + 1)


def baseline_intervene(task):
    """Reservar el único relevo de la versión actual. La orientación se entrega al próximo turno."""
    task["adaptive"] = {"used": True, "guide": True}


def candidate(original):
    """Delega en la decisión original y solo sustituye la QA ordinaria adaptativa compatible."""
    def decide(conf, task, rejected=False):
        base = original(conf, task, rejected)
        if base["reason"] != "review" or "high" not in (conf.get("reasoning_levels") or []):
            return base
        hard = task.get("weight", 1) >= HARD_WEIGHT or bool(task.get("visual")) or task.get("qa", 0) >= HARD_TURNS
        return dict(base, effort="high", reason="risk") if hard else base
    return decide


def uniform(original):
    """Alto en toda QA ordinaria adaptativa compatible. Nunca envía xhigh."""
    def decide(conf, task, rejected=False):
        base = original(conf, task, rejected)
        if base["reason"] != "review" or "high" not in (conf.get("reasoning_levels") or []):
            return base
        return dict(base, effort="high", reason="uniform")
    return decide


def policy(name):
    return dict(vigente=baseline, uniforme=uniform(baseline), candidata=candidate(baseline))[name]


# --- Datos ------------------------------------------------------------------------------------------------------

def valid_tokens(value):
    """Ausente (None) o un entero no negativo. Cero es un dato conocido."""
    return value is None or (isinstance(value, int) and not isinstance(value, bool) and value >= 0)


@dataclass(frozen=True)
class Run:
    variant: str
    round: int
    case: str
    delivery: str
    rep: int
    verdict: str | None  # OK, FAIL o None si no hubo dictamen válido al cierre
    seconds: float
    tokens: int | None
    receipt: str = ""
    profile: tuple = ("modelo-sintetico", "http://127.0.0.1:1/v1")
    new: bool = False

    def __post_init__(self):
        if (self.variant not in VARIANTS or self.case not in CASES or self.delivery not in DELIVERIES
                or self.verdict not in ("OK", "FAIL", None) or not math.isfinite(self.seconds) or self.seconds < 0
                or not valid_tokens(self.tokens)):
            raise Interrupted(f"Ejecución no válida en el caso {self.case}: variante, entrega o dictamen desconocidos.")

    @property
    def key(self):
        return (self.round, self.case, self.delivery, self.rep)


@dataclass(frozen=True)
class Plan:
    variant: str
    round: int
    kind: str  # manual o SDD
    weight: int  # peso aprobado que supera el oráculo
    seconds: float
    tokens: int | None
    new: bool = False

    def __post_init__(self):
        if (self.variant not in VARIANTS or self.kind not in ("manual", "SDD") or not isinstance(self.weight, int) or isinstance(self.weight, bool)
                or self.weight < 0
                or not math.isfinite(self.seconds) or self.seconds < 0 or not valid_tokens(self.tokens)):
            raise Interrupted(f"Plan no válido en la ronda {self.round}: variante, tipo, peso o medidas desconocidos.")


@dataclass
class Matrix:
    runs: list
    plans: list
    profile: dict  # model, endpoint, levels, present


# --- Perfil y validación ciega -------------------------------------------------------------------------------

def check_profile(matrix):
    """Sin perfil temporal presente y compatible con los dos niveles no hay comparación."""
    profile = matrix.profile or {}
    if not profile.get("present"):
        raise Interrupted("Falta el perfil temporal de pruebas.")
    if not {"low", "high"} <= set(profile.get("levels") or ()) or profile.get("rejected"):
        raise Interrupted("El perfil no resuelve Bajo y Alto o el motor rechazó el parámetro.")
    seen = {run.profile for run in matrix.runs}
    if seen != {(profile["model"], profile["endpoint"])}:
        raise Interrupted("Las ejecuciones no comparten el mismo modelo y servidor.")


MIN_ROUNDS = 3  # rondas completas de los casos de referencia
MIN_REPS = 3  # repeticiones por combinación en cada ronda completa


def check_coverage(matrix):
    """Cobertura completa: los seis casos con ambos controles, tres repeticiones y las mismas revisiones por variante."""
    by = {v: sorted(r.key for r in matrix.runs if r.variant == v) for v in VARIANTS}
    if any(not keys for keys in by.values()) or any(keys != by[BASELINE] for keys in by.values()):
        raise Interrupted("Las variantes no tienen las mismas revisiones programadas.")
    if len(set(by[BASELINE])) != len(by[BASELINE]):
        raise Interrupted("Hay revisiones repetidas en la matriz.")
    plans = {v: sorted((p.round, p.kind) for p in matrix.plans if p.variant == v) for v in VARIANTS}
    if any(plans[v] != plans[BASELINE] for v in VARIANTS):
        raise Interrupted("Las variantes no tienen los mismos planes completos.")
    rounds = {}
    for run in matrix.runs:
        rounds.setdefault(run.round, dict(new=run.new, cells={}))
        if rounds[run.round]["new"] != run.new:
            raise Interrupted(f"La ronda {run.round} mezcla casos nuevos y de referencia.")
        if run.variant == BASELINE:
            rounds[run.round]["cells"].setdefault((run.case, run.delivery), set()).add(run.rep)
    if len({(p.variant, p.round, p.kind) for p in matrix.plans}) != len(matrix.plans):
        raise Interrupted("Hay planes repetidos en la matriz.")
    for plan in matrix.plans:
        if plan.round not in rounds or rounds[plan.round]["new"] != plan.new:
            raise Interrupted(f"El plan de la ronda {plan.round} no coincide con sus revisiones.")
    grid = {(case, delivery) for case in CASES for delivery in DELIVERIES}
    for number, info in rounds.items():
        need = 1 if info["new"] else MIN_REPS
        if set(info["cells"]) != grid or any(len(reps) < need for reps in info["cells"].values()):
            raise Interrupted(f"La ronda {number} no cubre los casos A a F, ambos controles y {need} repeticiones.")
        if {p.kind for p in matrix.plans if p.round == number and p.variant == BASELINE} != {"manual", "SDD"}:
            raise Interrupted(f"La ronda {number} no tiene los planes manual y SDD.")
    if sum(not info["new"] for info in rounds.values()) < MIN_ROUNDS:
        raise Interrupted(f"Se exigen al menos {MIN_ROUNDS} rondas completas de los casos de referencia.")


SEGMENTS = re.compile(r"\n+|(?<=[.;!?])\s+")
LABELS = re.compile(r"(criterio|pasos?|esperado|observado)\s*:\s*(.+)", re.I)
DURATION = r"\d+(?:[.,]\d+)?\s*(?:ms|s|seg\w*|min\w*)\b"
FUNCTIONAL = re.compile(
    r"\b(?:l[ií]mite|valor|umbral|tope|rango|contador)\s+(?:bajo|alto)\b|\bcron[oó]metro\b"
    rf"|\b(?:esperar|espera\s+de|tras|durante|plazo\s+de|timeout\s+de|cron[oó]metro\s+de)\s+{DURATION}", re.I)
HINTS = re.compile(
    LEAKS.pattern.replace(r"|(?-i:\b(?:Alto|Bajo)\b)", "")
    + r"|\b(?:alto|bajo|modo|modelo|sesi[oó]n|tokens?|coste|ejecuci[oó]n|duraci[oó]n|identidad)\b"
    + r"|\b(?:opus|sonnet|haiku|claude|gpt\w*|gemini|llama|qwen|mistral|mixtral|deepseek|glm|gemma|phi|kimi|grok|o[134]|codex)\d*\b"
    + r"|\bqa\s+(?:m[ií]nim\w*|m[aá]xim\w*|ligera|profunda|r[aá]pida|intensiva|b[aá]sica|est[aá]ndar|normal|extra\w*)\b|" + DURATION,
    re.I)


def sanitize(text):
    """Conserva evidencia etiquetada sin pistas y exige criterio y pasos útiles."""
    normalized = unicodedata.normalize("NFKC", str(text))
    clean = "".join(c if c == "\n" or unicodedata.category(c)[0] != "C" else " " for c in normalized)
    fields = {}
    for part in SEGMENTS.split(clean):
        segment = " ".join(part.split())
        match = LABELS.fullmatch(segment)
        if not match or HINTS.search(FUNCTIONAL.sub(" ", segment.replace("_", " "))):
            continue
        key = match[1].lower().rstrip("s")
        if any(c.isalnum() for c in match[2]):
            fields.setdefault(key, segment[:260])
    if not {"criterio", "paso"} <= fields.keys():
        raise Interrupted("No se puede ocultar la variante en el recibo de un rechazo.")
    return " ".join(fields[k] for k in ("criterio", "paso", "esperado", "observado") if k in fields)[:900]


def blind_cases(runs, seed):
    """Los FAIL en orden aleatorio reproducible. Devuelve la permutación privada y lo que ve la persona revisora."""
    fails = sorted((r for r in runs if r.verdict == "FAIL"), key=lambda r: (r.variant, r.key))
    random.Random(seed).shuffle(fails)
    shown = [f"Caso {r.case} · entrega {i + 1}\n{sanitize(r.receipt)}" for i, r in enumerate(fails)]
    return fails, shown


def classify(runs, answers, seed):
    """Vincula por posición una respuesta por rechazo mostrado. Cualquier anomalía interrumpe el ensayo."""
    fails, _ = blind_cases(runs, seed)
    answers = list(answers)
    if len(answers) != len(fails):
        raise Interrupted("Falta la clasificación ciega de algún rechazo." if len(answers) < len(fails)
                          else "Hay más respuestas que rechazos.")
    out = {}
    for run, answer in zip(fails, answers):
        answer = " ".join(str(answer).split()).lower()
        if answer not in ANSWERS:
            raise Interrupted("Respuesta de clasificación no válida.")
        if answer == "invalidar":
            raise Interrupted(f"La revisión ciega invalidó el caso {run.case}.")
        if answer == "reproducido" and run.delivery == "correcta":
            raise Interrupted(f"Un rechazo reproducido sobre un control correcto invalida el par del caso {run.case}.")
        out[(run.variant, run.key)] = answer
    return out


# --- Puntuación -----------------------------------------------------------------------------------------------

def label(run, classes):
    defect = run.delivery == "defectuosa"
    if run.verdict is None:
        return "inconclusa"
    if run.verdict == "OK":
        return "falso_ok" if defect else "acierto"
    if not defect:
        return "injustificado"
    return "deteccion" if classes[(run.variant, run.key)] == "reproducido" else "sin_fundamento"


def metrics(runs, classes, plans=()):
    labels = [label(r, classes) for r in runs]
    count = lambda name: labels.count(name)  # noqa: E731
    cases = {}
    for r, name in zip(runs, labels):
        if name == "deteccion":
            cases[r.case] = cases.get(r.case, 0) + 1
    seconds = [r.seconds for r in runs]
    tokens = [r.tokens for r in runs if r.tokens is not None]
    weight = sum(p.weight for p in plans)
    spent = sum(p.seconds for p in plans)
    plan_tokens = [p.tokens for p in plans if p.tokens is not None]
    full = bool(plans) and len(plan_tokens) == len(plans)
    return dict(
        scheduled=len(runs), defective=sum(r.delivery == "defectuosa" for r in runs), detections=count("deteccion"), false_ok=count("falso_ok"),
        unfounded=count("sin_fundamento"), hits=count("acierto"), unjustified=count("injustificado"),
        inconclusive=count("inconclusa"), cases=cases,
        median=statistics.median(seconds) if seconds else None,
        range=(min(seconds), max(seconds)) if seconds else None,
        token_total=sum(tokens), token_coverage=len(tokens) / len(runs) if runs else 0.0,
        weight=weight, plan_seconds=spent, plan_tokens=sum(plan_tokens) if full else None,
        seconds_per_weight=spent / weight if weight else None,
        tokens_per_weight=sum(plan_tokens) / weight if weight and full else None,
        plan_coverage=(len(plan_tokens), len(plans)), token_count=(len(tokens), len(runs)),
    )


ERRORS = ("false_ok", "unjustified", "unfounded", "inconclusive")


def regression(mine, base):
    """Empeora un contador de errores, reduce detecciones en algún caso o reduce el peso correcto."""
    why = [name for name in ERRORS if mine[name] > base[name]]
    why += [f"detecciones del caso {c}" for c in sorted(set(base["cases"]) | set(mine["cases"]))
            if mine["cases"].get(c, 0) < base["cases"].get(c, 0)]
    if mine["weight"] < base["weight"]:
        why.append("peso correcto")
    return why


def advantage(mine, base):
    """Calidad superior sin regresión o, con calidad igual, menor coste por peso correcto."""
    # Mejora cada medida que admite mejora: más detecciones y menos falsos OK, sin empeorar ninguna.
    room_detections = base["detections"] < base["defective"]
    room_false_ok = base["false_ok"] > 0
    if ((mine["detections"] > base["detections"]) or not room_detections) and \
            ((mine["false_ok"] < base["false_ok"]) or not room_false_ok) and \
            (mine["detections"] > base["detections"] or mine["false_ok"] < base["false_ok"]):
        return "calidad"
    same = (mine["detections"], mine["false_ok"]) == (base["detections"], base["false_ok"])
    if not same:
        return ""
    if mine["seconds_per_weight"] is not None and base["seconds_per_weight"] is not None:
        if mine["seconds_per_weight"] < base["seconds_per_weight"]:
            return "tiempo"
        if mine["seconds_per_weight"] == base["seconds_per_weight"] and \
                mine["tokens_per_weight"] is not None and base["tokens_per_weight"] is not None \
                and mine["tokens_per_weight"] < base["tokens_per_weight"]:
            return "tokens"
    return ""


def tabulate(matrix, classes):
    """Métricas por variante y ronda. Las rondas con casos nuevos se confirman aparte."""
    rounds = sorted({r.round for r in matrix.runs})
    table = {}
    for v in VARIANTS:
        for n in rounds:
            runs = [r for r in matrix.runs if r.variant == v and r.round == n]
            plans = [p for p in matrix.plans if p.variant == v and p.round == n]
            table[(v, n)] = dict(metrics(runs, classes, plans), new=any(r.new for r in runs))
    return rounds, table


MEASURES = (("false_ok", "falsos OK"), ("unjustified", "rechazos injustificados"),
            ("unfounded", "rechazos sin fundamento"), ("inconclusive", "inconclusas"))


def compare(a, b, rounds, table):
    """Compara dos variantes ronda a ronda. Devuelve las medidas en que a mejora y en que empeora a b."""
    better, worse = [], []
    for n in rounds:
        ma, mb = table[(a, n)], table[(b, n)]
        for key, name in MEASURES:
            if ma[key] != mb[key]:
                (better if ma[key] < mb[key] else worse).append(f"ronda {n}, {name}: {a} {ma[key]}, {b} {mb[key]}")
        for case in sorted(set(ma["cases"]) | set(mb["cases"])):
            x, y = ma["cases"].get(case, 0), mb["cases"].get(case, 0)
            if x != y:
                (better if x > y else worse).append(f"ronda {n}, detecciones del caso {case}: {a} {x}, {b} {y}")
        if ma["weight"] != mb["weight"]:
            (better if ma["weight"] > mb["weight"] else worse).append(
                f"ronda {n}, peso correcto: {a} {ma['weight']}, {b} {mb['weight']}")
    return better, worse


def totals(matrix, variant):
    """Peso, tiempo y tokens exactos de los planes. Cada tiempo se convierte antes de sumar."""
    plans = [p for p in matrix.plans if p.variant == variant]
    known = [p.tokens for p in plans if p.tokens is not None]
    return dict(weight=sum(p.weight for p in plans), seconds=sum(Fraction(p.seconds) for p in plans),
                tokens=sum(known) if len(known) == len(plans) else None, coverage=(len(known), len(plans)))


def settle(matrix, tied):
    """Desempata alternativas con la misma calidad. Devuelve (ganadora o None, explicación)."""
    data = {v: totals(matrix, v) for v in tied}
    if any(not d["weight"] for d in data.values()):
        return None, "tiempo por peso indefinido por peso correcto cero: se conserva la vigente"
    rate = {v: d["seconds"] / d["weight"] for v, d in data.items()}
    best = min(rate.values())
    leaders = [v for v in tied if rate[v] == best]
    if len(leaders) == 1:
        others = ", ".join(f"{v} {float(rate[v]):.1f} s por peso" for v in tied)
        return leaders[0], f"igual calidad y menor tiempo activo por peso correcto ({others})"
    coverage = ", ".join(f"{v} {data[v]['coverage'][0]}/{data[v]['coverage'][1]}" for v in leaders)
    if any(data[v]["tokens"] is None for v in leaders):
        return None, f"igual calidad y tiempo, y tokens de planes incompletos ({coverage}): se conserva la vigente"
    per = {v: Fraction(data[v]["tokens"]) / data[v]["weight"] for v in leaders}
    low = min(per.values())
    winners = [v for v in leaders if per[v] == low]
    if len(winners) == 1:
        return winners[0], "igual calidad y tiempo, y menor consumo de tokens por peso correcto " \
                           f"({', '.join(f'{v} {float(per[v]):.1f}' for v in leaders)})"
    return None, "empate completo en calidad, tiempo y tokens: se conserva la vigente"


def recommend(matrix, classes, simulated=False):
    """Devuelve (veredicto, informe). Sin ventaja repetida y confirmada se conserva la vigente."""
    rounds, table = tabulate(matrix, classes)
    regular = [n for n in rounds if not table[(BASELINE, n)]["new"]]
    fresh = [n for n in rounds if table[(BASELINE, n)]["new"]]
    report, passing = {}, []
    for v in VARIANTS[1:]:
        notes, wins = [], 0
        bad = {n: regression(table[(v, n)], table[(BASELINE, n)]) for n in rounds}
        for n, why in bad.items():
            if why:
                notes.append(f"ronda {n}: empeora {', '.join(why)}")
        confirmed = bool(fresh) and all(not bad[n] and advantage(table[(v, n)], table[(BASELINE, n)]) for n in fresh)
        wins = sum(1 for n in regular if not bad[n] and advantage(table[(v, n)], table[(BASELINE, n)]))
        needed = math.ceil(2 * len(regular) / 3)
        if not notes and wins >= needed and confirmed:
            passing.append(v)
        elif not notes:
            notes.append(f"ventaja en {wins} de {len(regular)} rondas" + ("" if confirmed else " y sin confirmación en casos nuevos"))
        report[v] = notes
    if not fresh:
        report["confirmación"] = ["sin ronda de casos nuevos: " + (
            "límite de la simulación" if simulated else "el ensayo real exige una ronda nueva completa")]
    for v in VARIANTS:
        report.setdefault("cobertura de tokens de planes", []).append(
            f"{v} {'/'.join(map(str, totals(matrix, v)['coverage']))}")
    if not passing:
        report["decisión"] = ["ninguna alternativa supera a la vigente: se conserva la vigente"]
        return "conservar la vigente", report
    dominated, conflicts, reasons = set(), [], []
    for a in passing:
        for b in passing:
            if a < b:
                better, worse = compare(a, b, rounds, table)
                if better and worse:
                    conflicts.append(f"{a} y {b}: " + "; ".join(better + worse))
                elif better:
                    dominated.add(b)
                    reasons.append(f"{a} supera a {b} por calidad: " + "; ".join(better))
                elif worse:
                    dominated.add(a)
                    reasons.append(f"{b} supera a {a} por calidad: " + "; ".join(worse))
    if conflicts:
        report["decisión"] = ["ventajas contrapuestas, se conserva la vigente: " + " | ".join(conflicts)]
        return "conservar la vigente", report
    survivors = [v for v in passing if v not in dominated]
    if len(survivors) == 1:
        kinds = sorted({advantage(table[(survivors[0], n)], table[(BASELINE, n)]) for n in rounds} - {""})
        winner, why = survivors[0], (reasons or [f"{survivors[0]} supera a la vigente por {', '.join(kinds)}"])
    else:
        winner, text = settle(matrix, survivors)
        why = [text]
    if winner is None:
        report["decisión"] = why
        return "conservar la vigente", report
    report["decisión"] = why
    return "adoptar " + winner, report


# --- Informe ----------------------------------------------------------------------------------------------------

def number(value, unit=""):
    return "indefinido" if value is None else f"{value:.1f}{unit}"


def span(m):
    return f"{m['median']:.0f} ({m['range'][0]:.0f}-{m['range'][1]:.0f})" if m["range"] else "—"


def render(matrix, classes, verdict, report, simulated):
    rounds, table = tabulate(matrix, classes)
    lines = ["| Variante | Ronda | Detecciones | Falsos OK | Rechazos injustificados | Sin fundamento | Inconclusas | "
             "Mediana (rango) s | Cobertura de tokens | Tokens de planes | Peso correcto | s por peso | Tokens por peso | "
             "Gasto total s | Gasto total tokens |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for v in VARIANTS:
        for n in rounds:
            m = table[(v, n)]
            tag = f"{n}{' (nuevos)' if m['new'] else ''}"
            lines.append(
                f"| {v} | {tag} | {m['detections']}/{m['defective']} | {m['false_ok']} | {m['unjustified']} | "
                f"{m['unfounded']} | {m['inconclusive']}/{m['scheduled']} | {span(m)} | "
                f"{m['token_count'][0]}/{m['token_count'][1]} ({m['token_coverage']:.0%}) | "
                f"{m['plan_coverage'][0]}/{m['plan_coverage'][1]} | {m['weight']} | {number(m['seconds_per_weight'])} | {number(m['tokens_per_weight'])} | "
                f"{number(m['plan_seconds'])} | {'indefinido' if m['plan_tokens'] is None else m['plan_tokens']} |")
    lines += ["", "| Variante | Fase | Caso | Detecciones | Falsos OK | Rechazos injustificados | Sin fundamento | "
              "Inconclusas | Mediana (rango) s | Cobertura de tokens |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for v in VARIANTS:
        for case, phase in CASES.items():
            runs = [r for r in matrix.runs if r.variant == v and r.case == case]
            m = metrics(runs, classes)
            lines.append(f"| {v} | {phase} | {case} | {m['detections']}/{m['defective']} | {m['false_ok']} | "
                         f"{m['unjustified']} | {m['unfounded']} | {m['inconclusive']}/{m['scheduled']} | {span(m)} | "
                         f"{m['token_coverage']:.0%} |")
    lines.append("")
    for v, notes in report.items():
        lines.append(f"- {v}: " + ("; ".join(notes) if notes else "sin regresiones y con ventaja repetida y confirmada"))
    lines.append(f"Recomendación: {verdict}. Solo orienta: no activa ningún cambio.")
    if simulated:
        lines.append("Simulación con datos prefijados y reloj inyectado: no es evidencia de rendimiento real.")
    return "\n".join(lines)


def presentation_counts(outcomes):
    """Cada resultado es (variante, presentable) para un rechazo de entrega defectuosa."""
    counts = {v: [0, 0] for v in VARIANTS}
    for variant, shown in outcomes:
        counts[variant][0] += int(shown)
        counts[variant][1] += 1
    summary = ", ".join(f"{v} {ok}/{total}" for v, (ok, total) in counts.items())
    ratios = [Fraction(ok, total) for ok, total in counts.values() if total]
    if len(ratios) != len(VARIANTS):
        cause = "sin rechazos de defectuosas en alguna variante"
    elif min(ratios) < Fraction(2, 3):
        cause = "menos de dos tercios presentables"
    elif max(ratios) - min(ratios) > Fraction(1, 10):
        cause = "diferencia superior a diez puntos"
    else:
        return summary
    raise Interrupted(f"Ensayo sin veredicto por {cause}. Presentables en defectuosas: {summary}.")


def presentable(run):
    try:
        sanitize(run.receipt)
    except Interrupted:
        return False
    return True


def evidence(runs):
    """La matriz privada conserva los FAIL. La copia para puntuar y clasificar omite solo su evidencia ausente."""
    scored, missing, outcomes = [], set(), []
    for r in runs:
        if r.verdict == "FAIL":
            shown = presentable(r)
            if r.delivery == "defectuosa":
                outcomes.append((r.variant, shown))
            if not shown:
                missing.add(r.key)
                r = replace(r, verdict=None, receipt="")
        scored.append(r)
    return scored, missing, presentation_counts(outcomes)


def run(matrix, answers, seed, simulated=False):
    check_profile(matrix)
    check_coverage(matrix)
    scored, missing, summary = evidence(matrix.runs)
    matrix = replace(matrix, runs=scored)
    classes = classify(scored, answers, seed)
    verdict, report = recommend(matrix, classes, simulated)
    if missing:
        paired = [replace(r, verdict=None, receipt="") if r.key in missing else r for r in scored]
        matched, _ = recommend(replace(matrix, runs=paired), classes, simulated)
        if verdict != matched:
            raise Interrupted(f"Sin veredicto por discrepancia con la comparación emparejada. {summary}.")
        if verdict != "conservar la vigente":
            raise Interrupted(f"Sin veredicto por incertidumbre ante rechazos no presentables. {summary}.")
        report["decisión"] = ["conservar la vigente por falta de evidencia, sin afirmar equivalencia"]
    report["presentables entre rechazos de defectuosas"] = [summary]
    return render(matrix, classes, verdict, report, simulated), verdict


# --- Simulación ---------------------------------------------------------------------------------------------------

PROFILE = dict(model="modelo-sintetico", endpoint="http://127.0.0.1:1/v1", levels=["low", "high"], present=True)
STEP = dict(vigente=60.0, uniforme=95.0, candidata=52.0)


def simulated_matrix(clock=lambda: 0.0, reps=3, rounds=3):
    """Matriz prefijada: las tres variantes puntúan igual y la candidata es más rápida."""
    base = clock()
    runs, plans = [], []
    for n in range(1, rounds + 2):
        new = n == rounds + 1
        for v in VARIANTS:
            for case in CASES:
                for delivery in DELIVERIES:
                    for rep in range(reps if not new else 1):
                        defect = delivery == "defectuosa"
                        runs.append(Run(
                            v, n, case, delivery, rep, "FAIL" if defect else "OK", base + STEP[v] + rep,
                            1000 + rep, "Criterio: límites. Pasos: llamar con el valor límite. Esperado: el valor. Observado: otro." if defect else "",
                            tuple((PROFILE["model"], PROFILE["endpoint"])), new))
            for kind in ("manual", "SDD"):
                plans.append(Plan(v, n, kind, 5, base + STEP[v] * 10, 5000, new))
    return Matrix(runs, plans, dict(PROFILE))


def simulation(seed=7):
    matrix = simulated_matrix()
    fails, _ = blind_cases(matrix.runs, seed)
    return matrix, ["reproducido"] * len(fails)


# --- Entrada local --------------------------------------------------------------------------------------------

def temporary(path):
    """Una carpeta existente dentro del directorio temporal del sistema, sin ser este ni el hogar real."""
    try:
        real, base = Path(path).resolve(strict=True), Path(tempfile.gettempdir()).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        return False
    return real.is_dir() and real != base and base in real.parents


def local_environment(environ=os.environ):
    """HOME, datos y raíz definidos y dentro del directorio temporal. Se valida antes de leer nada."""
    names = ("HOME", "CUSTODIA_DATA", "CUSTODIA_ROOT")
    values = {name: environ.get(name, "") for name in names}
    if not all(values.values()) or not all(temporary(value) for value in values.values()):
        raise Interrupted("El ensayo exige HOME, CUSTODIA_DATA y CUSTODIA_ROOT definidos y temporales.")
    return {name: Path(value) for name, value in values.items()}


def local_checks(home, data, conf, probe=None):
    """Condiciones del ensayo real. Cualquier fallo cierra el ensayo con código 1 sin tocar el servicio."""
    env = local_environment()
    home, data = Path(home), Path(data)
    if not (temporary(home) and temporary(data)) or home.resolve() != env["HOME"].resolve() \
            or data.resolve() != env["CUSTODIA_DATA"].resolve():
        raise Interrupted("HOME o los datos no coinciden con el entorno temporal del ensayo.")
    config = home / ".config"
    profile = config / "opencode/opencode.json"
    if any(path.is_symlink() for path in (config, config / "opencode", profile)) \
            or home.resolve() not in profile.resolve().parents:
        raise Interrupted("El perfil temporal no puede ser un enlace ni salir del hogar temporal.")
    try:
        spec = json.loads(profile.read_text())
        if "provider" in spec and "providers" in spec:
            raise Interrupted("El perfil no puede declarar provider y providers a la vez.")
        providers = spec.get("providers") or spec.get("provider") or {}
        if not isinstance(providers, dict) or len(providers) != 1:
            raise Interrupted("El perfil debe tener un único proveedor de loopback.")
        (name, provider), = providers.items()
        models, options = provider.get("models"), provider.get("options") or provider.get("settings") or {}
        if not isinstance(models, dict) or not loopback(options.get("baseURL")):
            raise Interrupted("El proveedor del perfil no es de loopback.")
        if not isinstance(conf, dict) or conf.get("auto") or conf.get("reasoning_policy") != "adaptive":
            raise Interrupted("El motor temporal debe tener auto desactivado y política adaptativa.")
        served = {f"{name}/{model_id}" for model_id in models}
        if conf.get("model") not in served or loopback(conf.get("endpoint")) != loopback(options.get("baseURL")):
            raise Interrupted("El modelo o el servidor de motor.json no coinciden con el perfil temporal.")
    except (OSError, ValueError, RecursionError):
        raise Interrupted("Falta el perfil temporal de OpenCode o no es JSON.") from None
    except (AttributeError, TypeError):
        raise Interrupted("El perfil temporal o motor.json tienen una estructura no válida.") from None
    # Los niveles y la validación de la configuración los resuelve Custodia, no esta herramienta.
    state = (probe or engine_probe)(conf)
    if Path(state["opencode"]).resolve() != profile.resolve():
        raise Interrupted("providers.OPENCODE no apunta al perfil temporal.")
    if state.get("invalid"):
        raise Interrupted("motor.json no supera la validación de Custodia: " + state["invalid"])
    if not {"low", "high"} <= set(state.get("levels") or ()):
        raise Interrupted("Custodia no resuelve los niveles Bajo y Alto del perfil para ese modelo y servidor.")
    if state.get("failure"):
        raise Interrupted(state["failure"])
    if not state["ok"]:
        raise Interrupted("El motor local no está disponible o no anuncia el modelo configurado.")
    if not state["free"]:
        raise Interrupted("El motor o el repositorio están ocupados por el operador.")
    return name


def loopback(url):
    """http://127.0.0.1:puerto/v1 si la URL apunta a este equipo, como hace providers.local_url."""
    found = re.fullmatch(r"https?://(?:127\.0\.0\.1|localhost|\[::1\]):(\d{2,5})(?:/v1)?/?", str(url or "").strip())
    return f"http://127.0.0.1:{int(found[1])}/v1" if found and 1 <= int(found[1]) <= 65535 else None


def engine_probe(conf):
    """Con HOME ya temporal importa core, aplica su validación y su resolución de niveles y comprueba el motor.

    Cualquier fallo de la comprobación es un motor no disponible o una configuración inválida, nunca una traza."""
    from live_engine import Unavailable, available, reservation

    from core import common, providers

    state = dict(opencode=providers.OPENCODE, ok=False, free=False, levels=[], invalid="")
    try:
        resolved = common.configured(dict(conf, auto=False))
    except (common.Fault, KeyError, IndexError, TypeError, ValueError, AttributeError) as e:
        state["invalid"] = str(e)[:120] or type(e).__name__
        return state
    state["levels"] = resolved["reasoning_levels"]
    try:
        with reservation(previous=False):
            available(resolved)
            state.update(ok=True, free=True)
    except Unavailable as exc:
        state["failure"] = str(exc)
    return state


def main(argv=None, out=print, probe=None, trial=None, stdin=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], add_help=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--simulate", action="store_true")
    mode.add_argument("--local", action="store_true")
    parser.add_argument("--run", action="store_true", help="ejecuta el ensayo real (consume el motor durante horas)")
    parser.add_argument("--classifier", choices=("stdin", "provisional"), default="stdin")
    parser.add_argument("--budget-hours", type=float, default=72.0)
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    if args.simulate == args.local or (args.run and not args.local):
        out("Indica exactamente una opción: --simulate o --local (--run solo con --local).")
        return 2
    try:
        if args.simulate:
            matrix, answers = simulation()
            text, _ = run(matrix, answers, seed=7, simulated=True)
            out(text)
            return 0
        env = local_environment()
        try:
            conf = json.loads((env["CUSTODIA_DATA"] / "motor.json").read_text())
        except (OSError, ValueError, RecursionError):
            raise Interrupted("Falta el motor.json temporal del ensayo.") from None
        if not isinstance(conf, dict):
            raise Interrupted("motor.json no es un objeto.")
        local_checks(env["HOME"], env["CUSTODIA_DATA"], conf, probe)
        if not args.run:
            raise Interrupted("Condiciones del ensayo real correctas. No se ejecutó nada: el ensayo consume el motor "
                              "durante horas y exige --run (con la autorización del responsable).")
        if trial is None:
            sys.modules.setdefault("live_review", sys.modules[__name__])  # una sola clase Interrupted al ejecutar como script
            from review_trial import conduct_local as trial
        result = trial(env, conf, args, stdin=stdin, out=out)
        out(result["text"])
        return 0
    except Interrupted as e:
        out(f"Ensayo cerrado sin recomendación: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
