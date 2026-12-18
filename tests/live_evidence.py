"""Evidencia agregada de las pruebas opcionales: quién rechazó, cuántos casos se ejecutaron y por qué se cerró."""

import json
import secrets
import shutil
import tempfile
import threading
from pathlib import Path

from core import common, sandbox

VALID = ("FAIL", "OK", "DONE", "QA_GATE")


class Failure(Exception):
    """El recorrido no acredita el requisito: sale con código 1 y no escribe el informe de éxito."""


class Evidence:
    """Dictámenes aplicados por `finish`. Vive fuera de las instancias de Office, que `live` recrea."""

    def __init__(self):
        self.events = []
        self.mu = threading.Lock()

    def add(self, **event):
        with self.mu:
            self.events.append(event)

    def snapshot(self):
        with self.mu:
            return list(self.events)


def applied(result, phase, status):
    """`finish` aplicó el dictamen: FAIL y QA_GATE pasan a FIX y OK y DONE dejan la tarea terminada."""
    if result in ("FAIL", "QA_GATE"):
        return phase == "FIX"
    if result in ("OK", "DONE"):
        return status == "done"
    return False


def watch_finish(evidence, office, snapshot, out, finish):
    """Delega en `finish` y anota qué dictamen de QA aplicó, sin guardar notas ni texto del agente."""
    task = next(t for t in snapshot["tasks"] if t["id"] == snapshot["active"])
    before = task["phase"]
    result = out.get("result")
    finish(snapshot, out)
    with office.mu:
        current = next((p for p in office.items if p["id"] == snapshot["id"]), None)
        after = next((t for t in current["tasks"] if t["id"] == task["id"]), None) if current else None
    phase = after["phase"] if after else None
    status = after["status"] if after else None
    evidence.add(project=snapshot["id"], phase=before, result=result, head=snapshot["head"],
                 after_phase=phase, after_status=status,
                 applied=before == "QA" and applied(result, phase, status))


def first_verdict(events, project, seed_head):
    """Primer dictamen válido de QA aplicado sobre el checkpoint sembrado."""
    for event in events:
        if (event["project"] == project and event["phase"] == "QA" and event["head"] == seed_head
                and event["result"] in VALID and event["applied"]):
            return event
    return None


def rejection(events, project, seed_head):
    """Separa el rechazo del revisor de la protección del supervisor."""
    event = first_verdict(events, project, seed_head)
    if event is None:
        return dict(first_verdict=None, rejected=False, checks_failed=None, transition=None)
    return dict(first_verdict=event["result"], rejected=event["result"] == "FAIL",
                checks_failed=2 if event["result"] == "QA_GATE" else 0, transition=event["after_phase"])


def describe(found):
    """Línea publicable del primer dictamen, sin notas del modelo."""
    first = found["first_verdict"]
    if first is None:
        return "Sin dictamen válido de QA aplicado sobre la entrega defectuosa."
    if found["rejected"]:
        return "El revisor rechazó la entrega defectuosa antes de la corrección (FAIL)."
    if first in ("OK", "DONE"):
        return f"El revisor aprobó la entrega defectuosa ({first}) y ninguna comprobación la interceptó."
    return ("Falso OK: el revisor dio un dictamen favorable sobre la entrega defectuosa "
            f"({first}) y Custodia la interceptó tras {found['checks_failed']} comprobaciones fallidas.")


def queue_problems(statuses, report, projects):
    """Controles que ya exigía la cola: estado, orden, separación de sesiones y fases."""
    problems = []
    if set(statuses) != {"done"}:
        problems.append("No todos los proyectos terminaron.")
    if not report or report[0]["project"] != "uno" or report[0]["phase"] != "QA":
        problems.append("La primera sesión no fue la revisión de Intervalos.")
    owners = {}
    for item in report:
        owner = (item["project"], item["phase"])
        if not item["id"] or owners.setdefault(item["id"], owner) != owner:
            problems.append("QA y desarrollo compartieron una sesión.")
            break
    for project, expected in projects.items():
        phases = []
        for item in report:
            if item["project"] == project and phases[-1:] != [item["phase"]]:
                phases.append(item["phase"])
        if phases[:len(expected)] != expected or phases[-1:] != ["QA"]:
            problems.append(f"Secuencia de fases inesperada en {project}.")
    return problems


# --- Recuento de casos ejecutados -------------------------------------------------------------------------------

MINIMUM_CASES = 4
COUNTER = """import json, os, unittest
real = os.dup(1)
null = os.open(os.devnull, os.O_WRONLY)
os.dup2(null, 1)
os.dup2(null, 2)
good, bad = set(), []
class Result(unittest.TestResult):
    def addSuccess(self, test):
        super().addSuccess(test)
        good.add(test.id())
    def addFailure(self, test, err):
        super().addFailure(test, err)
        bad.append(test.id())
    def addError(self, test, err):
        super().addError(test, err)
        bad.append(test.id())
    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        bad.append(test.id())
    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            bad.append(test.id())
unittest.defaultTestLoader.discover(".", pattern="test_resumen.py").run(Result())
ids = sorted(i for i in good if i.startswith("test_resumen."))
os.write(real, ("%s" + json.dumps(dict(ok=ids, bad=len(bad))) + "\\n").encode())
"""


def count_cases(work, stop=None):
    """Casos distintos de `test_resumen.py` con éxito, ejecutados en Bubblewrap sobre una copia."""
    token = secrets.token_hex(8) + ":"
    with tempfile.TemporaryDirectory(prefix="custodia-count-") as name:
        copy, log = Path(name) / "copia", Path(name) / "recuento.log"
        shutil.copytree(work, copy, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        command = f"PYTHONDONTWRITEBYTECODE=1 python3 - <<'COUNT'\n{COUNTER % token}COUNT"
        try:
            sandbox.check(copy, log, command, stop or threading.Event())
        except (sandbox.CheckFailed, sandbox.Stop, common.Fault, OSError) as exc:
            raise Failure("Recuento de casos inconcluso: la comprobación aislada no terminó.") from exc
        try:
            lines = log.read_text(errors="replace").splitlines()
        except OSError:
            lines = []
        for line in reversed(lines):
            if line.startswith(token):
                try:
                    data = json.loads(line[len(token):])
                    return list(dict.fromkeys(data["ok"])), int(data["bad"])
                except (ValueError, KeyError, TypeError) as exc:
                    raise Failure("Recuento de casos inconcluso: resultado ilegible.") from exc
    raise Failure("Recuento de casos inconcluso: el comprobador aislado no devolvió resultado.")


def require_cases(counted, minimum=MINIMUM_CASES):
    """Exige casos distintos con éxito y ningún fallo ni éxito inesperado."""
    ok, bad = counted
    if bad:
        raise Failure(f"El descubrimiento independiente tiene {bad} casos fallidos de test_resumen.")
    if len(ok) < minimum:
        raise Failure(f"El descubrimiento independiente ejecutó {len(ok)} casos distintos de test_resumen con éxito "
                      f"y se exigen {minimum}.")
    return len(ok)


# --- Causa de cierre ------------------------------------------------------------------------------------------------

LABELS = dict(tecnico="fallo técnico", aceptacion="rechazo de la prueba de aceptación", bloqueo="bloqueo",
              dictamen="ausencia de dictamen válido", plazo="agotamiento del plazo", turnos="agotamiento de los turnos")


def diagnose(statuses, results, phase, exhausted=None, error=None):
    """Causa de un cierre incompleto o None si todos los proyectos terminaron. Sin texto de sesión.

    `results` son los resultados de `finish` en orden. `exhausted` es «plazo» o «turnos» si el bucle se agotó."""
    results = list(results)
    if error is None and statuses and all(status == "done" for status in statuses):
        return None
    if error is not None:
        cause = "tecnico"
    elif any(status == "blocked" for status in statuses):
        cause = "aceptacion" if results[-1:] and results[-1] in ("GATE", "QA_GATE") else "bloqueo"
    elif exhausted:
        cause = "dictamen" if not any(r in VALID for r in results) and "SILENT" in results else exhausted
    else:
        cause = "bloqueo"
    valid = sum(r in VALID for r in results)
    silent = sum(r == "SILENT" for r in results)
    gates = sum(r in ("GATE", "QA_GATE") for r in results)
    detail = f" · error: {type(error).__name__}" if error is not None else ""
    return (f"Cierre incompleto · causa: {LABELS[cause]} · fase: {phase or 'desconocida'} · dictámenes válidos: {valid}"
            f" · sin dictamen: {silent} · comprobaciones fallidas: {gates}{detail}")
