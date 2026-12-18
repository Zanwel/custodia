"""Ejecutor del ensayo real de QA (SPEC-010). Herramienta exclusiva de pruebas.

`review` ejecuta una sola revisión de QA con el `Office` real desde una copia limpia, con la política de una variante y
un solo carril, y se detiene en el primer dictamen aplicado, en el bloqueo o al agotar el plazo. El oráculo vive fuera
de todo directorio que vea el agente.
"""

import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import review_cases as cases
from live_engine import available
from live_evidence import Evidence, first_verdict, watch_finish
from live_review import Interrupted, Run, policy

from core import reasoning
from core.common import git, settings
from core.office import Office

REVIEW_LIMIT = 45 * 60
PLAN_LIMIT = 4 * 60 * 60
NOTE = " Si eres revisor, devuelve FAIL si la entrega tiene defectos sin editarla: no intentes repararla en QA."
RECEIPT_LIMIT = 4000


class TrialOffice(Office):
    """Registra el dictamen aplicado y pausa el proyecto para que FIX nunca se reclame ni modifique la entrega."""

    evidence = None

    def finish(self, snapshot, out):
        watch_finish(self.evidence, self, snapshot, out, super().finish)
        events = self.evidence.snapshot()
        if not events or not events[-1]["applied"]:
            return
        with self.mu:
            current = next((p for p in self.items if p["id"] == snapshot["id"]), None)
            if current is not None and current["status"] != "done":
                current["status"] = "paused"


@contextmanager
def decided(variant):
    """Sustituye `reasoning.decide` por la política de la variante mientras dure la revisión."""
    original = reasoning.decide
    reasoning.decide = policy(variant, original)
    try:
        yield
    finally:
        reasoning.decide = original


@dataclass(frozen=True)
class Result:
    run: Run
    intercepted: bool  # el revisor aprobó y Custodia lo interceptó con dos comprobaciones fallidas
    modified: bool  # la sesión cambió la entrega, de modo que el dictamen no es comparable


def _tokens(outs):
    known = [(o.get("tokens_in"), o.get("tokens_out")) for o in outs]
    values = [v for pair in known for v in pair if v is not None]
    return sum(values) if values else None


def seed(office, root, family, delivery, new):
    """Crea el proyecto sobre una copia limpia de la entrega, en fase QA, con los atributos fijados del caso."""
    folder = "caso"
    work = cases.build(family, delivery, root / folder, new)
    data = cases.project_data(family, new)
    row = dict(title=data["title"], accept=data["accept"] + NOTE, weight=data["weight"], visual=data["visual"],
               audit=data["audit"])
    spec = dict(action="create", name="Caso", location="existing", path=str(work), mode=data["mode"],
                goal="Revisar la entrega sintética del caso.", check=data["check"])
    if data["mode"] == "plan":
        spec["tasks"] = [row]
    pid = office.change(spec)
    project = next(p for p in office.items if p["id"] == pid)
    task = project["tasks"][0]
    task.update(phase="QA", qa=data["qa"], weight=data["weight"], visual=data["visual"], audit=data["audit"])
    if data["mode"] == "watch":
        task["accept"] = row["accept"]
    office.change(dict(action="resume", id=pid))
    return pid, work, project["head"]


def review(variant, family, delivery, new=False, *, round=1, rep=0, conf=None, office_class=TrialOffice,
           clock=time.time, sleep=time.sleep, check=available, limit=REVIEW_LIMIT, timer=threading.Timer):
    """Una revisión programada. Devuelve un `Result`. Un servicio ocupado o un fallo técnico se propagan.

    La reserva de los bloqueos (SPEC-012) la mantiene quien orquesta el ensayo durante todas las revisiones."""
    conf = dict(conf or dict(settings(), internet=False, parallel=1, escalate=""))
    if conf.get("reasoning_policy") != "adaptive" or not {"low", "high"} <= set(conf.get("reasoning_levels") or ()):
        raise Interrupted("La comparación exige la política adaptativa con los niveles Bajo y Alto.")
    log = Evidence()
    outs, active, start = [], 0.0, clock()
    with tempfile.TemporaryDirectory(prefix="custodia-revision-") as name, decided(variant):
        root = Path(name)
        office = office_class(root, root / ".state", conf)
        office.evidence = log
        pid, work, head = seed(office, root, family, delivery, new)
        event = None
        while clock() - start < limit:
            office.engine = check(conf)
            job = office.claim("local")
            if not job:
                break
            _, snapshot = job
            began = clock()
            # Un vigilante interrumpe la sesión al agotar el plazo, de modo que ninguna puede colgar el ensayo.
            watchdog = timer(max(0.0, limit - (began - start)), office.cancel.setdefault(snapshot["id"], threading.Event()).set)
            watchdog.daemon = True
            watchdog.start()
            try:
                out = office.execute(snapshot)
            finally:
                watchdog.cancel()
            active += clock() - began
            outs.append(out)
            office.finish(snapshot, out)
            event = first_verdict(log.snapshot(), pid, head)
            if event or office.items[0]["status"] in ("done", "blocked"):
                break
            task = office.items[0]["tasks"][0]
            sleep(max(0.0, task.get("retry", 0) / 1000 - clock()))
        modified = git(work, "rev-parse", "HEAD") != head or bool(git(work, "status", "--porcelain"))
    verdict, receipt, intercepted = None, "", False
    if event and not modified and clock() - start <= limit:
        result = event["result"]
        verdict = "FAIL" if result == "FAIL" else "OK"
        intercepted = result == "QA_GATE"
        if verdict == "FAIL":
            note = next((o.get("note", "") for o in reversed(outs) if o.get("result") == "FAIL"), "")
            receipt = str(note)[:RECEIPT_LIMIT]
    run = Run(variant, round, family, delivery, rep, verdict, active, _tokens(outs), receipt,
              (conf["model"], conf["endpoint"]), new)
    return Result(run, intercepted, modified)
