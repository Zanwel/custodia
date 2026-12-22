"""Comprobaciones de la documentación y de los artefactos SDD de Custodia (SPEC-005).

Cada comprobación recibe la raíz de un árbol y la lista de sus archivos versionados, y devuelve una
lista de incidencias. La clase Repository las ejecuta sobre el repositorio y la clase Detection sobre
árboles temporales con un defecto cada vez. Los formatos interpretados están en specs/workflow.md.

Solo se leen archivos versionados. Se descartan los enlaces simbólicos, las carpetas ocultas,
CLAUDE.local.md y los informes privados docs/auditoria-*.md antes de abrir ningún archivo.
"""

import ast
import posixpath
import re
import shutil
import subprocess
import tempfile
import unicodedata
import unittest
from unittest import mock
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

BASE = Path(__file__).resolve().parents[1]

SPEC_STATES = ("DRAFT", "IN_SPEC_REVIEW", "CHANGES_REQUESTED", "READY", "IN_PROGRESS", "IN_FINAL_REVIEW",
               "VERIFIED", "BLOCKED", "CANCELLED", "SUPERSEDED")
TASK_STATES = ("PENDING", "READY", "IN_PROGRESS", "IMPLEMENTED", "IN_QA", "CHANGES_REQUESTED", "VERIFIED",
               "BLOCKED")
LEGACY_STATES = ("LEGACY", "DRAFT", "CANCELLED", "SUPERSEDED")
TYPES = ("Funcionalidad", "Corrección", "Refactorización", "Arquitectura", "Seguridad", "Documentación",
         "Proceso")
PRIORITIES = ("MUST", "SHOULD", "MAY")
VERDICTS = ("APPROVED", "CHANGES_REQUESTED", "BLOCKED")
ADR_STATES = ("PROPOSED", "ACCEPTED", "SUPERSEDED", "DEPRECATED")
NEEDS_ARTIFACTS = ("IN_SPEC_REVIEW", "CHANGES_REQUESTED", "READY", "IN_PROGRESS", "IN_FINAL_REVIEW",
                   "VERIFIED")
NEEDS_SPEC_REVIEW = ("READY", "IN_PROGRESS", "IN_FINAL_REVIEW", "VERIFIED")
BEFORE_IMPLEMENTATION = ("DRAFT", "IN_SPEC_REVIEW", "CHANGES_REQUESTED", "READY")
EXTRA_HEADER = {"BLOCKED": "Bloqueo", "SUPERSEDED": "Sustituida por", "CANCELLED": "Cancelación"}
MANDATORY = ("spec.md", "plan.md", "tasks.md", "analysis.md", "checklists/requirements.md")
HEADER_FIELDS = ("Identificador", "Estado", "Tipo", "Creada", "Dependencias", "Relacionadas", "Incremento",
                 "Versión")
TASK_FIELDS = ("Estado", "Requisitos", "Criterios asociados", "Dependencias", "Archivos", "Implementación",
               "Aceptación", "Validación", "Evidencias", "Commit", "QA")
REVIEW_FIELDS = ("Especificación", "Alcance", "Fecha", "Revisor", "Modelo", "Documentos evaluados",
                 "Commit revisado")
RETIRED_FILES = ("constitution.md", "docs/operacion.md", "docs/entorno.md", "docs/sdd.md", "docs/validacion.md")
RETIRED_TEXT = re.compile(r"docs/propuestas|(?<![\w-])(?:operacion|entorno|validacion|sdd)\.md")
ROOT_CONSTITUTION = re.compile(r"(?<![\w/.-])constitution\.md")
RETIRED_ALLOWED = ("CHANGELOG.md", "specs/005-sdd-foundation/", "borradores/")
README_EXEMPT = {"README.md", "README.en.md", "docs/panel.png", "docs/panel.en.png"}
TEMPLATES = {
    "spec-template.md": ("Contexto", "Problema", "Motivación", "Objetivos", "Alcance", "Fuera de alcance",
                         "Comportamiento existente relevante", "Historias de usuario", "Requisitos funcionales",
                         "Requisitos no funcionales", "Invariantes", "Casos límite", "Escenarios de error",
                         "Criterios de aceptación", "Compatibilidad", "Aclaraciones", "Suposiciones",
                         "Criterios de éxito"),
    "plan-template.md": ("Resumen técnico", "Contexto arquitectónico", "Comprobación de la constitución",
                         "Componentes afectados", "Diseño propuesto", "Flujo de datos", "Interfaces y contratos",
                         "Archivos relevantes", "Dependencias", "Alternativas consideradas",
                         "Estrategia de implementación", "Estrategia de pruebas", "Seguridad", "Privacidad",
                         "Rendimiento", "Concurrencia", "Persistencia", "Recuperación", "Compatibilidad",
                         "Migraciones", "Rollback", "Riesgos"),
    "tasks-template.md": ("Orden y paralelismo",),
    "research-template.md": ("Preguntas investigadas", "Alternativas", "Evidencias", "Fuentes", "Decisión",
                             "Justificación", "Riesgos pendientes"),
    "data-model-template.md": ("Entidades", "Relaciones", "Restricciones", "Esquemas", "Validaciones",
                               "Transiciones de estado", "Migraciones", "Integridad"),
    "quickstart-template.md": ("Preparación", "Pasos", "Resultado esperado", "Límites y cierre"),
    "checklist-template.md": ("Claridad", "Consistencia", "Completitud", "Viabilidad", "Verificabilidad"),
    "analysis-template.md": ("Cobertura", "Consistencia entre artefactos", "Dependencias", "Hallazgos",
                             "Resultado"),
    "review-template.md": ("Comprobaciones ejecutadas", "Hallazgos", "Limitaciones"),
}
INSTANCE = {"spec.md": "spec-template.md", "plan.md": "plan-template.md", "tasks.md": "tasks-template.md",
            "analysis.md": "analysis-template.md", "checklists/requirements.md": "checklist-template.md",
            "reviews/spec-review.md": "review-template.md"}
ADR_FIELDS = ("Identificador", "Fecha", "Estado", "Especificaciones relacionadas")
ADR_SECTIONS = ("Contexto", "Decisión", "Alternativas", "Justificación", "Consecuencias", "Riesgos")

FENCE = re.compile(r"^\s*(```|~~~)")
HIDDEN_MARKDOWN = re.compile(
    r"<!--.*?(?:-->|\Z)"
    r"|^[ \t]*(?P<fence>(?P<marker>[`~])(?P=marker){2,})[^\n]*\n"
    r".*?(?:^[ \t]*(?P=fence)(?P=marker)*[ \t]*(?=\n|\Z)|\Z)"
    r"|(?P<inline>(?<![`\\])(?P<ticks>`+)(?!`)"
    r"(?:(?!\n[ \t]*(?:\n|#{1,6}[ \t]|```|~~~)).)*?(?<!`)(?P=ticks)(?!`))",
    re.M | re.S,
)
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
CODE_SPAN = re.compile(r"`[^`]*`")
MD_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
ATTR = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"']+)["']""")
ANCHOR_TAG = re.compile(r"""<a\s+(?:id|name)\s*=\s*["']([^"']+)["']""")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)
SHA = re.compile(r"\b[0-9a-f]{7,40}\b")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
SEMVER_COMPONENT = r"(?:0|[1-9][0-9]*)"
SEMVER = re.compile(rf"{SEMVER_COMPONENT}(?:\.{SEMVER_COMPONENT}){{2}}")
VERSION_HEADING = re.compile(rf"({SEMVER.pattern}) · ({DATE.pattern})")
VERSION_BASE = "2.0.0"
HISTORY = {"SPEC-001": "2.1.0", "SPEC-002": "2.2.0", "SPEC-003": "2.2.0"}
NONCANONICAL_HEADING = re.compile(r"^(?: {1,3}##[ \t]+\S|##\t[ \t]*\S)[^\n]*", re.M)
INCREMENTS = ("PATCH", "MINOR", "MAJOR")
MINOR_TYPES = {"Funcionalidad", "Arquitectura"}
VERSION_REQUIRED = {"IN_FINAL_REVIEW", "VERIFIED"}
VERSION_PENDING = {"DRAFT", "CANCELLED"}
RELEASE_REFS = re.compile(r"SPEC-[0-9]{3,}(?:, SPEC-[0-9]{3,})*")
DEF = re.compile(r"^- \*\*(SPEC-(\d{3,})-(FR|NFR|AC)-\d{3,})\*\* \(([^)]*)\)", re.M)
RETIRED = re.compile(r"^- ~~(SPEC-(\d{3,})-(?:FR|NFR|AC)-\d{3,})~~ Retirado el (\d{4}-\d{2}-\d{2}): \S", re.M)
REQ = re.compile(r"SPEC-\d{3,}-N?FR-\d{3,}")
CRIT = re.compile(r"SPEC-\d{3,}-AC-\d{3,}")
TASK = re.compile(r"^### \[([ x])\] (T\d{3,}) — \S.*$")
ROW = re.compile(r"^\|\s*SPEC-(\d{3,})\s*\|(.*)\|\s*$", re.M)
FOLDER = re.compile(r"^(\d{3,})-[a-z0-9]+(?:-[a-z0-9]+)*$")
ROUND = re.compile(r"^## Ronda (\d+) · (\d{4}-\d{2}-\d{2})\s*$")
REVIEW_NAME = re.compile(r"^(spec-review|final-review|T\d{3,}-review)\.md$")
ADR_NAME = re.compile(r"^(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")


# Utilidades

def private(name):
    """Rutas que nunca se leen: carpetas ocultas, instrucciones personales e informes privados."""
    path = PurePosixPath(name)
    return (path.name == "CLAUDE.local.md" or path.match("docs/auditoria-*.md")
            or any(part.startswith(".") for part in path.parts))


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def versioned(root):
    """Archivos del índice de Git presentes en el árbol, sin enlaces simbólicos. None si no hay índice."""
    try:
        listing = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True)
    except FileNotFoundError:
        return None
    if listing.returncode:
        return None
    names = listing.stdout.decode("utf-8", "surrogateescape").split("\0")
    return sorted(n for n in names if n and not (root / n).is_symlink() and (root / n).is_file())


def readable(names):
    return [n for n in names if n.endswith(".md") and not private(n)]


def read(root, name):
    return (root / name).read_text(encoding="utf-8")


def visible(text):
    """(número, línea) de las líneas fuera de bloques de código."""
    inside = False
    for n, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            inside = not inside
        elif not inside:
            yield n, line


def slug(text):
    """Ancla de un encabezado con las reglas de GitHub."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text).replace("`", "")
    keep = (c for c in text.strip().lower() if c in " -_" or unicodedata.category(c)[0] in "LMN")
    return "".join(keep).replace(" ", "-")


def anchors(root, name, cache):
    if name not in cache:
        found, seen = set(), {}
        for _, line in visible(read(root, name)):
            m = HEADING.match(line)
            if m:
                base = slug(m.group(2))
                k = seen.get(base, 0)
                found.add(base if k == 0 else f"{base}-{k}")
                seen[base] = k + 1
            found.update(ANCHOR_TAG.findall(line))
        cache[name] = found
    return cache[name]


def headings(text):
    return [m.group(2) for _, line in visible(text) if (m := HEADING.match(line))]


def links(text):
    """(número, destino) de los enlaces e imágenes Markdown y de los atributos href y src."""
    for n, line in visible(text):
        line = CODE_SPAN.sub("", line)
        for m in MD_LINK.finditer(line):
            yield n, m.group(1)
        for m in ATTR.finditer(line):
            yield n, m.group(1)


def resolve(holder, target):
    """Ruta relativa a la raíz a la que apunta un destino local escrito en holder."""
    rel = unquote(target.partition("#")[0])
    if not rel:
        return holder
    if rel.startswith("/"):
        return None
    dest = posixpath.normpath(posixpath.join(posixpath.dirname(holder), rel))
    return None if dest == ".." or dest.startswith("../") else dest


def link_target(cell):
    m = MD_LINK.search(cell or "")
    return m.group(1) if m else None


def field(text, name):
    m = re.search(rf"^- {re.escape(name)}: *(.*?) *$", text, re.M)
    return m.group(1) if m else None


def document_text(text):
    """Texto de metadatos, sin bloques de código ni comentarios Markdown."""
    return HIDDEN_MARKDOWN.sub(lambda match: match["inline"] or "\n" * match[0].count("\n"), text)


def section_text(text, title):
    section = re.search(rf"^## {re.escape(title)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return section[1] if section else ""


def spec_header(text):
    return re.split(r"^## ", document_text(text), maxsplit=1, flags=re.M)[0]


def spec_numbers(value):
    return re.findall(r"SPEC-(\d{3,})", value or "")


# Enlaces, rutas privadas y retiradas, contenido e índices

def check_links(root, names):
    """Cada enlace local apunta a un archivo versionado o a una carpeta con archivos versionados."""
    problems, cache, files = [], {}, set(names)
    folders = {str(parent) for n in names for parent in PurePosixPath(n).parents}
    for name in readable(names):
        for n, target in links(read(root, name)):
            if SCHEME.match(target) or target.startswith("//"):
                continue
            where = f"{name}:{n}: {target}"
            dest = resolve(name, target)
            frag = unquote(target.partition("#")[2])
            if dest is None:
                problems.append(f"{where} sale del repositorio")
            elif dest in files:
                if frag and dest.endswith(".md") and not private(dest) and frag not in anchors(root, dest, cache):
                    problems.append(f"{where} ancla inexistente")
            elif dest in folders:
                if frag:
                    problems.append(f"{where} ancla sobre una carpeta")
            elif (root / dest).exists():
                problems.append(f"{where} no está versionado")
            else:
                problems.append(f"{where} no existe")
    return problems


def check_private(names):
    """Ninguna ruta privada está en el índice. Se detecta por el nombre, sin abrir el archivo."""
    return [f"{n}: ruta privada en el índice de Git" for n in names
            if PurePosixPath(n).name == "CLAUDE.local.md" or PurePosixPath(n).match("docs/auditoria-*.md")]


def check_retired(root, names):
    """Las rutas retiradas no existen ni se mencionan fuera del registro de la migración."""
    problems = [f"{name} debería haberse retirado" for name in RETIRED_FILES if name in names]
    for name in readable(names):
        if name.startswith(RETIRED_ALLOWED):
            continue
        for n, line in enumerate(read(root, name).splitlines(), 1):
            line = ATTR.sub("", MD_LINK.sub("]()", line))
            hits = RETIRED_TEXT.findall(line)
            if not name.startswith("specs/"):
                hits += ROOT_CONSTITUTION.findall(line)
            problems += [f"{name}:{n}: menciona la ruta retirada {hit}" for hit in hits]
    return problems


def check_content(root, names):
    """Cada Markdown tiene al menos tres líneas con contenido. CLAUDE.md solo importa AGENTS.md."""
    problems = []
    for name in readable(names):
        lines = [line.strip() for line in read(root, name).splitlines() if line.strip()]
        if name == "CLAUDE.md":
            if lines != ["@AGENTS.md"]:
                problems.append("CLAUDE.md: debe contener solo la importación @AGENTS.md")
        elif len(lines) < 3:
            problems.append(f"{name}: menos de tres líneas con contenido")
    return problems


def check_docs_index(root, names):
    """docs/README.md enlaza cada documento de docs/ y docs/adr/README.md cada ADR."""
    problems = []
    has_adr = any(n.startswith("docs/adr/") for n in names)
    for index, scope in (("docs/README.md", "docs/"), ("docs/adr/README.md", "docs/adr/")):
        if scope == "docs/adr/" and not has_adr:
            continue
        if index not in names:
            problems.append(f"falta {index}")
            continue
        linked = {resolve(index, t) for _, t in links(read(root, index)) if not SCHEME.match(t)}
        for name in readable(names):
            adr = name.startswith("docs/adr/") and name != "docs/adr/README.md"
            if not name.startswith(scope) or name == index or (scope == "docs/" and adr):
                continue
            if name not in linked:
                problems.append(f"{index} no enlaza {name}")
    return problems


def check_adr(root, names):
    """El procedimiento de ADR enumera sus estados y cada ADR, incluida la plantilla, tiene sus campos."""
    adr = sorted(n for n in names if n.startswith("docs/adr/") and n.endswith(".md"))
    if not adr:
        return []
    problems = []
    if "docs/adr/README.md" in names:
        text = read(root, "docs/adr/README.md")
        problems += [f"docs/adr/README.md: falta el estado {s}" for s in ADR_STATES if s not in text]
    if "docs/adr/0000-template.md" not in names:
        problems.append("falta docs/adr/0000-template.md")
    seen = {}
    for name in adr:
        filename = PurePosixPath(name).name
        if filename == "README.md":
            continue
        m = ADR_NAME.match(filename)
        if not m:
            problems.append(f"{name}: nombre de ADR no válido")
            continue
        text = read(root, name)
        template = m.group(1) == "0000"
        problems += [f"{name}: falta el campo {f}" for f in ADR_FIELDS if field(text, f) is None]
        sections = headings(text)
        problems += [f"{name}: falta el apartado {s}" for s in ADR_SECTIONS if s not in sections]
        if not text.startswith("# "):
            problems.append(f"{name}: falta el título")
        ident = field(text, "Identificador")
        if not template and ident != f"ADR-{m.group(1)}":
            problems.append(f"{name}: el identificador no coincide con el archivo")
        state = field(text, "Estado")
        if state is not None and state not in ADR_STATES:
            problems.append(f"{name}: estado no válido {state}")
        if m.group(1) in seen:
            problems.append(f"{name}: número repetido con {seen[m.group(1)]}")
        seen[m.group(1)] = name
    return problems


def readme_shape(root, name):
    text = read(root, name)
    sections = sum(1 for _, line in visible(text) if re.match(r"^##\s", line))
    targets = set()
    for _, target in links(text):
        if SCHEME.match(target) or target.startswith("#"):
            continue
        dest = resolve(name, target)
        if dest in README_EXEMPT:
            continue
        frag = target.partition("#")[2]
        targets.add(f"{dest}#{unquote(frag)}" if frag else str(dest))
    return sections, targets


def check_readmes(root, names):
    """Ambos README tienen las mismas secciones de segundo nivel y los mismos destinos internos."""
    missing = [n for n in ("README.md", "README.en.md") if n not in names]
    if missing:
        return [f"falta {n}" for n in missing]
    es, en = readme_shape(root, "README.md"), readme_shape(root, "README.en.md")
    problems = []
    if es[0] != en[0]:
        problems.append(f"README.md y README.en.md tienen {es[0]} y {en[0]} secciones de segundo nivel")
    problems += [f"solo README.md enlaza {t}" for t in sorted(es[1] - en[1])]
    problems += [f"solo README.en.md enlaza {t}" for t in sorted(en[1] - es[1])]
    return problems


# Especificaciones, tareas y revisiones

def parse_tasks(text):
    """{TNNN: [(marcada, cuerpo), …]} y la lista de encabezados de tarea mal formados."""
    tasks, bad, current = {}, [], None
    for _, line in visible(text):
        if line.startswith("## ") or line.startswith("### "):
            current = None
            m = TASK.match(line)
            if m:
                current = [m.group(1) == "x", ""]
                tasks.setdefault(m.group(2), []).append(current)
            elif line.startswith("### ["):
                bad.append(line)
        elif current is not None:
            current[1] += line + "\n"
    return {tid: [tuple(e) for e in entries] for tid, entries in tasks.items()}, bad


def review_rounds(text):
    """[(número, fecha, texto de la ronda)] en el orden del informe."""
    parts = re.split(r"^(?=## Ronda )", text, flags=re.M)[1:]
    out = []
    for part in parts:
        m = ROUND.match(part.splitlines()[0])
        out.append((int(m.group(1)) if m else None, m.group(2) if m else None, part))
    return out


def reviewed_commit(part):
    value = field(part, "Commit revisado")
    return value.strip("`") if value is not None else None


def check_review(text, label, num):
    """Rondas consecutivas, campos completos y una línea final de veredicto. Devuelve el último veredicto."""
    problems, verdict, numbers = [], None, []
    rounds = review_rounds(text)
    if not rounds:
        return [f"{label}: no tiene rondas"], None
    for index, (n, _, part) in enumerate(rounds):
        if n is None:
            problems.append(f"{label}: encabezado de ronda no válido")
            continue
        numbers.append(n)
        where = f"{label}, ronda {n}"
        problems += [f"{where}: falta el campo {f}" for f in REVIEW_FIELDS if field(part, f) is None]
        spec = field(part, "Especificación")
        if spec is not None and not re.match(r"SPEC-\d{3,}\b", spec):
            problems.append(f"{where}: especificación no válida")
        elif spec is not None and index == len(rounds) - 1 and not re.match(rf"SPEC-{num}\b", spec):
            problems.append(f"{where}: la especificación no es SPEC-{num}")
        commit = reviewed_commit(part)
        if commit is not None and not SHA.fullmatch(commit):
            problems.append(f"{where}: commit revisado no válido")
        last = [line for line in part.splitlines() if line.strip()][-1]
        m = re.match(r"^- Veredicto: *(\S+) *$", last)
        if not m or m.group(1) not in VERDICTS:
            problems.append(f"{where}: no termina con un veredicto válido")
            verdict = None
        else:
            verdict = m.group(1)
    if numbers != list(range(1, len(numbers) + 1)):
        problems.append(f"{label}: rondas ausentes o no consecutivas")
    return problems, verdict


def check_specs(root, names):
    """Índice, carpetas, cabeceras, identificadores, cobertura, tareas, revisiones y aprobaciones."""
    problems, folders, numbers, rows = [], {}, {}, {}
    for name in names:
        parts = name.split("/")
        if parts[0] == "specs" and len(parts) > 2 and parts[1] != "templates":
            folders.setdefault(parts[1], set()).add("/".join(parts[2:]))
    for folder in sorted(folders):
        m = FOLDER.match(folder)
        if not m:
            problems.append(f"specs/{folder}: nombre de carpeta no válido")
        elif m.group(1) in numbers:
            problems.append(f"specs/{folder}: número repetido con specs/{numbers[m.group(1)]}")
        else:
            numbers[m.group(1)] = folder
    if "specs/index.md" not in names:
        return problems + ["falta specs/index.md"]
    for num, rest in ROW.findall(read(root, "specs/index.md")):
        cells = [c.strip() for c in rest.split("|")]
        if len(cells) != 6:
            problems.append(f"index.md: la fila SPEC-{num} no tiene 7 columnas")
        elif num in rows:
            problems.append(f"index.md: SPEC-{num} aparece dos veces")
        else:
            rows[num] = dict(zip(("nombre", "estado", "tipo", "deps", "spec", "final"), cells))
    problems += [f"index.md: falta SPEC-{num}" for num in sorted(set(numbers) - set(rows))]
    problems += [f"index.md: SPEC-{num} no tiene carpeta" for num in sorted(set(rows) - set(numbers))]
    for num, row in sorted(rows.items()):
        if row["deps"] != "ninguna" and not spec_numbers(row["deps"]):
            problems.append(f"index.md: SPEC-{num} tiene dependencias no válidas")
        problems += [f"index.md: SPEC-{num} depende de SPEC-{d}, que no existe"
                     for d in spec_numbers(row["deps"]) if d not in rows]
        if row["tipo"] not in TYPES:
            problems.append(f"index.md: SPEC-{num} tiene un tipo no válido")
        folder = numbers.get(num)
        if folder is None:
            continue
        own = folders[folder]
        target = resolve("specs/index.md", link_target(row["spec"]) or "")
        if "spec.md" in own:
            if target != f"specs/{folder}/spec.md":
                problems.append(f"index.md: SPEC-{num} no enlaza specs/{folder}/spec.md")
            problems += check_spec(root, folder, own, num, row, set(rows))
        else:
            if "spec/custodia.json" not in own:
                problems.append(f"specs/{folder}: no tiene spec.md ni manifiesto legado")
            elif row["estado"] not in LEGACY_STATES:
                problems.append(f"specs/{folder}: estado {row['estado']} no válido para el formato legado")
            if not (target or "").startswith(f"specs/{folder}/") or target.split("/", 2)[2] not in own:
                problems.append(f"index.md: SPEC-{num} no enlaza un documento de specs/{folder}")
        if "reviews/final-review.md" in own:
            if resolve("specs/index.md", link_target(row["final"]) or "") != f"specs/{folder}/reviews/final-review.md":
                problems.append(f"index.md: SPEC-{num} no enlaza su revisión final")
        elif row["final"] != "—":
            problems.append(f"index.md: SPEC-{num} indica una revisión final que no existe")
    return problems


def check_header(text, label, num, known):
    header = spec_header(text)
    problems, head = [], {f: field(header, f) for f in HEADER_FIELDS}
    if not re.match(rf"# SPEC-{num} · \S", text):
        problems.append(f"{label}/spec.md: el título no es «# SPEC-{num} · Título»")
    problems += [f"{label}/spec.md: falta el campo {f}" for f, v in head.items() if v is None]
    if head["Identificador"] not in (None, f"SPEC-{num}"):
        problems.append(f"{label}/spec.md: el identificador no es SPEC-{num}")
    if head["Estado"] is not None and head["Estado"] not in SPEC_STATES:
        problems.append(f"{label}: estado no válido {head['Estado']}")
    if head["Tipo"] is not None and head["Tipo"] not in TYPES:
        problems.append(f"{label}: tipo no válido {head['Tipo']}")
    if head["Creada"] is not None and not DATE.fullmatch(head["Creada"]):
        problems.append(f"{label}: fecha de creación no válida")
    for key in ("Dependencias", "Relacionadas"):
        value = head[key]
        if value is None:
            continue
        refs = spec_numbers(value)
        if value != "ninguna" and (not refs or re.sub(r"SPEC-\d{3,}|[,\s]", "", value)):
            problems.append(f"{label}: {key} no válidas: {value}")
        problems += [f"{label}: {key} cita SPEC-{r}, que no existe" for r in refs if r not in known or r == num]
    extra = EXTRA_HEADER.get(head["Estado"])
    if extra and not field(header, extra):
        problems.append(f"{label}: {head['Estado']} sin el campo {extra}")
    problems += check_version_fields(text, label, head)
    return problems, head


def check_version_fields(text, label, head):
    problems = []
    version, state, increment, kind = (head[key] for key in ("Versión", "Estado", "Incremento", "Tipo"))
    if version is not None:
        if version != "pendiente" and not SEMVER.fullmatch(version):
            problems.append(f"{label}: Versión esperada X.Y.Z o pendiente, encontrada {version!r}")
        elif state in VERSION_REQUIRED and version == "pendiente":
            problems.append(f"{label}: {state} exige Versión numérica, encontrada pendiente")
        elif state in VERSION_PENDING and version != "pendiente":
            problems.append(f"{label}: {state} exige Versión pendiente, encontrada {version}")
    if increment is None:
        return problems
    if increment not in INCREMENTS:
        return problems + [f"{label}: Incremento esperado PATCH, MINOR o MAJOR, encontrado {increment!r}"]
    if kind not in TYPES:
        return problems
    minimum = "MINOR" if kind in MINOR_TYPES else "PATCH"
    if INCREMENTS.index(increment) < INCREMENTS.index(minimum):
        problems.append(f"{label}: Incremento mínimo {minimum} para {kind}, encontrado {increment}")
    elif increment != minimum:
        body = section_text(document_text(text), "Compatibilidad")
        fields = ["Incremento justificado"]
        if increment == "MAJOR":
            fields.append("Incompatibilidad")
        for key in fields:
            if not (field(body, key) or "").strip():
                problems.append(f"{label}: Incremento {increment} exige «- {key}:» con contenido en Compatibilidad")
    return problems


def check_spec(root, folder, own, num, row, known):
    label, base = f"specs/{folder}", f"specs/{folder}/"
    text = read(root, base + "spec.md")
    problems, head = check_header(text, label, num, known)
    state = head["Estado"]
    if row["estado"] != state:
        problems.append(f"{label}: el índice dice {row['estado']} y spec.md {state}")
    if row["tipo"] != head["Tipo"]:
        problems.append(f"{label}: el tipo del índice no coincide con spec.md")
    if set(spec_numbers(row["deps"])) != set(spec_numbers(head["Dependencias"])):
        problems.append(f"{label}: las dependencias del índice no coinciden con spec.md")

    defs = {}
    for ident, owner, kind, extra in DEF.findall(text):
        if owner != num:
            problems.append(f"{label}: {ident} no pertenece a SPEC-{num}")
        if ident in defs:
            problems.append(f"{label}: {ident} duplicado")
        defs[ident] = (kind, extra)
    retired = set()
    for ident, owner, day in RETIRED.findall(text):
        if owner != num:
            problems.append(f"{label}: {ident} no pertenece a SPEC-{num}")
        if ident in defs or ident in retired:
            problems.append(f"{label}: {ident} duplicado")
        if not DATE.fullmatch(day):
            problems.append(f"{label}: {ident} con fecha de retirada no válida")
        retired.add(ident)
    reqs = [i for i, (kind, _) in defs.items() if kind != "AC"]
    covered = set()
    for ident, (kind, extra) in defs.items():
        if kind != "AC":
            if extra not in PRIORITIES:
                problems.append(f"{label}: {ident} con prioridad no válida")
            continue
        cited = REQ.findall(extra)
        if not cited:
            problems.append(f"{label}: {ident} no cita requisitos")
        problems += [f"{label}: {ident} cita {r}, que no existe" for r in cited if r not in defs and r not in retired]
        problems += [f"{label}: {ident} cita {r}, que está retirado" for r in cited if r in retired]
        covered |= set(cited)
    needs = state in NEEDS_ARTIFACTS
    if needs:
        problems += [f"{label}: falta {a}" for a in MANDATORY if a not in own]
        if not reqs:
            problems.append(f"{label}: no define requisitos")
        problems += [f"{label}: {r} sin criterio de aceptación" for r in reqs if r not in covered]

    reviews, verdicts = sorted(n[len("reviews/"):] for n in own if n.startswith("reviews/")), {}
    tasks, bad = parse_tasks(read(root, base + "tasks.md")) if "tasks.md" in own else ({}, [])
    problems += [f"{label}/tasks.md: encabezado de tarea no válido: {line}" for line in bad]
    for name in reviews:
        m = REVIEW_NAME.match(name)
        if not m:
            problems.append(f"{label}/reviews/{name}: nombre de revisión no válido")
            continue
        issues, verdicts[name] = check_review(read(root, f"{base}reviews/{name}"), f"{label}/reviews/{name}", num)
        problems += issues
        if name.startswith("T") and name[:-len("-review.md")] not in tasks:
            problems.append(f"{label}/reviews/{name} no corresponde a ninguna tarea")
    if "spec-review.md" in reviews and state == "DRAFT":
        problems.append(f"{label}: revisión de especificación antes de su fase")
    has_previous_version = state not in VERSION_PENDING and SEMVER.fullmatch(head["Versión"] or "")
    if "final-review.md" in reviews and state in BEFORE_IMPLEMENTATION and not has_previous_version:
        problems.append(f"{label}: auditoría final antes de su fase")
    if state in NEEDS_SPEC_REVIEW and verdicts.get("spec-review.md") != "APPROVED":
        problems.append(f"{label}: {state} sin revisión de especificación APPROVED")

    used, required, states, deps_of = set(), set(), {}, {}
    for tid, entries in tasks.items():
        where = f"{label}: {tid}"
        if len(entries) > 1:
            problems.append(f"{where} duplicada")
        checked, body = entries[0]
        problems += [f"{where} sin el campo {f}" for f in TASK_FIELDS if field(body, f) is None]
        st = states[tid] = field(body, "Estado")
        if st not in TASK_STATES:
            problems.append(f"{where} con estado no válido {st}")
        if checked != (st == "VERIFIED"):
            problems.append(f"{where}: la casilla no corresponde al estado {st}")
        if st == "BLOCKED" and not field(body, "Bloqueo"):
            problems.append(f"{where} BLOCKED sin motivo")
        if field(body, "Obligatoria") not in (None, "no"):
            problems.append(f"{where}: el campo Obligatoria solo admite «no»")
        rq, cr = REQ.findall(field(body, "Requisitos") or ""), CRIT.findall(field(body, "Criterios asociados") or "")
        if not rq:
            problems.append(f"{where} sin requisitos")
        if not cr:
            problems.append(f"{where} sin criterios")
        problems += [f"{where} cita {r}, que no existe" for r in rq + cr if r not in defs and r not in retired]
        used |= set(rq + cr)
        if field(body, "Obligatoria") != "no":
            required |= set(rq)
        deps = field(body, "Dependencias") or ""
        deps_of[tid] = re.findall(r"T\d{3,}", deps)
        if deps != "ninguna" and not deps_of[tid]:
            problems.append(f"{where} con dependencias no válidas")
        review = f"{tid}-review.md"
        if review in reviews and st in ("PENDING", "READY"):
            problems.append(f"{where} tiene revisión pero está en {st}")
        if st == "VERIFIED":
            if not SHA.search(field(body, "Commit") or ""):
                problems.append(f"{where} VERIFIED sin commit")
            if link_target(field(body, "QA")) != f"reviews/{review}" or review not in reviews:
                problems.append(f"{where} VERIFIED sin enlace a su revisión")
            elif verdicts.get(review) != "APPROVED":
                problems.append(f"{where} VERIFIED sin revisión APPROVED")
    if needs and "tasks.md" in own:
        if not tasks:
            problems.append(f"{label}: tasks.md no define tareas")
        problems += [f"{label}: {i} sin tarea" for i in defs if i not in used]
        problems += [f"{label}: {i} es MUST y solo lo cubren tareas opcionales" for i in reqs
                     if defs[i][1] == "MUST" and i in used and i not in required]
    for tid, deps in deps_of.items():
        for dep in deps:
            if dep not in deps_of:
                problems.append(f"{label}: {tid} depende de {dep}, que no existe")
            elif states[tid] == "VERIFIED" and states[dep] != "VERIFIED":
                problems.append(f"{label}: {tid} VERIFIED con {dep} sin verificar")
    pending = {tid: {d for d in deps if d in deps_of} for tid, deps in deps_of.items()}
    while ready := [tid for tid, deps in pending.items() if not deps]:
        for tid in ready:
            del pending[tid]
        for deps in pending.values():
            deps.difference_update(ready)
    if pending:
        problems.append(f"{label}: ciclo de dependencias entre {', '.join(sorted(pending))}")
    if state == "VERIFIED":
        if verdicts.get("final-review.md") != "APPROVED":
            problems.append(f"{label}: VERIFIED sin auditoría final APPROVED")
        mandatory = [tid for tid, entries in tasks.items() if field(entries[0][1], "Obligatoria") != "no"]
        if any(states[tid] != "VERIFIED" for tid in mandatory):
            problems.append(f"{label}: VERIFIED con tareas obligatorias sin verificar")
    return problems


def parse_changelog(text):
    """Secciones de versión y metadatos estructurados fuera de los bloques de código."""
    problems, sections = [], []
    body = document_text(text)
    for heading in NONCANONICAL_HEADING.finditer(body):
        problems.append(f"CHANGELOG.md: encabezado de versión no canónico {heading[0]!r}, "
                        "se esperaba «## X.Y.Z · AAAA-MM-DD» desde la primera columna")
    for section in re.split(r"^## ", body, flags=re.M)[1:]:
        title, _, content = section.partition("\n")
        heading = VERSION_HEADING.fullmatch(title)
        if not heading:
            problems.append(f"CHANGELOG.md: encabezado esperado X.Y.Z · AAAA-MM-DD, encontrado {title!r}")
            continue
        version, day = heading.groups()
        try:
            date.fromisoformat(day)
        except ValueError:
            problems.append(f"CHANGELOG.md, {version}: fecha no válida {day}")
        increments = re.findall(r"^- Incremento:([^\n]*)$", content, re.M)
        refs = re.findall(r"^- Especificaciones:([^\n]*)$", content, re.M)
        if version == VERSION_BASE:
            if increments or refs:
                problems.append(f"CHANGELOG.md, {version}: la base carece de Incremento y Especificaciones")
            sections.append((version, None, ()))
            continue
        label = f"CHANGELOG.md, {version}"
        increment = increments[0][1:] if len(increments) == 1 and increments[0].startswith(" ") else None
        if increment not in INCREMENTS:
            problems.append(f"{label}: se esperaba una línea «- Incremento: MAJOR, MINOR o PATCH», "
                            f"encontradas {increments!r}")
            increment = None
        if len(refs) != 1 or not refs[0].startswith(" ") or not RELEASE_REFS.fullmatch(refs[0][1:]):
            problems.append(f"{label}: se esperaba una línea «- Especificaciones: SPEC-NNN, …», encontradas {refs!r}")
            references = ()
        else:
            references = tuple(refs[0][1:].split(", "))
            if len(set(references)) != len(references):
                problems.append(f"{label}: identificadores repetidos en Especificaciones {refs[0].strip()!r}")
        sections.append((version, increment, references))
    if not sections or sections[-1][0] != VERSION_BASE:
        found = sections[-1][0] if sections else "ausente"
        problems.append(f"CHANGELOG.md: versión base esperada {VERSION_BASE}, encontrada {found}")
    return problems, sections


def version_parts(version):
    return tuple(int(component) for component in version.split("."))


def check_version_steps(sections):
    problems = []
    for (newer, increment, _), (older, _, _) in zip(sections, sections[1:]):
        previous = version_parts(older)
        if increment is None:
            if version_parts(newer) <= previous:
                problems.append(f"CHANGELOG.md: anterior {older}, esperada una versión mayor, encontrada {newer}")
            continue
        component = 2 - INCREMENTS.index(increment)
        expected = (*previous[:component], previous[component] + 1, *([0] * (2 - component)))
        if version_parts(newer) != expected:
            target = ".".join(str(value) for value in expected)
            problems.append(f"CHANGELOG.md: incremento {increment}, anterior {older}, "
                            f"esperada {target}, encontrada {newer}")
    return problems


def check_release_specs(root, names, sections):
    problems, known, headers, listed, assigned = [], set(), {}, {}, {}
    for name in names:
        parts = name.split("/")
        if len(parts) < 3 or parts[0] != "specs" or not (folder := FOLDER.fullmatch(parts[1])):
            continue
        ident = f"SPEC-{folder[1]}"
        known.add(ident)
        if parts[2:] == ["spec.md"]:
            head = spec_header(read(root, name))
            headers[ident] = (field(head, "Versión"), field(head, "Incremento"))
    for version, increment, refs in sections:
        listed.setdefault(version, set()).update(refs)
        for ident in refs:
            label = f"CHANGELOG.md, {version}, {ident}"
            if ident in assigned and assigned[ident] != version:
                problems.append(f"{label}: figura en dos versiones, {assigned[ident]} y {version}")
            assigned[ident] = version
            if ident not in known:
                problems.append(f"{label}: especificación desconocida")
            elif ident in headers:
                spec_version, spec_increment = headers[ident]
                if spec_version != version:
                    problems.append(f"{label}: Versión de cabecera {spec_version or 'ausente'}, sección {version}")
                if (spec_increment not in INCREMENTS or increment not in INCREMENTS
                        or INCREMENTS.index(spec_increment) > INCREMENTS.index(increment)):
                    problems.append(f"{label}: Incremento de cabecera {spec_increment or 'ausente'}, "
                                    f"sección {increment or 'ausente'}")
        declared = [headers[ident][1] if ident in headers else None for ident in refs]
        if increment in INCREMENTS and declared and all(value in INCREMENTS for value in declared):
            greatest = max(declared, key=INCREMENTS.index)
            if INCREMENTS.index(greatest) < INCREMENTS.index(increment):
                problems.append(f"CHANGELOG.md, {version}: Incremento {increment}, "
                                f"el mayor de sus especificaciones es {greatest}")
    for ident, expected in HISTORY.items():
        found = [version for version, _, refs in sections if ident in refs]
        if found != [expected]:
            problems.append(f"CHANGELOG.md, {ident}: asignación histórica esperada en {expected}, "
                            f"encontrada en {', '.join(found) or 'ninguna versión'}")
    for ident, (version, _) in headers.items():
        if SEMVER.fullmatch(version or "") and ident not in listed.get(version, ()):
            problems.append(f"{ident}: Versión {version} sin sección correspondiente en CHANGELOG.md")
    return problems


def module_scope_nodes(node):
    """Recorre las expresiones que pueden enlazar nombres en el ámbito del módulo."""
    yield node
    local = set()
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        local.update(node.body)
    elif isinstance(node, ast.Lambda):
        local.add(node.body)
    elif isinstance(node, ast.comprehension):
        local.add(node.target)
    for child in ast.iter_child_nodes(node):
        if child not in local:
            yield from module_scope_nodes(child)


def binds_version(node):
    if isinstance(node, ast.Name):
        return node.id == "VERSION" and isinstance(node.ctx, (ast.Store, ast.Del))
    if isinstance(node, ast.alias):
        return (node.asname or node.name.split(".")[0]) in {"VERSION", "*"}
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler,
                         ast.MatchAs, ast.MatchStar)):
        return node.name == "VERSION"
    return isinstance(node, ast.MatchMapping) and node.rest == "VERSION"


def product_version(source):
    """Lee la asignación literal de VERSION sin ejecutar el módulo."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        raise ValueError("no se pudo interpretar la asignación de VERSION") from exc
    assignments = []
    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            targets = statement.targets
        elif isinstance(statement, ast.AnnAssign):
            targets = [statement.target]
        else:
            continue
        if any(isinstance(target, ast.Name) and target.id == "VERSION" for target in targets):
            assignments.append(statement.value)
    mutations = sum(binds_version(node) for node in module_scope_nodes(tree))
    if len(assignments) != 1 or mutations != 1:
        found = ", ".join(repr(node.value) if isinstance(node, ast.Constant) else "expresión"
                          for node in assignments) or "ninguna"
        raise ValueError(f"se esperaba una única asignación literal de VERSION, encontradas {found}")
    value = assignments[0]
    if not isinstance(value, ast.Constant):
        raise ValueError("VERSION exige una cadena literal, encontrada una expresión")
    if not isinstance(value.value, str):
        raise ValueError(f"VERSION exige una cadena literal, encontrada {value.value!r}")
    return value.value


def check_versions(root, names):
    """Coherencia de la constante, Configuración, el registro y las cabeceras."""
    changelog = read(root, "CHANGELOG.md") if "CHANGELOG.md" in names else ""
    problems, sections = parse_changelog(changelog)
    common = read(root, "core/common.py") if "core/common.py" in names else ""
    latest = sections[0][0] if sections else "ausente"
    try:
        value = product_version(common)
    except ValueError as exc:
        value = None
        problems.append(f"core/common.py: {exc}, última sección {latest}")
    else:
        if not SEMVER.fullmatch(value):
            problems.append(f"core/common.py: VERSION no válida {value!r} para SemVer, última sección {latest}")
        elif value != latest:
            problems.append(f"core/common.py: VERSION {value}, última sección del registro {latest}")
    config_path = "docs/reference/configuration.md"
    config = read(root, config_path) if config_path in names else ""
    defaults = section_text(document_text(config), "Valores por defecto y límites")
    rows = re.findall(r"^\| Versión \| `([^`]+)` \|", defaults, re.M)
    if len(rows) != 1 or (value is not None and rows[0] != value):
        documented = ", ".join(rows) or "ausente"
        problems.append(f"{config_path}: Versión documentada {documented}, VERSION {value or 'sin valor válido'}")
    return problems + check_version_steps(sections) + check_release_specs(root, names, sections)


def check_evidence(root, names):
    """Los commits citados existen y pertenecen a HEAD, y cada tarea verificada está en su commit revisado."""
    def exists(sha):
        return git(root, "cat-file", "-e", f"{sha}^{{commit}}").returncode == 0

    def contains(ancestor, commit):
        return git(root, "merge-base", "--is-ancestor", ancestor, commit).returncode == 0

    problems = []
    for spec in sorted(n for n in names if re.fullmatch(r"specs/[^/]+/spec\.md", n)):
        folder = spec[:-len("spec.md")]
        last = {}
        for review in sorted(n for n in names if n.startswith(folder + "reviews/") and n.endswith(".md")):
            for n, _, part in review_rounds(read(root, review)):
                commit = reviewed_commit(part)
                if not commit or not SHA.fullmatch(commit):
                    continue
                if not exists(commit):
                    problems.append(f"{review}, ronda {n}: el commit revisado {commit} no existe")
                elif not contains(commit, "HEAD"):
                    problems.append(f"{review}, ronda {n}: el commit revisado {commit} no está en HEAD")
                else:
                    last[PurePosixPath(review).name] = commit
        if folder + "tasks.md" not in names:
            continue
        tasks, _ = parse_tasks(read(root, folder + "tasks.md"))
        for tid, entries in tasks.items():
            body = entries[0][1]
            reviewed = last.get(f"{tid}-review.md")
            for sha in SHA.findall(field(body, "Commit") or ""):
                if not exists(sha):
                    problems.append(f"{folder}tasks.md: {tid} cita el commit {sha}, que no existe")
                elif field(body, "Estado") == "VERIFIED" and reviewed and not contains(sha, reviewed):
                    problems.append(f"{folder}tasks.md: {tid} cita {sha}, que no está en el commit revisado {reviewed}")
    return problems


def check_templates(root, names):
    """Las nueve plantillas tienen sus apartados y una especificación instanciada con ellas es válida."""
    problems = []
    for template, sections in TEMPLATES.items():
        name = f"specs/templates/{template}"
        if name not in names:
            problems.append(f"falta {name}")
            continue
        present = headings(read(root, name))
        problems += [f"{name}: falta el apartado {s}" for s in sections if s not in present]
    if problems:
        return problems
    with tempfile.TemporaryDirectory() as tmp:
        sample = Path(tmp)
        for dest, template in INSTANCE.items():
            text = read(root, f"specs/templates/{template}")
            text = text.replace("SPEC-NNN", "SPEC-001").replace("AAAA-MM-DD", "2026-01-01")
            text = re.sub(r"^- Commit revisado: SHA$", "- Commit revisado: 1234567", text, flags=re.M)
            text = re.sub(r"^- Estado: DRAFT$", "- Estado: IN_SPEC_REVIEW", text, flags=re.M)
            path = sample / "specs/001-plantilla" / dest
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        head = read(sample, "specs/001-plantilla/spec.md")
        (sample / "specs/index.md").write_text(
            "| ID | Nombre | Estado | Tipo | Dependencias | Especificación | Revisión final |\n"
            "| --- | --- | --- | --- | --- | --- | --- |\n"
            f"| SPEC-001 | Plantilla | {field(head, 'Estado')} | {field(head, 'Tipo')} | "
            f"{field(head, 'Dependencias')} | [spec.md](001-plantilla/spec.md) | — |\n", encoding="utf-8")
        found = sorted(p.relative_to(sample).as_posix() for p in sample.rglob("*") if p.is_file())
        problems += [f"plantillas instanciadas: {p}" for p in check_specs(sample, found)]
    return problems


# Pruebas sobre el repositorio

class Repository(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names = versioned(BASE)
        if cls.names is None:
            raise unittest.SkipTest("Sin índice de Git: se omiten las comprobaciones del repositorio")

    def assertClean(self, problems):
        self.assertEqual(problems, [], "\n" + "\n".join(problems))

    def test_links_and_anchors(self):
        self.assertClean(check_links(BASE, self.names))

    def test_private_paths(self):
        self.assertClean(check_private(self.names))

    def test_retired_paths(self):
        self.assertClean(check_retired(BASE, self.names))

    def test_markdown_has_content(self):
        self.assertClean(check_content(BASE, self.names))

    def test_docs_index(self):
        self.assertClean(check_docs_index(BASE, self.names))

    def test_adr(self):
        self.assertClean(check_adr(BASE, self.names))

    def test_readmes_in_sync(self):
        self.assertClean(check_readmes(BASE, self.names))

    def test_specs(self):
        self.assertClean(check_specs(BASE, self.names))

    def test_versions(self):
        self.assertClean(check_versions(BASE, self.names))

    def test_templates(self):
        self.assertClean(check_templates(BASE, self.names))

    def test_evidence(self):
        if git(BASE, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
            self.skipTest("Clon superficial: se omite la comprobación del historial")
        self.assertClean(check_evidence(BASE, self.names))


# Detección de defectos en árboles sintéticos

SPEC = """# SPEC-001 · Ejemplo

- Identificador: SPEC-001
- Estado: IN_PROGRESS
- Tipo: Funcionalidad
- Creada: 2026-01-01
- Dependencias: ninguna
- Relacionadas: ninguna
- Incremento: MINOR
- Versión: pendiente

## Requisitos funcionales

- **SPEC-001-FR-001** (MUST) Hacer algo verificable.

## Criterios de aceptación

- **SPEC-001-AC-001** (SPEC-001-FR-001) Given algo, When ocurre, Then se observa.
"""

TASKS = """# Tareas

### [x] T001 — Primera

- Estado: VERIFIED
- Requisitos: SPEC-001-FR-001
- Criterios asociados: SPEC-001-AC-001
- Dependencias: ninguna
- Archivos: `a.md`
- Implementación: cambio.
- Aceptación: condición.
- Validación: orden.
- Evidencias: salida.
- Commit: 1234567
- QA: [revisión](reviews/T001-review.md)

### [ ] T002 — Segunda

- Estado: IMPLEMENTED
- Requisitos: SPEC-001-FR-001
- Criterios asociados: SPEC-001-AC-001
- Dependencias: T001
- Archivos: `b.md`
- Implementación: cambio.
- Aceptación: condición.
- Validación: orden.
- Evidencias: salida.
- Commit: 89abcde
- QA: pendiente
"""

REVIEW = """# Revisión

## Ronda 1 · 2026-01-01

- Especificación: SPEC-001
- Alcance: {scope}
- Fecha: 2026-01-01
- Revisor: revisor sintético
- Modelo: ninguno
- Documentos evaluados: spec.md
- Commit revisado: 1234567

### Hallazgos

Sin hallazgos.

- Veredicto: APPROVED
"""

INDEX = """# Índice

| ID | Nombre | Estado | Tipo | Dependencias | Especificación | Revisión final |
| --- | --- | --- | --- | --- | --- | --- |
| SPEC-001 | Ejemplo | IN_PROGRESS | Funcionalidad | ninguna | [spec.md](001-ejemplo/spec.md) | — |
| SPEC-002 | Legado | LEGACY | Funcionalidad | ninguna | [overview.md](002-legado/spec/overview.md) | — |
"""

ADR = ("# {title}\n\n- Identificador: {ident}\n- Fecha: {date}\n- Estado: {state}\n"
       "- Especificaciones relacionadas: ninguna\n\n" + "".join(f"## {s}\n\nTexto.\n\n" for s in ADR_SECTIONS))

CHANGELOG = """# Cambios

## 2.1.0 · 2026-01-02

- Incremento: MINOR
- Especificaciones: SPEC-002

- Se retiró `docs/operacion.md`.
- Se trasladó constitution.md.
- Se menciona SPEC-001 en el texto.

## 2.0.0 · 2026-01-01

Versión base.
"""

FILES = {
    "README.md": "# Proyecto\n\n## Uso\n\n[Guía](docs/guide.md#uso), [inicio](#uso) y [English](README.en.md).\n\n"
                 "![Panel](docs/panel.png)\n",
    "README.en.md": "# Project\n\n## Usage\n\n[Guide](docs/guide.md#uso), [start](#usage) and [Español](README.md).\n\n"
                    "![Panel](docs/panel.en.png)\n",
    "CHANGELOG.md": CHANGELOG,
    "core/common.py": 'VERSION = "2.1.0"\n',
    "docs/README.md": "# Documentación\n\n- [Guía](guide.md)\n- [ADR](adr/README.md)\n"
                      "- [Configuración](reference/configuration.md)\n",
    "docs/guide.md": "# Guía\n\n## Uso\n\nTexto de la guía.\n",
    "docs/reference/configuration.md": "# Configuración\n\n## Valores por defecto y límites\n\n"
                                       "| Valor | Predeterminado | Fuente |\n"
                                       "| --- | --- | --- |\n| Versión | `2.1.0` | `VERSION` |\n",
    "docs/panel.png": "png\n",
    "docs/panel.en.png": "png\n",
    "docs/adr/README.md": "# Decisiones\n\n- [Plantilla](0000-template.md)\n- [ADR-0001](0001-decision.md)\n\n"
                          "Estados: PROPOSED, ACCEPTED, SUPERSEDED y DEPRECATED.\n",
    "docs/adr/0000-template.md": ADR.format(title="ADR-NNNN · Título", ident="ADR-NNNN", date="AAAA-MM-DD",
                                            state="PROPOSED"),
    "docs/adr/0001-decision.md": ADR.format(title="ADR-0001 · Decisión", ident="ADR-0001", date="2026-01-01",
                                            state="ACCEPTED"),
    "specs/index.md": INDEX,
    "specs/001-ejemplo/spec.md": SPEC,
    "specs/001-ejemplo/plan.md": "# Plan\n\nContenido.\n\nMás.\n",
    "specs/001-ejemplo/tasks.md": TASKS,
    "specs/001-ejemplo/analysis.md": "# Análisis\n\nContenido.\n\nMás.\n",
    "specs/001-ejemplo/checklists/requirements.md": "# Lista\n\nContenido.\n\nMás.\n",
    "specs/001-ejemplo/reviews/spec-review.md": REVIEW.format(scope="especificación"),
    "specs/001-ejemplo/reviews/T001-review.md": REVIEW.format(scope="T001"),
    "specs/002-legado/spec/custodia.json": "{}\n",
    "specs/002-legado/spec/overview.md": "# Legado\n\nTexto.\n\nMás.\n",
}


class Detection(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(globals(), HISTORY={})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        for name, text in FILES.items():
            self.write(name, text)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        (self.root / name).parent.mkdir(parents=True, exist_ok=True)
        (self.root / name).write_text(text, encoding="utf-8")

    def names(self):
        found = (p.relative_to(self.root) for p in self.root.rglob("*") if p.is_file())
        return sorted(p.as_posix() for p in found if p.parts[0] != ".git")

    def edit(self, name, old, new):
        text = (self.root / name).read_text(encoding="utf-8")
        self.assertIn(old, text)
        (self.root / name).write_text(text.replace(old, new, 1), encoding="utf-8")

    def assertDetects(self, problems, fragment):
        self.assertTrue(any(fragment in p for p in problems), f"no se detectó «{fragment}»: {problems}")

    def test_sample_is_valid(self):
        names = self.names()
        for check in (check_links, check_retired, check_content, check_docs_index, check_adr, check_readmes,
                      check_specs, check_versions):
            self.assertEqual(check(self.root, names), [], check.__name__)
        self.assertEqual(check_private(names), [])

    def test_increment_field(self):
        spec_path = "specs/001-ejemplo/spec.md"
        for line, message in (
            ("", "falta el campo Incremento"),
            ("- Incremento: HOTFIX\n", "Incremento esperado PATCH, MINOR o MAJOR"),
        ):
            with self.subTest(line=line):
                self.write(spec_path, SPEC.replace("- Incremento: MINOR\n", line))
                self.assertDetects(check_specs(self.root, self.names()), message)
        self.write(spec_path, SPEC)
        self.assertEqual(check_specs(self.root, self.names()), [])

    def test_commented_spec_and_release_fields(self):
        spec_path = "specs/001-ejemplo/spec.md"
        original = "- Incremento: MINOR\n- Versión: pendiente"
        self.write(spec_path, SPEC.replace(original, f"<!--\n```\n{original}\n-->"))
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "falta el campo Incremento")
        self.assertDetects(problems, "falta el campo Versión")
        metadata = "- Incremento: MINOR\n- Especificaciones: SPEC-002"
        self.write("CHANGELOG.md", CHANGELOG.replace(metadata, f"<!--\n{metadata}\n-->"))
        problems = check_versions(self.root, self.names())
        for key in ("Incremento", "Especificaciones"):
            self.assertDetects(problems, f"2.1.0: se esperaba una línea «- {key}:")
        self.write("CHANGELOG.md", CHANGELOG.replace("## 2.1.0", "```markdown\n<!--\n```\n\n## 2.1.0"))
        self.assertEqual(check_versions(self.root, self.names()), [])

    def test_inline_code_keeps_changelog_sections(self):
        introduction = (
            "El marcador `<!--` abre un comentario Markdown. También se puede citar con ``<!--``.\n"
            "La muestra `abrir\ncon <!--` ocupa dos líneas.\n\n"
        )
        self.write("CHANGELOG.md", CHANGELOG.replace("## 2.1.0", introduction + "## 2.1.0"))
        self.assertEqual(check_versions(self.root, self.names()), [])

    def test_version_states(self):
        spec_path = "specs/001-ejemplo/spec.md"
        for state, version, problem in (
            ("DRAFT", "2.1.0", "DRAFT exige Versión pendiente"),
            ("CANCELLED", "2.1.0", "CANCELLED exige Versión pendiente"),
            ("IN_FINAL_REVIEW", "pendiente", "IN_FINAL_REVIEW exige Versión numérica"),
            ("VERIFIED", "pendiente", "VERIFIED exige Versión numérica"),
            ("IN_PROGRESS", "2.01.0", "Versión esperada X.Y.Z o pendiente"),
        ):
            with self.subTest(state=state, version=version):
                self.write(spec_path, SPEC.replace("IN_PROGRESS", state).replace("pendiente", version))
                self.write("specs/index.md", INDEX.replace("IN_PROGRESS", state))
                self.assertDetects(check_specs(self.root, self.names()), problem)
        self.write(spec_path, SPEC.replace("IN_PROGRESS", "DRAFT"))
        self.write("specs/index.md", INDEX.replace("IN_PROGRESS", "DRAFT"))
        (self.root / "specs/001-ejemplo/reviews/spec-review.md").unlink()
        self.assertEqual(check_specs(self.root, self.names()), [])

    def assign_example_version(self):
        self.edit("specs/001-ejemplo/spec.md", "- Versión: pendiente", "- Versión: 2.2.0")
        self.edit("CHANGELOG.md", "## 2.1.0", "## 2.2.0 · 2026-01-03\n\n"
                  "- Incremento: MINOR\n- Especificaciones: SPEC-001\n\n## 2.1.0")
        for name in ("core/common.py", "docs/reference/configuration.md"):
            self.edit(name, "2.1.0", "2.2.0")

    def test_assigned_version_keeps_audit_history(self):
        self.assign_example_version()
        spec_path = "specs/001-ejemplo/spec.md"
        report = "001-ejemplo/reviews/final-review.md"
        self.write(f"specs/{report}", REVIEW.format(scope="auditoría final"))
        self.edit("specs/001-ejemplo/tasks.md", "- QA: pendiente", "- QA: pendiente\n- Obligatoria: no")
        spec = read(self.root, spec_path)
        for state in ("IN_PROGRESS", "IN_SPEC_REVIEW", "CHANGES_REQUESTED", "READY", "IN_FINAL_REVIEW", "VERIFIED"):
            with self.subTest(state=state):
                self.write(spec_path, spec.replace("IN_PROGRESS", state))
                index = INDEX.replace("IN_PROGRESS", state)
                self.write("specs/index.md", index.replace("| — |\n| SPEC-002", f"| [final]({report}) |\n| SPEC-002"))
                self.assertEqual(check_specs(self.root, self.names()), [])
                self.assertEqual(check_versions(self.root, self.names()), [])

    def test_increment_minimum_and_compatibility_fields(self):
        spec_path = "specs/001-ejemplo/spec.md"
        justification = "- Incremento justificado: amplía una operación.\n"
        incompatibility = "- Incompatibilidad: cambia la API.\n"
        for kind, increment, body, problem in (
            ("Funcionalidad", "PATCH", "", "Incremento mínimo MINOR"),
            ("Corrección", "MINOR", "", "«- Incremento justificado:» con contenido"),
            ("Corrección", "MINOR", "- Incremento justificado: \n", "«- Incremento justificado:» con contenido"),
            ("Corrección", "MINOR", "- Incremento justificado: \t\n", "«- Incremento justificado:» con contenido"),
            ("Corrección", "MAJOR", justification, "«- Incompatibilidad:» con contenido"),
            ("Corrección", "MAJOR", justification + "- Incompatibilidad: \n", "«- Incompatibilidad:» con contenido"),
            ("Corrección", "MAJOR", justification + "- Incompatibilidad: \t\n", "«- Incompatibilidad:» con contenido"),
            ("Corrección", "MAJOR", "Sin cambios incompatibles.\n", "«- Incompatibilidad:» con contenido"),
            ("Corrección", "MAJOR", justification + f"<!--\n{incompatibility}-->\n",
             "«- Incompatibilidad:» con contenido"),
            ("Corrección", "MINOR", justification, None),
            ("Corrección", "MAJOR", justification + incompatibility, None),
            ("Funcionalidad", "MINOR", "", None),
        ):
            with self.subTest(kind=kind, increment=increment, body=body):
                spec = SPEC.replace("Tipo: Funcionalidad", f"Tipo: {kind}")
                spec = spec.replace("Incremento: MINOR", f"Incremento: {increment}")
                self.write(spec_path, spec + f"\n## Compatibilidad\n\n{body}")
                self.write("specs/index.md", INDEX.replace("| IN_PROGRESS | Funcionalidad |", f"| IN_PROGRESS | {kind} |"))
                problems = check_specs(self.root, self.names())
                if problem:
                    self.assertDetects(problems, problem)
                else:
                    self.assertEqual(problems, [])

    def test_product_version_matches_latest_section(self):
        self.write("core/common.py", 'VERSION = "2.1.1"\n')
        self.assertDetects(check_versions(self.root, self.names()), "VERSION 2.1.1, última sección del registro 2.1.0")
        for invalid in ("2.1", "02.1.0", "2.1.0-rc.1"):
            with self.subTest(invalid=invalid):
                self.write("core/common.py", f'VERSION = "{invalid}"\n')
                self.assertDetects(check_versions(self.root, self.names()),
                                   f"VERSION no válida {invalid!r} para SemVer, última sección 2.1.0")
        self.write("core/common.py", "VERSION = 2.1\n")
        self.assertDetects(check_versions(self.root, self.names()),
                           "VERSION exige una cadena literal, encontrada 2.1, última sección 2.1.0")

    def test_product_version_statically_checks_assignment(self):
        self.write("core/common.py", '# Documentación\nVERSION = "2.1.0"  # Versión del producto.\n')
        self.assertEqual(check_versions(self.root, self.names()), [])
        for new_value in ("2.1.1", "2.1"):
            with self.subTest(new_value=new_value):
                self.write("core/common.py", f'VERSION = "2.1.0"\nVERSION = "{new_value}"\n')
                self.assertDetects(check_versions(self.root, self.names()),
                                   f"VERSION, encontradas '2.1.0', '{new_value}', última sección 2.1.0")

    def test_product_version_checks_module_bindings(self):
        constant = 'VERSION = "2.1.0"\n'
        self.write("core/common.py", constant + '\ndef ejemplo():\n    VERSION = "local"\n    return VERSION\n')
        self.assertEqual(check_versions(self.root, self.names()), [])
        for binding in (
            "from itertools import count as VERSION",
            "import itertools as VERSION",
            "if True:\n    VERSION = '2.1.1'",
            "def VERSION():\n    return '2.1.1'",
        ):
            with self.subTest(binding=binding):
                self.write("core/common.py", constant + "\n" + binding + "\n")
                self.assertDetects(check_versions(self.root, self.names()), "se esperaba una única asignación literal")

    def test_spec_version_needs_its_section(self):
        spec_path = "specs/001-ejemplo/spec.md"
        for state in ("IN_PROGRESS", "VERIFIED"):
            with self.subTest(state=state):
                self.write(spec_path, SPEC.replace("IN_PROGRESS", state).replace("pendiente", "2.2.0"))
                self.assertDetects(check_versions(self.root, self.names()), "SPEC-001: Versión 2.2.0 sin sección")
        self.write("CHANGELOG.md", CHANGELOG.replace("Especificaciones: SPEC-002", "Especificaciones: SPEC-001"))
        self.assertDetects(check_versions(self.root, self.names()),
                           "2.1.0, SPEC-001: Versión de cabecera 2.2.0, sección 2.1.0")

    def test_release_increment_matches_spec(self):
        self.assign_example_version()
        self.assertEqual(check_versions(self.root, self.names()), [])
        self.edit("CHANGELOG.md", "Incremento: MINOR", "Incremento: PATCH")
        self.assertDetects(check_versions(self.root, self.names()),
                           "SPEC-001: Incremento de cabecera MINOR, sección PATCH")

    def test_shared_release_takes_the_greatest_increment(self):
        self.assign_example_version()
        first, second = "specs/001-ejemplo/spec.md", "specs/003-otra/spec.md"
        patch = read(self.root, first).replace("Incremento: MINOR", "Incremento: PATCH")
        self.write(second, patch.replace("SPEC-001", "SPEC-003"))
        self.edit("CHANGELOG.md", "Especificaciones: SPEC-001\n", "Especificaciones: SPEC-001, SPEC-003\n")
        self.assertEqual(check_versions(self.root, self.names()), [])
        shared = read(self.root, "CHANGELOG.md")
        section = "- Incremento: MINOR\n- Especificaciones: SPEC-001, SPEC-003"
        self.write("CHANGELOG.md", shared.replace(section, section.replace("MINOR", "PATCH")))
        problems = check_versions(self.root, self.names())
        self.assertDetects(problems, "2.2.0, SPEC-001: Incremento de cabecera MINOR, sección PATCH")
        self.assertFalse(any("SPEC-003: Incremento" in p for p in problems), problems)
        self.write("CHANGELOG.md", shared.replace(section, section.partition("\n")[2]))
        self.assertDetects(check_versions(self.root, self.names()),
                           "2.2.0, SPEC-003: Incremento de cabecera PATCH, sección ausente")
        self.write("CHANGELOG.md", shared)
        self.write(first, patch)
        self.assertDetects(check_versions(self.root, self.names()),
                           "CHANGELOG.md, 2.2.0: Incremento MINOR, el mayor de sus especificaciones es PATCH")
        self.write(first, patch.replace("- Incremento: PATCH\n", ""))
        self.assertDetects(check_versions(self.root, self.names()),
                           "2.2.0, SPEC-001: Incremento de cabecera ausente, sección MINOR")

    def test_shared_release_with_a_legacy_spec(self):
        self.assign_example_version()
        self.edit("specs/001-ejemplo/spec.md", "Incremento: MINOR", "Incremento: PATCH")
        self.edit("CHANGELOG.md", "Especificaciones: SPEC-001\n", "Especificaciones: SPEC-001, SPEC-002\n")
        self.edit("CHANGELOG.md", "- Especificaciones: SPEC-002\n", "- Especificaciones: SPEC-004\n")
        problems = check_versions(self.root, self.names())
        self.assertFalse(any("Incremento" in p for p in problems), problems)

    def test_configuration_matches_product_version(self):
        config = "docs/reference/configuration.md"
        self.edit(config, "`2.1.0`", "`2.0.0`")
        self.assertDetects(check_versions(self.root, self.names()), "Versión documentada 2.0.0, VERSION 2.1.0")
        self.edit(config, "`2.0.0`", "`2.1.0`")
        self.assertEqual(check_versions(self.root, self.names()), [])

    def test_configuration_reads_the_visible_default(self):
        config = "docs/reference/configuration.md"
        example = "| Versión | `2.1.0` | `VERSION` |"
        self.edit(config, example, "\n".join((
            "```markdown", example, "```", "<!--", example, "-->", example.replace("2.1.0", "2.0.0"),
        )))
        self.assertDetects(check_versions(self.root, self.names()), "Versión documentada 2.0.0, VERSION 2.1.0")

    def test_release_metadata(self):
        for line, invalid in (
            ("- Incremento: MINOR", ""),
            ("- Incremento: MINOR", "- Incremento: MINOR\n- Incremento: PATCH"),
            ("- Incremento: MINOR", "- Incremento: MINOR."),
            ("- Especificaciones: SPEC-002", ""),
            ("- Especificaciones: SPEC-002", "- Especificaciones: SPEC-002\n- Especificaciones: SPEC-001"),
            ("- Especificaciones: SPEC-002", "- Especificaciones: [SPEC-002](ejemplo.md)"),
        ):
            with self.subTest(invalid=invalid):
                self.write("CHANGELOG.md", CHANGELOG.replace(line, invalid))
                problems = check_versions(self.root, self.names())
                self.assertDetects(problems, f"CHANGELOG.md, 2.1.0: se esperaba una línea «{line.split(':')[0]}:")
        self.write("CHANGELOG.md", CHANGELOG.replace("Versión base.", "- Incremento: PATCH"))
        self.assertDetects(check_versions(self.root, self.names()), "2.0.0: la base carece")
        self.write("CHANGELOG.md", CHANGELOG)
        self.assertEqual(check_versions(self.root, self.names()), [])

    def test_release_steps(self):
        for newer, increment, older, expected in (
            ("2.3.0", "MINOR", "2.1.1", "2.2.0"),
            ("2.2.0", "MINOR", "2.2.0", "2.3.0"),
            ("2.1.1", "PATCH", "2.2.0", "2.2.1"),
            ("3.2.0", "MAJOR", "2.1.1", "3.0.0"),
        ):
            with self.subTest(newer=newer, increment=increment, older=older):
                self.write("CHANGELOG.md", CHANGELOG.replace("2.1.0", older).replace(
                    "# Cambios\n", f"# Cambios\n\n## {newer} · 2026-01-03\n\n"
                    f"- Incremento: {increment}\n- Especificaciones: SPEC-002\n", 1))
                self.assertDetects(check_versions(self.root, self.names()),
                                   f"anterior {older}, esperada {expected}, encontrada {newer}")
        text = "# Cambios\n"
        for version, increment in (("3.0.0", "MAJOR"), ("2.2.0", "MINOR"), ("2.1.1", "PATCH"), ("2.1.0", "MINOR")):
            text += f"\n## {version} · 2026-01-02\n\n- Incremento: {increment}\n- Especificaciones: SPEC-002\n"
        problems, sections = parse_changelog(text + "\n## 2.0.0 · 2026-01-01\n")
        self.assertEqual(problems + check_version_steps(sections), [])

    def test_broken_link_anchor_escape_and_unversioned(self):
        self.edit("docs/guide.md", "Texto de la guía.",
                  "[a](falta.md) [b](#nada) [c](../../fuera.md) [d](privado.md) <img src=\"x.svg\">\n"
                  "`[e](ignorado-en-codigo.md)`")
        self.write("docs/privado.md", "# Privado\n\nNo publicable.\n\nMás.\n")
        names = [n for n in self.names() if n != "docs/privado.md"]
        problems = check_links(self.root, names)
        for fragment in ("falta.md no existe", "#nada ancla inexistente", "fuera.md sale del repositorio",
                         "privado.md no está versionado", "x.svg no existe"):
            self.assertDetects(problems, fragment)
        self.assertFalse(any("ignorado-en-codigo" in p for p in problems))

    def test_private_paths_are_reported_without_reading(self):
        self.write("CLAUDE.local.md", "x")
        self.write("docs/auditoria-privada.md", "x")
        names = self.names()
        problems = check_private(names)
        self.assertDetects(problems, "CLAUDE.local.md: ruta privada")
        self.assertDetects(problems, "docs/auditoria-privada.md: ruta privada")
        self.assertNotIn("CLAUDE.local.md", readable(names))
        self.assertEqual(check_content(self.root, names), [])

    def test_retired_paths(self):
        self.edit("docs/guide.md", "Texto de la guía.", "Consulta `docs/operacion.md` y constitution.md.")
        problems = check_retired(self.root, self.names())
        self.assertDetects(problems, "ruta retirada operacion.md")
        self.assertDetects(problems, "ruta retirada constitution.md")
        self.assertFalse(any(p.startswith("CHANGELOG.md") for p in problems))
        self.write("docs/entorno.md", "# Antiguo\n\nTexto.\n\nMás.\n")
        self.assertDetects(check_retired(self.root, self.names()), "docs/entorno.md debería haberse retirado")

    def test_markdown_content_and_claude_import(self):
        self.write("docs/vacio.md", "# Vacío\n")
        self.write("CLAUDE.md", "@AGENTS.md\n")
        problems = check_content(self.root, self.names())
        self.assertDetects(problems, "docs/vacio.md")
        self.assertFalse(any(p.startswith("CLAUDE.md") for p in problems))
        self.write("CLAUDE.md", "@AGENTS.md\n\nRegla propia.\n")
        self.assertDetects(check_content(self.root, self.names()), "CLAUDE.md: debe contener solo")

    def test_docs_index_missing_entry(self):
        self.write("docs/otra.md", "# Otra\n\nTexto.\n\nMás.\n")
        self.write("docs/adr/0002-otra.md", ADR.format(title="ADR-0002 · Otra", ident="ADR-0002",
                                                       date="2026-01-01", state="PROPOSED"))
        problems = check_docs_index(self.root, self.names())
        self.assertDetects(problems, "docs/README.md no enlaza docs/otra.md")
        self.assertDetects(problems, "docs/adr/README.md no enlaza docs/adr/0002-otra.md")
        self.assertFalse(any("docs/README.md no enlaza docs/adr/" in p for p in problems))

    def test_adr_defects(self):
        self.edit("docs/adr/0001-decision.md", "- Identificador: ADR-0001", "- Identificador: ADR-0009")
        self.edit("docs/adr/0001-decision.md", "- Estado: ACCEPTED", "- Estado: OBSOLETE")
        self.edit("docs/adr/0000-template.md", "- Fecha: AAAA-MM-DD\n", "")
        self.edit("docs/adr/0000-template.md", "## Riesgos", "## Peligros")
        self.edit("docs/adr/README.md", "DEPRECATED", "RETIRADA")
        self.write("docs/adr/3-mal.md", "# Mal\n\nTexto.\n\nMás.\n")
        problems = check_adr(self.root, self.names())
        for fragment in ("0001-decision.md: el identificador no coincide", "estado no válido OBSOLETE",
                         "0000-template.md: falta el campo Fecha", "0000-template.md: falta el apartado Riesgos",
                         "falta el estado DEPRECATED", "3-mal.md: nombre de ADR no válido"):
            self.assertDetects(problems, fragment)
        (self.root / "docs/adr/0000-template.md").unlink()
        self.assertDetects(check_adr(self.root, self.names()), "falta docs/adr/0000-template.md")

    def test_readmes_out_of_sync(self):
        self.edit("README.en.md", "## Usage", "## Usage\n\n## Extra\n\n[Other](docs/README.md)")
        problems = check_readmes(self.root, self.names())
        self.assertDetects(problems, "1 y 2 secciones")
        self.assertDetects(problems, "solo README.en.md enlaza docs/README.md")
        self.edit("README.md", "[inicio](#uso)", "[inicio](#nada)")
        self.assertDetects(check_links(self.root, self.names()), "README.md:5: #nada ancla inexistente")

    def test_index_and_folders(self):
        self.write("specs/003-sin-fila/spec/custodia.json", "{}\n")
        self.write("specs/3_mal/x.md", "# X\n\nTexto.\n\nMás.\n")
        self.write("specs/001-zz-duplicada/notas.md", "# X\n\nTexto.\n\nMás.\n")
        self.edit("specs/index.md", "| IN_PROGRESS | Funcionalidad | ninguna |", "| READY | Funcionalidad | SPEC-009 |")
        self.edit("specs/index.md", "[spec.md](001-ejemplo/spec.md) | —", "[spec.md](001-ejemplo/plan.md) | x")
        problems = check_specs(self.root, self.names())
        for fragment in ("falta SPEC-003", "specs/3_mal: nombre de carpeta no válido", "número repetido",
                         "el índice dice READY", "SPEC-009, que no existe", "dependencias del índice",
                         "no enlaza specs/001-ejemplo/spec.md", "revisión final que no existe"):
            self.assertDetects(problems, fragment)

    def test_legacy_state_and_link(self):
        self.edit("specs/index.md", "| LEGACY |", "| VERIFIED |")
        self.edit("specs/index.md", "002-legado/spec/overview.md", "002-legado/spec/falta.md")
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "no válido para el formato legado")
        self.assertDetects(problems, "SPEC-002 no enlaza un documento de specs/002-legado")

    def test_spec_header(self):
        spec = "specs/001-ejemplo/spec.md"
        self.edit(spec, "# SPEC-001 · Ejemplo", "# Ejemplo")
        self.edit(spec, "- Tipo: Funcionalidad", "- Tipo: Mejora")
        self.edit(spec, "- Relacionadas: ninguna\n", "")
        self.edit(spec, "- Dependencias: ninguna", "- Dependencias: SPEC-007")
        problems = check_specs(self.root, self.names())
        for fragment in ("el título no es", "tipo no válido Mejora", "falta el campo Relacionadas",
                         "Dependencias cita SPEC-007"):
            self.assertDetects(problems, fragment)
        for name in (spec, "specs/index.md"):
            self.edit(name, "IN_PROGRESS", "BLOCKED")
        self.assertDetects(check_specs(self.root, self.names()), "BLOCKED sin el campo Bloqueo")

    def test_draft_reservation_is_valid(self):
        self.write("specs/003-reserva/spec.md", SPEC.replace("SPEC-001", "SPEC-003").replace("IN_PROGRESS", "DRAFT"))
        self.edit("specs/index.md", "| SPEC-002 |",
                  "| SPEC-003 | Reserva | DRAFT | Funcionalidad | ninguna | [spec.md](003-reserva/spec.md) | — |\n"
                  "| SPEC-002 |")
        self.assertEqual(check_specs(self.root, self.names()), [])

    def test_duplicate_and_foreign_ids(self):
        self.edit("specs/001-ejemplo/spec.md", "## Criterios", "- **SPEC-001-FR-001** (MUST) Otra vez.\n"
                  "- **SPEC-007-FR-001** (MUST) Ajeno.\n- **SPEC-001-FR-002** (DEBE) Prioridad.\n\n## Criterios")
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "SPEC-001-FR-001 duplicado")
        self.assertDetects(problems, "SPEC-007-FR-001 no pertenece a SPEC-001")
        self.assertDetects(problems, "SPEC-001-FR-002 con prioridad no válida")

    def test_traceability(self):
        self.edit("specs/001-ejemplo/spec.md", "## Criterios", "- **SPEC-001-NFR-001** (MUST) Sin criterio.\n\n"
                  "## Criterios")
        self.edit("specs/001-ejemplo/spec.md", "Then se observa.", "Then se observa.\n"
                  "- **SPEC-001-AC-002** (SPEC-001-FR-009) Given x, When y, Then z.")
        self.edit("specs/001-ejemplo/tasks.md", "- Requisitos: SPEC-001-FR-001\n- Criterios asociados: SPEC-001-AC-001\n"
                  "- Dependencias: T001", "- Requisitos: ninguno\n- Criterios asociados: SPEC-001-AC-001\n"
                  "- Dependencias: T001")
        problems = check_specs(self.root, self.names())
        for fragment in ("SPEC-001-NFR-001 sin criterio", "SPEC-001-AC-002 cita SPEC-001-FR-009",
                         "SPEC-001-AC-002 sin tarea", "SPEC-001-NFR-001 sin tarea", "T002 sin requisitos"):
            self.assertDetects(problems, fragment)

    def test_task_states_and_approvals(self):
        tasks = "specs/001-ejemplo/tasks.md"
        self.edit(tasks, "### [ ] T002", "### [x] T002")
        self.assertDetects(check_specs(self.root, self.names()), "T002: la casilla no corresponde")
        self.edit(tasks, "- Dependencias: T001", "- Dependencias: T002, T009")
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "T002 depende de T009")
        self.assertDetects(problems, "ciclo de dependencias entre T002")
        self.edit("specs/001-ejemplo/reviews/T001-review.md", "Veredicto: APPROVED", "Veredicto: CHANGES_REQUESTED")
        self.assertDetects(check_specs(self.root, self.names()), "T001 VERIFIED sin revisión APPROVED")
        self.edit(tasks, "- QA: [revisión](reviews/T001-review.md)", "- QA: pendiente")
        self.assertDetects(check_specs(self.root, self.names()), "T001 VERIFIED sin enlace a su revisión")

    def test_verified_task_needs_verified_dependencies(self):
        tasks = "specs/001-ejemplo/tasks.md"
        self.edit(tasks, "### [x] T001", "### [ ] T001")
        self.edit(tasks, "- Estado: VERIFIED", "- Estado: IN_QA")
        self.edit(tasks, "### [ ] T002", "### [x] T002")
        self.edit(tasks, "- Estado: IMPLEMENTED", "- Estado: VERIFIED")
        self.edit(tasks, "- QA: pendiente", "- QA: [revisión](reviews/T002-review.md)")
        self.write("specs/001-ejemplo/reviews/T002-review.md", REVIEW.format(scope="T002"))
        self.assertDetects(check_specs(self.root, self.names()), "T002 VERIFIED con T001 sin verificar")

    def test_blocked_and_missing_fields(self):
        tasks = "specs/001-ejemplo/tasks.md"
        self.edit(tasks, "- Estado: IMPLEMENTED", "- Estado: BLOCKED")
        self.edit(tasks, "- Evidencias: salida.\n- Commit: 89abcde", "- Commit: 89abcde")
        self.write(tasks, (self.root / tasks).read_text(encoding="utf-8") + "\n### [X] T003 - Mal\n")
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "T002 BLOCKED sin motivo")
        self.assertDetects(problems, "T002 sin el campo Evidencias")
        self.assertDetects(problems, "encabezado de tarea no válido")

    def test_spec_approvals(self):
        (self.root / "specs/001-ejemplo/reviews/spec-review.md").unlink()
        self.assertDetects(check_specs(self.root, self.names()), "IN_PROGRESS sin revisión de especificación APPROVED")
        self.write("specs/001-ejemplo/reviews/spec-review.md", REVIEW.format(scope="especificación"))
        for name in ("specs/001-ejemplo/spec.md", "specs/index.md"):
            self.edit(name, "IN_PROGRESS", "VERIFIED")
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "VERIFIED sin auditoría final APPROVED")
        self.assertDetects(problems, "VERIFIED con tareas obligatorias sin verificar")
        self.edit("specs/001-ejemplo/tasks.md", "- QA: pendiente", "- QA: pendiente\n- Obligatoria: no")
        self.assertFalse(any("obligatorias" in p for p in check_specs(self.root, self.names())))

    def test_premature_reviews_and_rounds(self):
        review = REVIEW.format(scope="final")
        self.write("specs/001-ejemplo/reviews/final-review.md", review.replace("## Ronda 1", "## Ronda 2"))
        for name in ("specs/001-ejemplo/spec.md", "specs/index.md"):
            self.edit(name, "IN_PROGRESS", "READY")
        self.edit("specs/index.md", "| [spec.md](001-ejemplo/spec.md) | — |",
                  "| [spec.md](001-ejemplo/spec.md) | [final](001-ejemplo/reviews/final-review.md) |")
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "auditoría final antes de su fase")
        self.assertDetects(problems, "rondas ausentes o no consecutivas")
        self.edit("specs/001-ejemplo/tasks.md", "- Estado: IMPLEMENTED", "- Estado: PENDING")
        self.write("specs/001-ejemplo/reviews/T002-review.md", review.replace("\n- Veredicto: APPROVED", ""))
        self.write("specs/001-ejemplo/reviews/T009-review.md", REVIEW.format(scope="T009"))
        problems = check_specs(self.root, self.names())
        self.assertDetects(problems, "T002 tiene revisión pero está en PENDING")
        self.assertDetects(problems, "T002-review.md, ronda 1: no termina con un veredicto válido")
        self.assertDetects(problems, "T009-review.md no corresponde a ninguna tarea")
        for name in ("specs/001-ejemplo/spec.md", "specs/index.md"):
            self.edit(name, "READY", "DRAFT")
        self.assertDetects(check_specs(self.root, self.names()), "revisión de especificación antes de su fase")

    def test_evidence_against_history(self):
        def run(*args):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=", *args],
                           cwd=self.root, check=True, capture_output=True)

        run("init", "-q")
        run("commit", "-q", "--allow-empty", "-m", "a")
        first = git(self.root, "rev-parse", "--short=12", "HEAD").stdout.strip()
        self.edit("specs/001-ejemplo/reviews/T001-review.md", "Commit revisado: 1234567", f"Commit revisado: {first}")
        problems = check_evidence(self.root, self.names())
        self.assertDetects(problems, "spec-review.md, ronda 1: el commit revisado 1234567 no existe")
        self.assertDetects(problems, "T001 cita el commit 1234567, que no existe")
        run("commit", "-q", "--allow-empty", "-m", "b")
        second = git(self.root, "rev-parse", "--short=12", "HEAD").stdout.strip()
        self.edit("specs/001-ejemplo/tasks.md", "- Commit: 1234567", f"- Commit: {second}")
        self.assertDetects(check_evidence(self.root, self.names()), f"no está en el commit revisado {first}")
        run("checkout", "-q", "--orphan", "otra")
        run("commit", "-q", "--allow-empty", "-m", "c")
        self.assertDetects(check_evidence(self.root, self.names()), f"el commit revisado {first} no está en HEAD")

    def test_templates(self):
        templates = BASE / "specs/templates"
        if not templates.is_dir():
            self.skipTest("Sin plantillas en el repositorio")
        shutil.copytree(templates, self.root / "specs/templates")
        names = self.names()
        self.assertEqual(check_templates(self.root, names), [])
        self.edit("specs/templates/plan-template.md", "## Riesgos", "## Peligros")
        self.assertDetects(check_templates(self.root, self.names()), "plan-template.md: falta el apartado Riesgos")
        self.edit("specs/templates/plan-template.md", "## Peligros", "## Riesgos")
        self.edit("specs/templates/tasks-template.md", "- Evidencias:", "- Pruebas:")
        self.assertDetects(check_templates(self.root, self.names()), "plantillas instanciadas")
        (self.root / "specs/templates/review-template.md").unlink()
        self.assertDetects(check_templates(self.root, self.names()), "falta specs/templates/review-template.md")


HISTORY_CHANGELOG = """# Cambios

## 2.2.0 · 2026-01-03

- Incremento: MINOR
- Especificaciones: SPEC-002, SPEC-003

- Incluye [SPEC-002](specs/002-legado/spec/overview.md) y SPEC-003 en el texto.

## 2.1.0 · 2026-01-02

- Incremento: MINOR
- Especificaciones: SPEC-001

- Se menciona SPEC-002 en el texto.

## 2.0.0 · 2026-01-01

Versión base.
"""

CANONICAL_EXAMPLE = "## 2.6.0 · 2026-12-18\n\n- Incremento: MINOR\n- Especificaciones: SPEC-009\n\n"


class VersionHistory(unittest.TestCase):
    """Asignaciones históricas y encabezados del registro con una fixture derivada."""
    setUp_files = {
        "CHANGELOG.md": HISTORY_CHANGELOG,
        "core/common.py": 'VERSION = "2.2.0"\n',
        "docs/reference/configuration.md": FILES["docs/reference/configuration.md"].replace("2.1.0", "2.2.0"),
        "specs/001-ejemplo/spec.md": SPEC.replace("- Versión: pendiente", "- Versión: 2.1.0"),
        "specs/002-legado/spec/overview.md": "# Legado\n\nTexto.\n\nMás.\n",
        "specs/003-legado/spec/overview.md": "# Legado\n\nTexto.\n\nMás.\n",
    }
    write, names, edit, assertDetects = Detection.write, Detection.names, Detection.edit, Detection.assertDetects

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        for name, text in self.setUp_files.items():
            self.write(name, text)

    def problems(self):
        return check_versions(self.root, self.names())

    def test_original_assignments_pass(self):
        self.assertEqual(self.problems(), [])

    def test_indented_or_tabbed_headings_are_rejected(self):
        for prefix in (" ", "  ", "   "):
            for place in ("## 2.1.0", "## 2.0.0", "# Cambios\n"):
                with self.subTest(prefix=len(prefix), place=place):
                    heading = f"{prefix}## 2.6.0 · 2026-12-18\n\n"
                    self.write("CHANGELOG.md", HISTORY_CHANGELOG.replace(place, heading + place, 1)
                               if place != "# Cambios\n" else HISTORY_CHANGELOG.replace(place, place + "\n" + heading, 1))
                    self.assertDetects(self.problems(), "CHANGELOG.md: encabezado de versión no canónico")
                    self.assertDetects(self.problems(), "2.6.0")
        self.write("CHANGELOG.md", HISTORY_CHANGELOG.replace("## 2.1.0", "##\t2.6.0 · 2026-12-18\n\n## 2.1.0", 1))
        self.assertDetects(self.problems(), "encabezado de versión no canónico '##\\t2.6.0")

    def test_heading_after_the_base_is_rejected(self):
        self.write("CHANGELOG.md", HISTORY_CHANGELOG + "\n  ## 2.6.0 · 2026-12-18\n\n- Incremento: MINOR\n")
        self.assertDetects(self.problems(), "encabezado de versión no canónico '  ## 2.6.0")

    def test_fully_indented_section_keeps_the_diagnostic(self):
        block = "".join("  " + line + "\n" if line else "\n" for line in CANONICAL_EXAMPLE.splitlines())
        self.write("CHANGELOG.md", HISTORY_CHANGELOG.replace("## 2.1.0", block + "## 2.1.0", 1))
        self.assertDetects(self.problems(), "encabezado de versión no canónico '  ## 2.6.0")

    def test_non_headings_do_not_trigger(self):
        for example in ("  ##x\n", "    ## 2.6.0 · 2026-12-18\n", "\t## 2.6.0 · 2026-12-18\n",
                        "### 2.6.0 · 2026-12-18\n", "  ##\n2.6.0\n",
                        "```markdown\n  ## 2.6.0 · 2026-12-18\n```\n", "<!--\n  ## 2.6.0\n##\t2.6.1\n-->\n"):
            with self.subTest(example=example):
                self.write("CHANGELOG.md", HISTORY_CHANGELOG.replace("## 2.1.0", example + "\n## 2.1.0", 1))
                self.assertEqual(self.problems(), [])

    def test_lost_references_are_named(self):
        for ident, old, new, version in (
            ("SPEC-003", "SPEC-002, SPEC-003\n", "SPEC-002\n", "2.2.0"),
            ("SPEC-002", "SPEC-002, SPEC-003\n", "SPEC-003\n", "2.2.0"),
            ("SPEC-001", "Especificaciones: SPEC-001\n", "Especificaciones: SPEC-009\n", "2.1.0"),
        ):
            with self.subTest(ident=ident):
                self.write("CHANGELOG.md", HISTORY_CHANGELOG.replace(old, new, 1))
                self.assertDetects(self.problems(), f"{ident}: asignación histórica esperada en {version}, "
                                                    "encontrada en ninguna versión")

    def test_shifted_or_duplicated_references_are_named(self):
        shifted = HISTORY_CHANGELOG.replace("SPEC-002, SPEC-003\n", "SPEC-002\n", 1).replace(
            "Especificaciones: SPEC-001", "Especificaciones: SPEC-001, SPEC-003", 1)
        self.write("CHANGELOG.md", shifted)
        self.assertDetects(self.problems(), "SPEC-003: asignación histórica esperada en 2.2.0, encontrada en 2.1.0")
        duplicated = HISTORY_CHANGELOG.replace("Especificaciones: SPEC-001", "Especificaciones: SPEC-001, SPEC-003", 1)
        self.write("CHANGELOG.md", duplicated)
        self.assertDetects(self.problems(), "SPEC-003: asignación histórica esperada en 2.2.0, encontrada en 2.2.0, 2.1.0")

    def test_deleting_a_legacy_folder_does_not_disable_the_table(self):
        shutil.rmtree(self.root / "specs/003-legado")
        self.assertDetects(self.problems(), "SPEC-003: especificación desconocida")
        self.write("CHANGELOG.md", HISTORY_CHANGELOG.replace("SPEC-002, SPEC-003\n", "SPEC-002\n", 1))
        self.assertDetects(self.problems(), "SPEC-003: asignación histórica esperada en 2.2.0")

    def test_valid_record_with_examples_has_no_false_positives(self):
        noisy = HISTORY_CHANGELOG.replace(
            "## 2.1.0", "```markdown\n  ## 2.6.0 · 2026-12-18\n- Especificaciones: SPEC-001\n```\n\n"
            "<!--\n- Especificaciones: SPEC-003\n-->\n\nSPEC-001 se cita en el texto.\n\n## 2.1.0", 1)
        self.write("CHANGELOG.md", noisy)
        self.write("specs/004-borrador/spec.md", SPEC.replace("IN_PROGRESS", "DRAFT"))
        before = {name: (self.root / name).read_bytes() for name in self.names()}
        self.assertEqual(self.problems(), [])
        self.assertEqual({name: (self.root / name).read_bytes() for name in self.names()}, before)


if __name__ == "__main__":
    unittest.main()
