"""Contrato de documentación SDD de Custodia (custodia-sdd/1).

La documentación vive en el repositorio del proyecto:

    AGENTS.md                instrucciones para el agente implementador
    spec/custodia.json       manifiesto que Custodia valida e interpreta
    spec/overview.md         visión, alcance, glosario y definición de terminado
    spec/requirements.md     requisitos funcionales y no funcionales (### RF-001 · Título)
    spec/architecture.md     arquitectura, módulos, datos y decisiones (### DEC-001 · Título)
    spec/design.md           diseño visual y recursos gráficos (opcional)
    spec/testing.md          estrategia de pruebas y comandos
    spec/tasks.md            plan legible: hitos y tareas (### T001 · Título)
    assets/                  recursos gráficos del proyecto

El Markdown es para los agentes. El manifiesto es la fuente que Custodia procesa: tareas,
dependencias, pesos, criterios y comprobaciones. La validación exige integridad,
coherencia, referencias válidas, dependencias sin ciclos y cobertura de requisitos.
"""

import hashlib
import json
import os
import re
import stat
from pathlib import Path

CONTRACT = "custodia-sdd/1"
MANIFEST = "spec/custodia.json"
DOCS = dict(
    overview="spec/overview.md",
    requirements="spec/requirements.md",
    architecture="spec/architecture.md",
    testing="spec/testing.md",
    tasks="spec/tasks.md",
    agents="AGENTS.md",
)
OPTIONAL = dict(design="spec/design.md")
REQ = re.compile(r"(RF|RNF)-[0-9]{3}")
DEC = re.compile(r"DEC-[0-9]{3}")
TASK = re.compile(r"T[0-9]{3}")
MILESTONE = re.compile(r"M[0-9]{1,2}")
LIMIT = 400


def safe_read(path, limit=600000):
    """Lee un archivo del proyecto sin seguir enlaces simbólicos."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    except OSError:
        return None
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None
        return f.read(limit).decode(errors="replace")


def inside(work, rel):
    """Ruta relativa segura dentro del proyecto, sin enlaces en ningún tramo."""
    if not isinstance(rel, str) or not rel or rel.startswith("/") or "\0" in rel:
        return None
    parts = Path(rel).parts
    if ".." in parts or not parts:
        return None
    path = work
    for part in parts:
        path = path / part
        if path.is_symlink():
            return None
    return path


def sections(text):
    """Secciones Markdown indexadas por identificador: ### RF-001 · Título."""
    out, key, buf = {}, None, []
    for line in (text or "").splitlines():
        m = re.match(r"#{2,4}\s+((?:RF|RNF|DEC|T|M)-?[0-9]{1,3})\b", line)
        if m or re.match(r"#{1,2}\s", line):
            if key:
                out[key] = "\n".join(buf).strip()
            key, buf = (m[1], [line]) if m else (None, [])
        elif key:
            buf.append(line)
    if key:
        out[key] = "\n".join(buf).strip()
    return out


def load(work):
    raw = safe_read(work / MANIFEST)
    if raw is None:
        return None
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):
        return {}
    return data if isinstance(data, dict) else {}


def present(work):
    return (work / MANIFEST).is_file() and not (work / MANIFEST).is_symlink()


def _text(v, n):
    return isinstance(v, str) and 0 < len(v.strip()) <= n


def validate(work):
    """Devuelve (errores, avisos, manifiesto). Sin errores, la documentación es ejecutable."""
    errors, warnings = [], []

    def items(obj, key, prefix="", *, strings=False):
        value = obj.get(key, [])
        if not isinstance(value, list):
            errors.append(f"{prefix}{key} debe ser una lista.")
            return []
        if strings and not all(isinstance(item, str) for item in value):
            errors.append(f"{prefix}{key} solo admite textos.")
            return []
        return value

    m = load(work)
    if m is None:
        return [f"Falta {MANIFEST}."], [], None
    if not m:
        return [f"{MANIFEST} no es un objeto JSON válido."], [], None
    if m.get("contract") != CONTRACT:
        errors.append(f'"contract" debe ser "{CONTRACT}".')
    project = m.get("project") if isinstance(m.get("project"), dict) else {}
    if not _text(project.get("name"), 120):
        errors.append("project.name es obligatorio.")
    if not _text(project.get("goal"), 4000):
        errors.append("project.goal es obligatorio.")
    if not _text(project.get("check"), 1000):
        errors.append("project.check es obligatorio: comando que verifica todo el proyecto sin Internet.")

    texts = {}
    for key, rel in DOCS.items():
        body = safe_read(work / rel)
        if body is None or len(body.strip()) < 80:
            errors.append(f"Falta {rel} o está casi vacío.")
        texts[key] = body or ""
    for key, rel in OPTIONAL.items():
        texts[key] = safe_read(work / rel) or ""

    reqs = m.get("requirements")
    req_ids = {}
    if not isinstance(reqs, list) or not reqs:
        errors.append("requirements debe ser una lista no vacía.")
        reqs = []
    found = sections(texts["requirements"])
    for r in reqs:
        rid = r.get("id") if isinstance(r, dict) else None
        if not isinstance(rid, str) or not REQ.fullmatch(rid):
            errors.append(f"requirements: identificador no válido: {str(rid)[:20]} (usa RF-001 o RNF-001).")
            continue
        if rid in req_ids:
            errors.append(f"Requisito repetido: {rid}.")
        req_ids[rid] = r
        if not _text(r.get("title"), 200):
            errors.append(f"{rid} necesita title.")
        if r.get("priority", "must") not in ("must", "should", "could"):
            errors.append(f"{rid}: priority debe ser must, should o could.")
        if rid not in found:
            errors.append(f"{rid} no tiene sección propia en {DOCS['requirements']} (### {rid} · Título).")

    decisions = items(m, "decisions")
    decision_ids = set()
    arch = sections(texts["architecture"])
    for d in decisions:
        did = d.get("id") if isinstance(d, dict) else None
        if not isinstance(did, str) or not DEC.fullmatch(did):
            errors.append(f"decisions: identificador no válido: {str(did)[:20]}.")
        elif did in decision_ids:
            errors.append(f"decisions: identificador repetido: {did}.")
        elif did not in arch:
            errors.append(f"{did} no tiene sección propia en {DOCS['architecture']}.")
        else:
            decision_ids.add(did)
    if not decisions:
        warnings.append("No hay decisiones técnicas registradas (DEC-001…).")

    milestones = set()
    for row in items(m, "milestones"):
        mid = row.get("id") if isinstance(row, dict) else None
        if not isinstance(mid, str) or not MILESTONE.fullmatch(mid):
            errors.append(f"milestones: identificador no válido: {str(mid)[:20]}.")
        elif mid in milestones:
            errors.append(f"milestones: identificador repetido: {mid}.")
        else:
            milestones.add(mid)

    for a in items(m, "assets"):
        if not isinstance(a, dict) or not _text(a.get("path"), 300):
            errors.append("Cada recurso de assets necesita path.")
            continue
        path = inside(work, a["path"])
        if path is None:
            errors.append(f"Ruta de recurso no válida: {a['path'][:80]}.")
        elif a.get("source") in ("generated", "svg", "file") and not path.is_file():
            errors.append(f"El recurso {a['path'][:80]} figura como creado pero no existe.")

    tasks = m.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        errors.append("tasks debe ser una lista no vacía.")
        tasks = []
    if len(tasks) > LIMIT:
        errors.append(f"Como máximo {LIMIT} tareas.")
        return errors, warnings, m
    ids = []
    plan = sections(texts["tasks"])
    covered = set()
    for t in tasks:
        tid = t.get("id") if isinstance(t, dict) else None
        if not isinstance(tid, str) or not TASK.fullmatch(tid):
            errors.append(f"tasks: identificador no válido: {str(tid)[:20]} (usa T001).")
            continue
        if tid in ids:
            errors.append(f"Tarea repetida: {tid}.")
        ids.append(tid)
        if not _text(t.get("title"), 200):
            errors.append(f"{tid} necesita title.")
        accept = t.get("accept")
        if not isinstance(accept, list) or not accept or not all(_text(x, 700) for x in accept):
            errors.append(f"{tid}: accept debe ser una lista de criterios verificables.")
        if not isinstance(t.get("check", ""), str) or not _text(t.get("check") or project.get("check"), 1000):
            errors.append(f"{tid}.check debe ser un comando de comprobación válido.")
        w = t.get("weight", 1)
        if type(w) is not int or not 1 <= w <= 8:
            errors.append(f"{tid}: weight debe ser un entero entre 1 y 8.")
        if "requirements" not in t:
            errors.append(f"{tid}: requirements debe ser una lista.")
        for r in items(t, "requirements", f"{tid}.", strings=True):
            if r not in req_ids:
                errors.append(f"{tid} referencia un requisito inexistente: {str(r)[:20]}.")
            covered.add(r)
        for d in items(t, "decisions", f"{tid}.", strings=True):
            if d not in decision_ids:
                errors.append(f"{tid} referencia una decisión inexistente: {str(d)[:20]}.")
        mid = t.get("milestone", "")
        if not isinstance(mid, str) or (mid and mid not in milestones):
            errors.append(f"{tid}.milestone: hito no válido: {str(mid)[:20]}.")
        for f in items(t, "files", f"{tid}.", strings=True):
            if inside(work, f) is None:
                errors.append(f"{tid}: ruta no válida en files: {str(f)[:80]}.")
        if tid not in plan:
            warnings.append(f"{tid} no tiene sección en {DOCS['tasks']}.")
    known = set(ids)
    graph = {}
    for t in tasks:
        if not isinstance(t, dict) or not isinstance(t.get("id"), str) or t["id"] not in known:
            continue
        deps = items(t, "depends", t["id"] + ".", strings=True)
        for d in deps:
            if d not in known:
                errors.append(f"{t['id']} depende de una tarea inexistente: {str(d)[:20]}.")
            if d == t["id"]:
                errors.append(f"{t['id']} depende de sí misma.")
        graph[t["id"]] = [d for d in deps if d in known and d != t["id"]]
    cycle = find_cycle(graph)
    if cycle:
        errors.append("Ciclo de dependencias: " + " → ".join(cycle) + ".")
    for rid, r in req_ids.items():
        if rid not in covered:
            msg = f"{rid} no está cubierto por ninguna tarea."
            (errors if r.get("priority", "must") == "must" else warnings).append(msg)
    done = m.get("done") if isinstance(m.get("done"), dict) else {}
    if not _text(done.get("definition"), 4000):
        errors.append("done.definition es obligatorio: definición verificable de proyecto terminado.")
    if "check" in done and done["check"] != "" and not _text(done["check"], 1000):
        errors.append("done.check debe ser un comando de verificación.")
    return errors, warnings, m


def find_cycle(graph):
    state = {}

    def visit(n, path):
        state[n] = 1
        for d in graph.get(n, []):
            if state.get(d) == 1:
                return path[path.index(d) :] + [d] if d in path else [n, d]
            if not state.get(d):
                found = visit(d, path + [d])
                if found:
                    return found
        state[n] = 2
        return None

    for n in graph:
        if not state.get(n):
            found = visit(n, [n])
            if found:
                return found
    return None


def fingerprints(work, m):
    """Contrato comprobado por tarea, incluidas sus dependencias transitivas."""
    def digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()

    def index(rel):
        return {key: digest(body) for key, body in sections(safe_read(work / rel)).items()}

    text = index(DOCS["requirements"]) | index(DOCS["architecture"]) | index(OPTIONAL["design"])
    plan = index(DOCS["tasks"])
    refs = {r["id"]: digest((r, text.get(r["id"]))) for r in m["requirements"] + m.get("decisions", [])}
    project = m["project"]
    tasks_by_id = {t["id"]: t for t in m["tasks"]}
    result = {}

    def visit(tid):
        if tid not in result:
            t = tasks_by_id[tid]
            deps = {d: visit(d) for d in t.get("depends", [])}
            used = {r: refs[r] for r in t["requirements"] + t.get("decisions", [])}
            result[tid] = digest((
                tid, t["title"], t["accept"], t.get("check") or project["check"],
                t.get("files", []), bool(t.get("visual")), plan.get(tid), used, deps,
            ))
        return result[tid]

    for tid in tasks_by_id:
        visit(tid)
    result["AUDIT"] = digest((project, m["done"], m.get("assets", []), refs, result))
    return result


def tasks(m, *, adopt=False):
    """Tareas de Custodia a partir de un manifiesto validado, más la auditoría final."""
    project = m["project"]
    out = []
    for t in m["tasks"]:
        accept = "\n".join("- " + x.strip() for x in t["accept"])
        out.append(
            dict(
                id=t["id"],
                title=t["title"].strip()[:280],
                accept=accept[:2800],
                check=(t.get("check") or "").strip()[:1000],
                weight=t.get("weight", 1),
                deps=list(t.get("depends") or []),
                refs=list(t.get("requirements") or []) + list(t.get("decisions") or []),
                files=[str(f)[:200] for f in (t.get("files") or [])][:30],
                milestone=t.get("milestone") or "",
                visual=bool(t.get("visual")),
                done=adopt and t.get("done") is True,
            )
        )
    done = m["done"]
    musts = [r["id"] for r in m["requirements"] if r.get("priority", "must") == "must"]
    out.append(
        dict(
            id="AUDIT",
            title="Auditoría final del producto completo",
            accept=(done["definition"].strip() + "\nRequisitos obligatorios: " + ", ".join(musts))[:2800],
            check=(done.get("check") or project["check"]).strip()[:1000],
            weight=max(1, round(sum(t["weight"] for t in out) * 0.05)),
            deps=[t["id"] for t in out],
            refs=musts[:40],
            files=[],
            milestone="",
            visual=any(t["visual"] for t in out),
            done=False,
            audit=True,
        )
    )
    return out


def context(work, task, limit=9000, dedupe=False):
    """Solo las secciones de especificación que cita la tarea, no la documentación entera.

    Con dedupe conserva la primera aparición de cada bloque idéntico, antes de aplicar el límite."""
    refs = list(task.get("refs") or [])
    if not refs and not task.get("id", "").startswith("T"):
        return ""
    blocks = []
    pool = {}
    for key in ("requirements", "architecture", "design"):
        rel = DOCS.get(key) or OPTIONAL.get(key)
        pool.update(sections(safe_read(work / rel) or ""))
    own = sections(safe_read(work / DOCS["tasks"]) or "").get(task["id"])
    if own:
        blocks.append(own)
    for r in refs:
        if r in pool:
            blocks.append(pool[r])
    if dedupe:
        blocks = list(dict.fromkeys(blocks))
    text = "\n\n".join(blocks)
    if len(text) > limit:
        text = text[:limit] + "\n[…recortado: consulta el documento completo si lo necesitas]"
    return text


SCHEMA = r"""{
  "contract": "custodia-sdd/1",
  "project": {
    "name": "Duración",
    "goal": "Mostrar tiempos en minutos y segundos en una aplicación de cronometraje.",
    "stack": ["Python 3.11", "unittest"],
    "check": "python3 -m unittest -v test_duracion",
    "display": false
  },
  "requirements": [
    {"id": "RF-001", "kind": "functional", "title": "Formatear segundos enteros", "priority": "must"},
    {"id": "RNF-001", "kind": "non-functional", "title": "Usar solo la biblioteca estándar", "priority": "should"}
  ],
  "decisions": [{"id": "DEC-001", "title": "Separar minutos y segundos con divmod"}],
  "milestones": [{"id": "M1", "title": "Conversión de tiempos"}],
  "assets": [],
  "tasks": [
    {
      "id": "T001",
      "title": "Implementar duracion.formatear y probar los límites",
      "milestone": "M1",
      "requirements": ["RF-001", "RNF-001"],
      "decisions": ["DEC-001"],
      "depends": [],
      "weight": 2,
      "files": ["duracion.py", "test_duracion.py"],
      "accept": [
        "Para 0, 65 y 3601 segundos devuelve 00:00, 01:05 y 60:01 respectivamente.",
        "Un entero negativo produce ValueError. Las pruebas funcionan sin instalar paquetes."
      ],
      "check": "python3 -m unittest -v test_duracion.Formato.test_limites test_duracion.Formato.test_negativos",
      "visual": false
    }
  ],
  "done": {
    "definition": "La función devuelve mm:ss con minutos sin límite y al menos dos dígitos por campo. Rechaza los negativos.",
    "check": "python3 -m unittest -v test_duracion && python3 -c \"from duracion import formatear as f; assert f(6000) == '100:00'\""
  }
}"""


def authoring_prompt(project, request, agent, errors=(), images=False):
    """Encargo para Claude Code, Codex u OpenCode: estructura exacta y reglas del contrato."""
    art = (
        "Si el producto necesita recursos gráficos (sprites, texturas, iconos, fondos, ilustraciones), "
        "GENÉRALOS con tu herramienta de generación de imágenes, cópialos a /work/assets/ con nombres "
        "estables y regístralos en assets con source \"generated\". Respeta un estilo coherente descrito en "
        "spec/design.md (paleta, tamaños en píxeles, transparencias)."
        if images
        else "Si el producto necesita recursos gráficos, crea en /work/assets/ los que puedas como SVG "
        "(source \"svg\") y especifica el resto en spec/design.md con tamaño, estilo y uso, con "
        "source \"pending\": el implementador los creará de forma procedimental o como SVG."
    )
    fix = ""
    if errors:
        fix = (
            "\n\nVALIDACIÓN FALLIDA. Custodia comprobó la documentación y encontró estos problemas. "
            "Corrígelos todos sin rehacer lo que ya es correcto:\n" + "\n".join("- " + e for e in errors[:60])
        )
    return f"""Eres el arquitecto de especificaciones de Custodia ({agent}). Tu trabajo es documentar por completo el
proyecto descrito abajo siguiendo Spec-Driven Development, para que un modelo local con
herramientas (leer, editar, shell) lo implemente durante muchas horas sin supervisión humana y sin poder
preguntarte nada. No implementes el producto: escribe la especificación, el plan y los recursos.

Trabajas en /work, el repositorio del proyecto. Git lo gestiona Custodia: no hagas commits.
Si /work ya contiene documentación de un intento anterior (quizá de otro agente), léela, consérvala
si es correcta y complétala: no empieces de cero.
Si quieres comprobar algo con código (fórmulas, APIs, rendimiento), hazlo en /tmp: no dejes prototipos,
código de producto ni carpetas auxiliares en /work. En /work solo van la documentación y los recursos.

PETICIÓN DEL USUARIO
{request.strip()}

Nombre del proyecto: {project["name"]}

ARCHIVOS DEL CONTRATO {CONTRACT}
Cada Markdown obligatorio debe tener al menos 80 caracteres de contenido.
- AGENTS.md: instrucciones para el implementador. Cómo está organizada la especificación, convenciones de
  código, comandos de instalación, prueba y ejecución, y la regla de trabajar solo en la tarea asignada.
- spec/overview.md: visión, usuarios, alcance y fuera de alcance, glosario, riesgos y "Definición de terminado".
- spec/requirements.md: una sección por requisito con encabezado exacto "### RF-001 · Título" o
  "### RNF-001 · Título": descripción, reglas, casos límite y criterios de aceptación CA-xxx observables.
- spec/architecture.md: stack con versiones, estructura de carpetas, módulos y sus contratos (tipos,
  funciones, eventos, formatos de datos) y decisiones "### DEC-001 · Título" con contexto, decisión y
  alternativas descartadas.
- spec/testing.md: estrategia de pruebas (unidad, integración, navegador o visuales si aplica), comandos
  exactos y cómo se verifica cada tipo de criterio.
- spec/tasks.md: hitos y una sección "### T001 · Título" por tarea con objetivo, pasos concretos, archivos,
  interfaces a crear o tocar, pruebas que añadir y criterios de aceptación.
- spec/design.md (si hay interfaz, juego o recursos): estilo visual, paleta, tipografía, pantallas,
  medidas, animaciones y lista de recursos gráficos.
- spec/custodia.json: manifiesto que Custodia interpreta. Adapta el ejemplo al proyecto solicitado,
  incluidos los criterios y comandos. Para cada recurso de assets indica path, purpose y source.
{SCHEMA}

REGLAS DEL PLAN
1. Tareas atómicas: cada una cabe en una sesión del modelo local (unos cientos de líneas de cambio), deja
   el proyecto compilando y con pruebas en verde, y aporta algo verificable. Prefiere 30-150 tareas
   para proyectos grandes; más pequeñas cuanto más difícil sea la parte.
2. Identificadores T001, T002… en orden de ejecución recomendado; depends solo con tareas que de verdad
   deben ir antes. weight de 1 (trivial) a 8 (muy compleja) según esfuerzo estimado.
3. accept: criterios observables y comprobables por una persona o por pruebas, nunca "funciona bien".
4. check: comando bash que falla si la tarea no está hecha. Se ejecuta SIN Internet sobre una copia
   del directorio de trabajo sin .custodia, así que T001 debe preparar las dependencias en el proyecto
   (node_modules, .venv…) si hacen falta. Incluye pruebas reales de la tarea además de la compilación.
5. Cada requisito "must" debe estar cubierto por al menos una tarea (campo requirements).
6. visual: true en tareas con resultado visible (interfaz, render, juego); su revisión usará navegador
   y capturas. Pon project.display a true si hacen falta navegador o WebGL. Diseña las pruebas para usar
   CUSTODIA_SCREENSHOTS_DIR para capturas de diagnóstico cuando exista y un directorio temporal propio
   fuera de Custodia. Conserva los recursos del producto y las referencias visuales en sus rutas previstas.
7. Nada de secretos, cuentas externas, pagos ni servicios que el implementador no pueda usar sin
   credenciales. Prefiere bibliotecas maduras y documentadas. El acceso a Context7 es opcional.
8. El encargo del implementador incluye su tarea y las secciones que cite (requirements, decisions).
   Haz cada sección autosuficiente y precisa con nombres de archivos, firmas, formatos y valores concretos.

RECURSOS GRÁFICOS
{art}

ANTES DE TERMINAR
Relee el manifiesto: JSON válido, todos los identificadores definidos y referenciados existen, sin ciclos
de dependencias y con todos los requisitos "must" cubiertos. Custodia validará esto automáticamente y te
devolverá los errores si los hay. Termina con un resumen breve de lo creado.{fix}"""


def progress_file(work, rel):
    """Porcentaje de casillas marcadas en un archivo Markdown del proyecto (modo vigilancia)."""
    path = inside(work, rel) if rel else None
    text = safe_read(path, 2000000) if path else None
    if not text:
        return None
    done = len(re.findall(r"^\s*[-*] \[[xX]\]", text, re.M))
    total = done + len(re.findall(r"^\s*[-*] \[ \]", text, re.M))
    return dict(done=done, total=total) if total else None
