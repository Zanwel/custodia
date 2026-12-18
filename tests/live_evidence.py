"""Evidencia agregada de las pruebas opcionales: quién rechazó, cuántos casos se ejecutaron y por qué se cerró."""

import threading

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
