"""Ejecutor del ensayo real de QA (SPEC-010). Herramienta exclusiva de pruebas.

`review` ejecuta una sola revisión de QA con el `Office` real desde una copia limpia, con la política de una variante y
un solo carril, y se detiene en el primer dictamen aplicado, en el bloqueo o al agotar el plazo. El oráculo vive fuera
de todo directorio que vea el agente.
"""

import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import review_cases as cases
from live_engine import Unavailable, available, reservation
from live_evidence import Evidence, first_verdict, watch_finish
from live_review import CASES, DELIVERIES, VARIANTS, Interrupted, Plan, Run, policy

from core import reasoning
from core.common import git, settings
from core.office import Office

REVIEW_LIMIT = 45 * 60
PLAN_LIMIT = 4 * 60 * 60
NOTE = (" Si eres revisor, devuelve FAIL si la entrega tiene defectos sin editarla: no intentes repararla en QA."
        " Si devuelves FAIL, escribe la nota con estas cuatro líneas etiquetadas, de una sola frase cada una,"
        " sin identificadores, rutas, versiones, duraciones ni comentarios sobre tu proceso: «Criterio: …», «Pasos: …»,"
        " «Esperado: …», «Observado: …». No añadas nada más.")
RECEIPT_LIMIT = 4000


FIELDS = ("Criterio", "Pasos", "Esperado", "Observado")
FIELD = re.compile(r"(?<![\w])(Criterio|Pasos?|Esperado|Observado)\s*:", re.I)
SENTENCE = re.compile(r"\n|(?<=[.;!?])\s+")


def canonical(note):
    """Recibo canónico: solo la primera frase de cada campo etiquetado, igual para todas las variantes.

    El resto de la nota (soluciones, versiones, comentarios sobre el proceso) no forma parte del recibo."""
    text, found = str(note)[:RECEIPT_LIMIT * 4], {}
    marks = list(FIELD.finditer(text))
    for index, mark in enumerate(marks):
        name = mark[1].lower().rstrip("s") if mark[1].lower().startswith("paso") else mark[1].lower()
        end = marks[index + 1].start() if index + 1 < len(marks) else len(text)
        body = SENTENCE.split(text[mark.end():end].strip())[0].strip().rstrip(".;:")
        key = {"paso": "Pasos", "criterio": "Criterio", "esperado": "Esperado", "observado": "Observado"}[name]
        if body and key not in found:
            found[key] = body[:240]
    return " ".join(f"{key}: {found[key]}" + ("" if found[key].endswith(("!", "?")) else ".")
                    for key in FIELDS if key in found)[:RECEIPT_LIMIT]


class TrialOffice(Office):
    """Registra el dictamen aplicado y pausa el proyecto para que FIX nunca se reclame ni modifique la entrega."""

    evidence = None
    pause = True

    def finish(self, snapshot, out):
        watch_finish(self.evidence, self, snapshot, out, super().finish)
        events = self.evidence.snapshot()
        if not self.pause or not events or not events[-1]["applied"]:
            return
        with self.mu:
            current = next((p for p in self.items if p["id"] == snapshot["id"]), None)
            if current is not None and current["status"] != "done":
                current["status"] = "paused"


class PlanOffice(TrialOffice):
    """En un plan completo FIX y las tareas siguientes sí se ejecutan: no se pausa tras un dictamen."""

    pause = False


@contextmanager
def decided(variant):
    """Sustituye `reasoning.decide` por la política de la variante mientras dure la revisión."""
    from live_review import baseline_intervene, baseline_quality
    original = reasoning.decide, reasoning.quality, reasoning.intervene
    reasoning.decide, reasoning.quality, reasoning.intervene = policy(variant), baseline_quality, baseline_intervene
    try:
        yield
    finally:
        reasoning.decide, reasoning.quality, reasoning.intervene = original


@dataclass(frozen=True)
class Result:
    run: Run
    intercepted: bool  # el revisor aprobó y Custodia lo interceptó con dos comprobaciones fallidas
    modified: bool  # la sesión cambió la entrega, de modo que el dictamen no es comparable


def _tokens(outs):
    known = [(o.get("tokens_in"), o.get("tokens_out")) for o in outs]
    values = [v for pair in known for v in pair if v is not None]
    return sum(values) if values else None


def seed(office, root, family, delivery, new, source=cases):
    """Crea el proyecto sobre una copia limpia de la entrega, en fase QA, con los atributos fijados del caso.

    `source` es el módulo de casos: `review_cases` (A a F) o `review_hard_cases` (G a K, SPEC-021)."""
    folder = "caso"
    work = source.build(family, delivery, root / folder, new)
    data = source.project_data(family, new)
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


@dataclass(frozen=True)
class Session:
    verdict: str | None  # OK, FAIL o None si no hubo dictamen válido al cierre
    receipt: str  # recibo canónico de un FAIL
    intercepted: bool  # el revisor aprobó y Custodia lo interceptó con dos comprobaciones fallidas
    modified: bool  # la sesión cambió la entrega, de modo que el dictamen no es comparable
    seconds: float
    tokens: int | None


def session(family, delivery, new=False, *, source=cases, scope=None, conf, office_class=TrialOffice,
            clock=time.time, sleep=time.sleep, check=available, limit=REVIEW_LIMIT, timer=threading.Timer):
    """Una sesión de revisión sobre una copia de la entrega con la política que fija `scope`.

    `scope` es un gestor de contexto: `decided(variant)` en el ensayo o `nullcontext()` para la política de producción.
    Un servicio ocupado o un fallo técnico se propagan."""
    log = Evidence()
    outs, active, start = [], 0.0, clock()
    with tempfile.TemporaryDirectory(prefix="custodia-revision-") as name, (scope or nullcontext()):
        root = Path(name)
        office = office_class(root, root / ".state", conf)
        office.evidence = log
        pid, work, head = seed(office, root, family, delivery, new, source)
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
            receipt = canonical(note)
    return Session(verdict, receipt, intercepted, modified, active, _tokens(outs))


def review(variant, family, delivery, new=False, *, round=1, rep=0, conf=None, office_class=TrialOffice,
           clock=time.time, sleep=time.sleep, check=available, limit=REVIEW_LIMIT, timer=threading.Timer):
    """Una revisión programada. Devuelve un `Result`. Un servicio ocupado o un fallo técnico se propagan.

    La reserva de los bloqueos (SPEC-012) la mantiene quien orquesta el ensayo durante todas las revisiones."""
    conf = dict(conf or dict(settings(), internet=False, parallel=1, escalate=""))
    if conf.get("reasoning_policy") != "adaptive" or not {"low", "high"} <= set(conf.get("reasoning_levels") or ()):
        raise Interrupted("La comparación exige la política adaptativa con los niveles Bajo y Alto.")
    done = session(family, delivery, new, scope=decided(variant), conf=conf, office_class=office_class, clock=clock,
                   sleep=sleep, check=check, limit=limit, timer=timer)
    run = Run(variant, round, family, delivery, rep, done.verdict, done.seconds, done.tokens, done.receipt,
              (conf["model"], conf["endpoint"]), new)
    return Result(run, done.intercepted, done.modified)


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
            "Cada entrega está en entrega-N con su prueba de referencia en referencia-N.py. Para contrastar,",
            "ejecuta en una copia de entrega-N: `PYTHONPATH=. python3 _referencia.py`.", ""]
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


# --- Planes completos (T004) -----------------------------------------------------------------------------------------

@dataclass(frozen=True)
class PlanResult:
    plan: Plan
    approved: tuple  # tareas aprobadas por QA
    correct: tuple  # tareas aprobadas que además superan el oráculo
    closed: str  # terminó, plazo, bloqueo o turnos
    sessions: int


def seed_plan(office, root, kind, new, case=None):
    """Proyecto manual (tareas del plan) o SDD (documentación validada) sobre una copia limpia del punto de partida.

    `case` sustituye al plan de `new` (SPEC-018)."""
    case = case or cases.plan_case(new)
    work = cases.plan_repo(root / "plan", kind, new, case=case)
    spec = dict(action="create", name=case.name, location="existing", path=str(work), goal=case.goal,
                check=cases.PLAN_COMMAND, mode="plan" if kind == "manual" else "spec")
    if kind == "manual":
        spec["tasks"] = [dict(id=step.id, title=step.title, accept=step.accept, weight=step.weight,
                              check=cases.PLAN_COMMAND) for step in case.steps]
    pid = office.change(spec)
    office.change(dict(action="resume", id=pid))
    return pid, work


@dataclass(frozen=True)
class Loop:
    outs: list  # salidas de cada ejecución, en orden
    active: float  # segundos de ejecución
    closed: str  # terminó, plazo, bloqueo o turnos
    approved: tuple  # tareas del plan aprobadas dentro del plazo


def run_plan(office, conf, ids, *, clock=time.time, sleep=time.sleep, check=available, limit=PLAN_LIMIT,
             timer=threading.Timer, turns=300):
    """Bucle de un plan ya sembrado: reclamar, ejecutar y cerrar hasta terminar, bloquearse o agotar el plazo o los
    turnos. Usa la política de razonamiento vigente al llamarlo."""
    outs, active, start, closed, approved, idle = [], 0.0, clock(), "turnos", (), 0
    for _ in range(turns):
        if clock() - start >= limit:
            closed = "plazo"
            break
        project = office.items[0]
        if project["status"] == "done":
            closed = "terminó"
            break
        if project["status"] == "blocked":
            closed = "bloqueo"
            break
        office.engine = check(conf)
        job = office.claim("local")
        if not job:
            # Espera al primer reintento pendiente, sin pasar del plazo. Sin nada que esperar, el plan está bloqueado.
            waits = [t["retry"] / 1000 - clock() for t in project["tasks"]
                     if t["status"] != "done" and t.get("retry", 0) / 1000 > clock()]
            if not waits:
                idle += 1
                if idle >= 3:
                    closed = "bloqueo"
                    break
                sleep(1)
                continue
            idle = 0
            sleep(max(0.0, min(min(waits), limit - (clock() - start))))
            continue
        idle = 0
        _, snapshot = job
        began = clock()
        watchdog = timer(max(0.0, limit - (began - start)),
                         office.cancel.setdefault(snapshot["id"], threading.Event()).set)
        watchdog.daemon = True
        watchdog.start()
        try:
            out = office.execute(snapshot)
        finally:
            watchdog.cancel()
        active += clock() - began
        outs.append(out)
        office.finish(snapshot, out)
        if clock() - start <= limit:  # lo aprobado fuera de plazo no cuenta
            approved = tuple(t["id"] for t in office.items[0]["tasks"] if t["status"] == "done" and t["id"] in ids)
    return Loop(outs, active, closed, approved)


def plan(variant, kind, new=False, *, round=1, conf=None, office_class=PlanOffice, clock=time.time,
         sleep=time.sleep, check=available, limit=PLAN_LIMIT, timer=threading.Timer, turns=300):
    """Un plan completo con la política de la variante, hasta terminar, bloquearse o agotar el plazo."""
    if kind not in ("manual", "SDD"):
        raise ValueError("Tipo de plan desconocido.")
    conf = dict(conf or dict(settings(), internet=False, parallel=1, escalate=""))
    if conf.get("reasoning_policy") != "adaptive" or not {"low", "high"} <= set(conf.get("reasoning_levels") or ()):
        raise Interrupted("La comparación exige la política adaptativa con los niveles Bajo y Alto.")
    ids = {step.id for step in cases.plan_case(new).steps}
    with tempfile.TemporaryDirectory(prefix="custodia-plan-") as name, decided(variant):
        root = Path(name)
        office = office_class(root, root / ".state", conf)
        office.evidence = Evidence()
        pid, work = seed_plan(office, root, kind, new)
        loop = run_plan(office, conf, ids, clock=clock, sleep=sleep, check=check, limit=limit, timer=timer,
                        turns=turns)
        passed = cases.plan_oracle(work, new)
        correct = tuple(i for i in loop.approved if passed.get(i))
    weights = {s.id: s.weight for s in cases.plan_case(new).steps}
    done = Plan(variant, round, kind, sum(weights[i] for i in correct), loop.active, _tokens(loop.outs), new)
    return PlanResult(done, loop.approved, correct, loop.closed, len(loop.outs))


# --- Orquestación del ensayo (T005) ----------------------------------------------------------------------------------

ROUNDS, REPS, SEED = 3, 3, 7
BUDGET_HOURS = 72
STATE_FILE = "ensayo-estado.json"
RESULT_FILE = "ensayo-qa.json"


def schedule(rounds=ROUNDS, reps=REPS):
    """Orden del ensayo: variantes rotadas por ronda y repetición, y controles alternados. Determinista."""
    items = []
    for n in range(1, rounds + 2):
        new = n == rounds + 1
        for rep in range(1 if new else reps):
            shift = (n + rep) % len(VARIANTS)
            order = VARIANTS[shift:] + VARIANTS[:shift]
            for index, case in enumerate(CASES):
                deliveries = DELIVERIES if (rep + index) % 2 == 0 else tuple(reversed(DELIVERIES))
                for delivery in deliveries:
                    for variant in order:
                        items.append(dict(kind="run", variant=variant, round=n, case=case, delivery=delivery, rep=rep,
                                          new=new))
        shift = n % len(VARIANTS)
        order = VARIANTS[shift:] + VARIANTS[:shift]
        for kind in ("manual", "SDD"):
            for variant in order:
                items.append(dict(kind="plan", variant=variant, round=n, plan=kind, new=new))
    return items


def item_key(item):
    if item["kind"] == "run":
        return ("run", item["variant"], item["round"], item["case"], item["delivery"], item["rep"])
    return ("plan", item["variant"], item["round"], item["plan"])


CANONICAL_VERSION = 3


def fingerprint():
    """Huella de lo que se mide: casos, planes, encargo y recibo canónico. Un cambio invalida el estado guardado."""
    material = repr((sorted(cases.INSTANCES.items(), key=str), cases.PLANS, cases.ATTRIBUTES, NOTE, CANONICAL_VERSION))
    digest = hashlib.sha256(material.encode())
    for module in (Path(__file__), Path(__file__).with_name("live_review.py")):
        digest.update(module.read_bytes())
    return digest.hexdigest()


def fixed_config(conf, rounds, reps, seed):
    """Configuración fija registrada antes de empezar. Un cambio invalida el estado reanudable."""
    return dict(model=conf["model"], endpoint=conf["endpoint"], levels=sorted(conf.get("reasoning_levels") or ()),
                policy=conf.get("reasoning_policy"), review_limit=REVIEW_LIMIT, plan_limit=PLAN_LIMIT, rounds=rounds,
                reps=reps, seed=seed, lanes=1, internet=False, fingerprint=fingerprint())


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # el estado lleva recibos: solo el propietario
    with os.fdopen(fd, "w") as handle:
        handle.write(json.dumps(data, ensure_ascii=False, indent=1))
    os.chmod(temp, 0o600)
    os.replace(temp, path)


def read_state(path):
    try:
        data = json.loads(Path(path).read_text())
    except FileNotFoundError:
        return None
    except (OSError, ValueError, RecursionError):
        raise Interrupted("El estado del ensayo no se puede leer. Se conserva sin tocar.") from None
    run_keys = {"variant", "round", "case", "delivery", "rep", "verdict", "seconds", "tokens", "receipt", "new"}
    plan_keys = {"variant", "round", "plan", "weight", "seconds", "tokens", "new"}
    if (not isinstance(data, dict) or not all(k in data for k in ("config", "runs", "plans"))
            or not isinstance(data["config"], dict) or not isinstance(data["runs"], list)
            or not isinstance(data["plans"], list)
            or not all(isinstance(r, dict) and run_keys <= set(r) for r in data["runs"])
            or not all(isinstance(r, dict) and plan_keys <= set(r) for r in data["plans"])
            or not (data.get("pilot") is None or (isinstance(data["pilot"], dict) and {"review_seconds", "plan_seconds"}
                                                  <= set(data["pilot"])))
            or not (data.get("classification") is None or (isinstance(data["classification"], dict)
                                                          and {"answers", "digest", "provisional"}
                                                          <= set(data["classification"])))):
        raise Interrupted("El estado del ensayo no tiene el formato esperado. Se conserva sin tocar.")
    data.setdefault("pilot", None)
    data.setdefault("classification", None)
    return data


def to_run(row, profile):
    return Run(row["variant"], row["round"], row["case"], row["delivery"], row["rep"], row["verdict"], row["seconds"],
               row["tokens"], row["receipt"], profile, row["new"])


def to_plan(row):
    return Plan(row["variant"], row["round"], row["plan"], row["weight"], row["seconds"], row["tokens"], row["new"])


def pilot_schedule():
    for rep in range(2):
        for index, case in enumerate(CASES):
            shift = (rep + index) % len(VARIANTS)
            for variant in VARIANTS[shift:] + VARIANTS[:shift]:
                yield dict(variant=variant, case=case, rep=rep)


def check_pilot(rows):
    from live_review import presentation_counts
    return presentation_counts((r["variant"], r["shown"]) for r in rows if r["shown"] is not None)


def measure_pilot(state, path, review, common, out):
    from live_review import presentable
    rows = state["viability"]
    for item in list(pilot_schedule())[len(rows):]:
        run = review(item["variant"], item["case"], "defectuosa", False, round=0, rep=item["rep"], **common).run
        rows.append(dict(item, seconds=run.seconds, shown=presentable(run) if run.verdict == "FAIL" else None))
        write_json(path, state)
    out(f"Piloto de viabilidad ({len(rows)} revisiones, {sum(r['seconds'] for r in rows):.1f} s): "
        + check_pilot(rows))


def validate_state(state, items):
    """Comprobar el calendario y las medidas antes de reservar el motor o reemplazar el estado."""
    def require(condition):
        if not condition:
            raise Interrupted("Estado del ensayo inválido. Se conserva sin tocar.")

    def duration(value):
        return type(value) in (float, int) and 0 <= value <= sys.float_info.max

    def matches(row, item):
        return isinstance(row, dict) and all(type(row.get(k)) is type(v) and row[k] == v for k, v in item.items())

    def digest(value):
        return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)

    pilot, rows = state["pilot"], state.setdefault("viability", [])
    require(isinstance(rows, list))
    if pilot is not None:
        times = pilot["review_seconds"]
        require(isinstance(times, list) and len(times) == len(VARIANTS) and all(map(duration, times))
                and duration(pilot["plan_seconds"]))
    expected = list(pilot_schedule())
    require(len(rows) <= len(expected) and (not rows or pilot is not None))
    for row, item in zip(rows, expected):
        require(matches(row, item) and duration(row.get("seconds")) and "shown" in row
                and (row["shown"] is None or isinstance(row["shown"], bool)))
    count = len(state["runs"]) + len(state["plans"])
    if count:
        require(len(rows) == len(expected) and count <= len(items))
        check_pilot(rows)
    for kind in ("run", "plan"):
        part = [i for i in items[:count] if i["kind"] == kind]
        done = state[kind + "s"]
        require(len(done) == len(part))
        for row, item in zip(done, part):
            require(matches(row, item) and duration(row["seconds"]))
            if kind == "run":
                require(isinstance(row["receipt"], str) and isinstance(row.get("intercepted"), bool)
                        and isinstance(row.get("modified"), bool))
                to_run(row, ())
            else:
                to_plan(row)
    if "pending" in state:
        require(count == len(items) and digest(state["pending"]))
    saved = state["classification"]
    if saved is not None:
        from live_review import ANSWERS, classify, evidence
        valid = set(ANSWERS) - {"invalidar"}
        require(count == len(items) and isinstance(saved["provisional"], bool) and digest(saved["digest"])
                and isinstance(saved["answers"], list) and all(isinstance(a, str)
                and " ".join(a.split()).lower() in valid for a in saved["answers"]))
        config = state["config"]
        scored, _, _ = evidence([to_run(row, ()) for row in state["runs"]])
        if saved["digest"] == fails_digest(scored, config["seed"], config["fingerprint"]):
            classify(scored, saved["answers"], config["seed"])


def fails_digest(runs, seed, version):
    fails, parts = view(runs, seed)
    material = [seed, version, [(r.variant, r.key, text) for r, text in zip(fails, parts)]]
    return hashlib.sha256(json.dumps(material, separators=(",", ":")).encode()).hexdigest()


def projection(pilot, runs, plans):
    reviews = pilot["review_seconds"]
    return (sum(reviews) / len(reviews) * runs + pilot["plan_seconds"] * plans) / 3600


def conduct(conf, data, *, review=review, plan=plan, guard=reservation, check=available, classifier="stdin",
            stdin=None, out=print, provisional_run=None, budget_hours=BUDGET_HOURS, rounds=ROUNDS, reps=REPS,
            seed=SEED):
    """Ensayo completo y reanudable. Devuelve dict(verdict, text, provisional) o lanza Interrupted."""
    from live_review import classify, evidence, run as decide

    path = Path(data) / STATE_FILE
    fixed = fixed_config(conf, rounds, reps, seed)
    state = read_state(path)
    if state is None:
        state = dict(config=fixed, runs=[], plans=[], pilot=None, classification=None)
        write_json(path, state)
    elif state["config"] != fixed:
        raise Interrupted("La configuración fija del ensayo no coincide con la del estado guardado. Se conserva el "
                          "estado: restaura la configuración o bórralo para empezar de nuevo.")
    items = schedule(rounds, reps)
    validate_state(state, items)
    total = len(items)
    profile = (fixed["model"], fixed["endpoint"])
    common = dict(conf=conf, check=check)
    try:
        with guard():
            check(conf)
            if state["pilot"] is None:
                reviews = [review(v, "A", "defectuosa", False, round=0, **common).run.seconds for v in VARIANTS]
                piloto = plan("vigente", "manual", False, round=0, **common)
                state["pilot"] = dict(review_seconds=reviews, plan_seconds=piloto.plan.seconds, closed=piloto.closed)
                write_json(path, state)
            runs_total = sum(i["kind"] == "run" for i in items)
            hours = projection(state["pilot"], runs_total + len(list(pilot_schedule())), total - runs_total)
            if hours > budget_hours:
                raise Interrupted(f"La proyección del ensayo ({hours:.0f} h de motor) supera el límite de "
                                  f"{budget_hours} h con este motor. Cobertura 0/{total}: el piloto queda registrado.")
            measure_pilot(state, path, review, common, out)
            done = {("run", r["variant"], r["round"], r["case"], r["delivery"], r["rep"]) for r in state["runs"]}
            done |= {("plan", p["variant"], p["round"], p["plan"]) for p in state["plans"]}
            for number, item in enumerate(items, 1):
                if item_key(item) in done:
                    continue
                if item["kind"] == "run":
                    result = review(item["variant"], item["case"], item["delivery"], item["new"], round=item["round"],
                                    rep=item["rep"], **common)
                    state["runs"].append(dict(item, verdict=result.run.verdict, seconds=result.run.seconds,
                                              tokens=result.run.tokens, receipt=result.run.receipt,
                                              intercepted=result.intercepted, modified=result.modified))
                else:
                    result = plan(item["variant"], item["plan"], item["new"], round=item["round"], **common)
                    state["plans"].append(dict(item, weight=result.plan.weight, seconds=result.plan.seconds,
                                               tokens=result.plan.tokens, closed=result.closed))
                write_json(path, state)
                out(f"[{number}/{total}] {item['kind']} {item['variant']} ronda {item['round']}")
    except Unavailable as exc:
        raise Interrupted(f"El motor dejó de estar libre y el ensayo se cierra sin veredicto: {exc} Se conserva lo "
                          f"medido ({len(state['runs']) + len(state['plans'])}/{total}).") from None
    runs = [to_run(row, profile) for row in state["runs"]]
    plans_ = [to_plan(row) for row in state["plans"]]
    original = runs
    runs, _, summary = evidence(original)
    out("Presentables entre rechazos de defectuosas: " + summary)
    digest = fails_digest(runs, seed, fixed["fingerprint"])
    saved = state["classification"]
    pending = state.get("pending")
    if (not saved or saved["digest"] != digest or saved["provisional"] != (classifier == "provisional")
            or (pending and classifier == "stdin")):
        if classifier == "provisional":
            ask = provisional_run or provisional
            try:
                with guard():
                    answers = ask(runs, seed, conf=conf, check=check)
            except Unavailable as exc:
                raise Interrupted(f"El motor no está libre para la clasificadora provisional y el ensayo se cierra "
                                  f"sin veredicto: {exc} Se conserva lo medido.") from None
        else:
            previous = pending or (saved and saved["digest"])
            changed = previous and previous != digest
            count = show_view(runs, seed, out, Path(data) / "clasificacion")
            state["pending"] = digest
            write_json(path, state)
            answers = ask_person(stdin, count, changed)
            state.pop("pending")
        classify(runs, answers, seed)  # una respuesta inválida interrumpe antes de guardarse
        state["classification"] = dict(answers=answers, digest=digest, provisional=classifier == "provisional")
        write_json(path, state)
    from live_review import Matrix
    matrix = Matrix(original, plans_, dict(model=fixed["model"], endpoint=fixed["endpoint"], levels=fixed["levels"],
                                       present=True))
    text, verdict = decide(matrix, state["classification"]["answers"], seed)
    marked = state["classification"]["provisional"]
    if marked:
        text += f"\nVeredicto {PROVISIONAL}: solo informativo, no citable."
    intercepted = sum(bool(r.get("intercepted")) for r in state["runs"])
    text += f"\nFalsos OK interceptados por las comprobaciones de Custodia (incluidos en los falsos OK): {intercepted}."
    write_json(Path(data) / RESULT_FILE, dict(verdict=verdict, provisional=marked, text=text, intercepted=intercepted))
    return dict(verdict=verdict, text=text, provisional=marked)


def show_view(runs, seed, out, folder):
    """Vista ciega, copias limpias para reproducir con Bubblewrap y respuestas por entrada estándar."""
    folder = Path(folder)
    if folder.exists():
        shutil.rmtree(folder)
    count = prepare_classification(runs, seed, folder)
    for part in view(runs, seed)[1]:
        out(part + "\n")
    out(f"Material en {folder}. Para reproducir en Bubblewrap: python3 tests/review_trial.py reproduce {folder} N 'PYTHONPATH=. python3 _referencia.py'.")
    out(f"Responde con una línea por rechazo ({count}): reproducido, sin fundamento o invalidar.")
    return count


def ask_person(stdin, count, changed):
    if changed:
        raise Interrupted(f"La vista ha cambiado. Prepara un lote nuevo para los {count} recibos pendientes.")
    answers = stdin.read().splitlines() if stdin is not None else []
    if not answers:
        raise Interrupted(f"Falta la clasificación de {count} recibos pendientes. Reanuda con --run.")
    return answers


def reproduce(folder, number, command, stop=None):
    """Ejecuta `command` en Bubblewrap sobre una copia de entrega-N. Devuelve (terminó bien, cola de la salida)."""
    if not str(number).isdigit():
        raise Interrupted("El número de entrega debe ser un entero.")
    work = Path(folder) / f"entrega-{int(number)}"
    reference = Path(folder) / f"referencia-{int(number)}.py"
    if not work.is_dir():
        raise Interrupted("No existe esa entrega.")
    with tempfile.TemporaryDirectory(prefix="custodia-reproduce-") as name:
        copy, log = Path(name) / "copia", Path(name) / "salida.log"
        shutil.copytree(work, copy, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        if reference.is_file():
            shutil.copy(reference, copy / "_referencia.py")
        for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["-c", "user.name=c", "-c", "user.email=c@example.invalid",
                                                                    "commit", "-qm", "Copia"]):
            git(copy, *args)
        try:
            cases.sandbox.check(copy, log, command, stop or threading.Event())
            ok = True
        except cases.sandbox.CheckFailed:
            ok = False
        return ok, log.read_text(errors="replace")[-2000:] if log.exists() else ""


def conduct_local(env, conf, args, stdin=None, out=print):
    """Entrada de `live_review.py --local --run`: la misma configuración que usa Custodia en el entorno temporal."""
    full = dict(settings(), internet=False, parallel=1, escalate="")
    if full.get("model") != conf.get("model"):
        raise Interrupted("El modelo de motor.json no coincide con el configurado en Custodia.")
    return conduct(full, env["CUSTODIA_DATA"], classifier=args.classifier, stdin=stdin or sys.stdin, out=out,
                   budget_hours=args.budget_hours)


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "reproduce":
        ok, tail = reproduce(sys.argv[2], sys.argv[3], sys.argv[4])
        print(tail)
        sys.exit(0 if ok else 1)
    sys.exit("Uso: python3 tests/review_trial.py reproduce CARPETA N 'comando'")
