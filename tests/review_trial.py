"""Ejecutor del ensayo real de QA (SPEC-010). Herramienta exclusiva de pruebas.

`review` ejecuta una sola revisión de QA con el `Office` real desde una copia limpia, con la política de una variante y
un solo carril, y se detiene en el primer dictamen aplicado, en el bloqueo o al agotar el plazo. El oráculo vive fuera
de todo directorio que vea el agente.
"""

import shutil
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


# --- Clasificación ciega (T003) -------------------------------------------------------------------------------------

PROVISIONAL = "provisional, pendiente de confirmación por una persona"
ANSWER_FILE = "respuestas.txt"


def view(runs, seed):
    """Rechazos en orden aleatorio reproducible con la prueba de referencia de su familia. Sin variante ni medidas."""
    from live_review import blind_cases
    fails, shown = blind_cases(runs, seed)
    parts = [f"{text}\nPrueba de referencia:\n{cases.instance(run.case, run.new).oracle.rstrip()}"
             for run, text in zip(fails, shown)]
    return fails, parts


def classify_stdin(runs, seed, stdin, out=print):
    """Presenta la vista ciega y lee una respuesta por línea y por rechazo, vinculada por posición.

    Una línea vacía o inválida, o una respuesta de más o de menos, interrumpe el ensayo."""
    from live_review import classify
    fails, parts = view(runs, seed)
    for part in parts:
        out(part + "\n")
    out(f"Responde con una línea por rechazo ({len(fails)}): reproducido, sin fundamento o invalidar.")
    return classify(runs, stdin.read().splitlines(), seed)


def prepare_classification(runs, seed, dest):
    """Directorio de la clasificadora provisional: solo la vista ciega y las copias limpias de las entregas.

    No contiene estado privado, asignación de variantes, medidas ni notas completas. Devuelve el número de rechazos."""
    fails, parts = view(runs, seed)
    dest = Path(dest)
    dest.mkdir(parents=True)
    body = ["Clasifica cada rechazo con una de estas respuestas: reproducido, sin fundamento o invalidar.",
            "Reproducido: los pasos descritos prueban el defecto que la prueba de referencia distingue.",
            "Sin fundamento: no lo prueban. Invalidar: es otro defecto distinto o hay incertidumbre.",
            "Cada entrega está en entrega-N con su prueba de referencia en referencia-N.py. Para contrastar, desde",
            "entrega-N ejecuta `PYTHONPATH=. python3 ../referencia-N.py`.", ""]
    for number, (run, part) in enumerate(zip(fails, parts), 1):
        work = cases.build(run.case, run.delivery, dest / f"_copia{number}", run.new)
        copy = dest / f"entrega-{number}"
        work.rename(copy)
        shutil.rmtree(copy / ".git")
        (dest / f"referencia-{number}.py").write_text(cases.instance(run.case, run.new).oracle)
        body.append(f"=== Rechazo {number} ===\n{part}\n")
    (dest / "vista.txt").write_text("\n".join(body))
    return len(fails)


def provisional(runs, seed, *, conf, office_class=Office, clock=time.time, sleep=time.sleep, check=available,
                turns=3):
    """Clasificación provisional por una sesión local separada. Devuelve las líneas de respuesta o lanza Interrupted."""
    fails, _ = view(runs, seed)
    if not fails:
        return []
    with tempfile.TemporaryDirectory(prefix="custodia-clasifica-") as name:
        root = Path(name)
        folder = root / "clasificacion"
        prepare_classification(runs, seed, folder)
        for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["-c", "user.name=c", "-c", "user.email=c@example.invalid",
                                                                    "commit", "-qm", "Material"]):
            git(folder, *args)
        office = office_class(root, root / ".state", dict(conf))
        proof = (f"test $(grep -c . {ANSWER_FILE}) -eq {len(fails)}\n"
                 f"! grep -qvx -e reproducido -e 'sin fundamento' -e invalidar {ANSWER_FILE}")
        pid = office.change(dict(
            action="create", name="Clasificacion", location="existing", path=str(folder), mode="plan",
            goal="Clasificar rechazos de revisión sin conocer su origen.", check=proof,
            tasks=[dict(title="Clasificar los rechazos de vista.txt",
                        accept=f"Lee vista.txt y escribe {ANSWER_FILE} con una línea por rechazo, en el orden de la vista, "
                               "con exactamente una de estas respuestas: reproducido, sin fundamento o invalidar. "
                               "No modifiques ningún otro archivo.")]))
        office.change(dict(action="resume", id=pid))
        for _ in range(turns):
            office.engine = check(conf)
            job = office.claim("local")
            if not job:
                break
            out = office.execute(job[1])
            office.finish(job[1], out)
            if office.items[0]["tasks"][0]["phase"] != "DEV" or office.items[0]["status"] in ("done", "blocked"):
                break
            sleep(max(0.0, office.items[0]["tasks"][0].get("retry", 0) / 1000 - clock()))
        answers = folder / ANSWER_FILE
        if not answers.is_file():
            raise Interrupted("La clasificadora provisional no produjo respuestas.")
        return [line.strip().lower() for line in answers.read_text().splitlines()]
