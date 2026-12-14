"""T007 · Traslado de docs/ por responsabilidades y reescritura de enlaces (SPEC-005).

Uso: python3 -I move_docs.py RAÍZ_DEL_REPOSITORIO

Lee los cuatro documentos antiguos del índice de Git, escribe los destinos de la tabla de
traslados de plan.md, reescribe los enlaces del Markdown versionado y borra los antiguos.
Solo recorre archivos versionados: nunca abre archivos sin seguimiento ni ignorados.
"""

import posixpath
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
MD_LINK = re.compile(r"(\]\()(\s*<?)([^)\s>]+)(>?(?:\s+\"[^\"]*\")?\s*\))")
ATTR = re.compile(r"""(\b(?:href|src)\s*=\s*["'])([^"']+)(["'])""")
OLD = ("docs/operacion.md", "docs/entorno.md", "docs/sdd.md", "docs/validacion.md")
DEFAULT = {
    "docs/operacion.md": "docs/README.md",
    "docs/entorno.md": "docs/reference/agent-environment.md",
    "docs/sdd.md": "docs/reference/managed-sdd-contract.md",
    "docs/validacion.md": "docs/development/validation.md",
}

R2_OLD = "Las propuestas del propio supervisor se guardan en"
R2_NEW = (
    "El desarrollo del propio Custodia no usa este contrato. Sus especificaciones siguen el "
    "[flujo de trabajo](../specs/workflow.md). Las carpetas 001 a 004 de [specs/](../specs/) "
    "conservan el formato de este contrato porque son anteriores a esa adopción."
)
R4 = (
    "Cada sección registra la validación de un cambio concreto. Los recuentos corresponden al momento "
    "de cada registro: la suite tenía 117 pruebas en `065e121`, 142 en `e9d24eb`, 154 en `6041679` "
    "y 171 en `b15dae7`. Para ejecutar las pruebas, consulta [Pruebas](testing.md)."
)
R5 = (
    "Esta guía trata de las especificaciones de los proyectos que gestiona Custodia, con el contrato "
    "[`custodia-sdd/1`](../reference/managed-sdd-contract.md). El desarrollo del propio Custodia sigue "
    "otro procedimiento, descrito en el [flujo de trabajo](../../specs/workflow.md)."
)

# destino: (H1, [(origen, título de la sección, subsecciones excluidas)], texto inicial)
#   H1 None: se promueve la única sección a H1.  H1 "": se conserva el H1 y la introducción del origen.
PLAN = {
    "docs/architecture/overview.md": (None, [("docs/operacion.md", "Arquitectura", ())], None),
    "docs/operations/service-management.md": (
        "Gestión del servicio",
        [("docs/operacion.md", "Instalación y servicio", ()), ("docs/operacion.md", "Actualizar Custodia", ())],
        None,
    ),
    "docs/guides/managed-projects.md": (
        "Proyectos gestionados",
        [("docs/operacion.md", "Estados de un proyecto", ()), ("docs/operacion.md", "Supervisores externos", ())],
        None,
    ),
    "docs/architecture/scheduling-and-concurrency.md": (None, [("docs/operacion.md", "Cola", ())], None),
    "docs/architecture/orchestration.md": (None, [("docs/operacion.md", "Ciclo de una tarea", ())], None),
    "docs/architecture/recovery.md": (
        "Vigilancia y recuperación",
        [
            ("docs/operacion.md", "Vigilante de sesión", ()),
            ("docs/operacion.md", "Recuperación", ("Razonamiento del modelo local",)),
        ],
        None,
    ),
    "docs/architecture/reasoning.md": (None, [("docs/operacion.md", "Razonamiento del modelo local", ())], None),
    "docs/guides/spec-driven-development.md": (
        "SDD en proyectos gestionados",
        [
            ("docs/operacion.md", "Documentación con agentes", ()),
            ("docs/sdd.md", "Importar una especificación existente", ()),
            ("docs/sdd.md", "Releer una especificación", ()),
        ],
        R5,
    ),
    "docs/architecture/telemetry.md": (None, [("docs/operacion.md", "Telemetría", ())], None),
    "docs/architecture/state-and-persistence.md": (None, [("docs/operacion.md", "Datos", ())], None),
    "docs/operations/backup-and-restore.md": (None, [("docs/operacion.md", "Copias de seguridad y traslado", ())], None),
    "docs/guides/troubleshooting.md": (None, [("docs/operacion.md", "Diagnóstico", ())], None),
    "docs/reference/managed-sdd-contract.md": (
        "",
        [("docs/sdd.md", "Estructura", ()), ("docs/sdd.md", "Manifiesto", ()), ("docs/sdd.md", "Validación", ())],
        None,
    ),
    "docs/reference/agent-environment.md": ("", [], None),
    "docs/development/testing.md": (
        "Pruebas",
        [
            ("docs/validacion.md", "Cómo reproducir las pruebas", ()),
            ("docs/validacion.md", "Cobertura", ()),
            ("docs/validacion.md", "Pruebas con inferencia real", ()),
            ("docs/validacion.md", "Límites", ()),
        ],
        None,
    ),
    "docs/development/validation.md": (
        "Registro de validación",
        [
            ("docs/validacion.md", "Actualización desde GitHub", ()),
            ("docs/validacion.md", "Razonamiento adaptativo", ()),
            ("docs/validacion.md", "Correcciones de la auditoría (13-12-2026)", ()),
            ("docs/validacion.md", "Comprobación de la documentación", ()),
        ],
        R4,
    ),
}
WHOLE = {"docs/reference/agent-environment.md": "docs/entorno.md"}
PREAMBLE = {"docs/reference/managed-sdd-contract.md": "docs/sdd.md"}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def slug(text):
    """Ancla de un encabezado con las reglas de GitHub."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text).replace("`", "")
    keep = (c for c in text.strip().lower() if c in " -_" or unicodedata.category(c)[0] in "LMN")
    return "".join(keep).replace(" ", "-")


def headings(lines):
    """(índice, nivel, título) de cada encabezado fuera de bloques de código."""
    out, inside = [], False
    for n, line in enumerate(lines):
        if FENCE.match(line):
            inside = not inside
            continue
        m = None if inside else HEADING.match(line)
        if m:
            out.append((n, len(m.group(1)), m.group(2)))
    return out


def section(lines, title, exclude=()):
    """Líneas de la sección con ese título, hasta el siguiente encabezado de igual o menor nivel."""
    hs = headings(lines)
    found = [(n, lvl) for n, lvl, t in hs if t == title]
    if len(found) != 1:
        raise SystemExit(f"Sección «{title}»: {len(found)} coincidencias")
    start, level = found[0]
    end = next((n for n, lvl, _ in hs if n > start and lvl <= level), len(lines))
    chunk = lines[start:end]
    for ex in exclude:
        sub = section(chunk, ex)
        first = chunk.index(sub[0])
        chunk = chunk[:first] + chunk[first + len(sub):]
    return chunk


def preamble(lines):
    """H1 e introducción: todo lo anterior al primer encabezado de nivel 2."""
    first = next(n for n, lvl, _ in headings(lines) if lvl == 2)
    return lines[:first]


def shift(lines, delta):
    out, inside = [], False
    for line in lines:
        if FENCE.match(line):
            inside = not inside
        m = None if inside else HEADING.match(line)
        if m and delta:
            level = len(m.group(1)) + delta
            if not 1 <= level <= 6:
                raise SystemExit(f"Nivel fuera de rango: {line}")
            line = "#" * level + " " + m.group(2)
        out.append(line)
    return out


def tidy(lines):
    out = []
    for line in lines:
        if line.strip() == "" and (not out or out[-1].strip() == ""):
            continue
        out.append(line.rstrip())
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


source = {name: git("show", f":{name}").splitlines() for name in OLD}
built, anchor_map = {}, {}
for dest, (h1, parts, intro) in PLAN.items():
    pieces = []
    if dest in WHOLE:
        pieces.append((source[WHOLE[dest]], WHOLE[dest]))
    if dest in PREAMBLE:
        pieces.append((preamble(source[PREAMBLE[dest]]) + [""], PREAMBLE[dest]))
    if h1:
        pieces.append(([f"# {h1}", ""], None))
    if intro:
        pieces.append(([intro, ""], None))
    for origin, title, exclude in parts:
        chunk = section(source[origin], title, exclude)
        level = HEADING.match(chunk[0]).group(1).count("#")
        delta = (1 - level) if h1 is None else (2 - level) if h1 else 0
        pieces.append((shift(chunk, delta) + [""], origin))
    built[dest] = pieces
    for lines, origin in pieces:
        if origin is None:
            continue
        for _, _, title in headings(lines):
            anchor_map[(origin, slug(title))] = (dest, slug(title))

# R2: el párrafo de las propuestas del supervisor se sustituye. Sus enlaces están escritos desde docs/.
hits = 0
for lines, origin in built["docs/reference/managed-sdd-contract.md"]:
    for n, line in enumerate(lines):
        if line.startswith(R2_OLD):
            lines[n] = R2_NEW
            hits += 1
if hits != 1:
    raise SystemExit(f"R2: se esperaba un párrafo y hay {hits}")


def rewrite_target(target, holder_old, holder_new):
    """Reescribe un destino relativo escrito en holder_old para que funcione desde holder_new."""
    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
        return target
    rel, hashmark, frag = target.partition("#")
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(holder_old), rel)) if rel else holder_old
    if resolved not in DEFAULT and holder_old == holder_new:
        return target
    if resolved in DEFAULT:
        if frag:
            if (resolved, frag) not in anchor_map:
                raise SystemExit(f"Ancla sin destino: {resolved}#{frag} (en {holder_old})")
            resolved, frag = anchor_map[(resolved, frag)]
        else:
            resolved = DEFAULT[resolved]
    if resolved == holder_new and frag:
        return f"#{frag}"
    out = posixpath.relpath(resolved, posixpath.dirname(holder_new) or ".")
    if rel.endswith("/") and not out.endswith("/"):
        out += "/"
    return out + (f"#{frag}" if hashmark else "")


def rewrite(lines, holder_old, holder_new):
    out, inside, count = [], False, 0
    for line in lines:
        if FENCE.match(line):
            inside = not inside
        elif not inside:
            def md(m):
                nonlocal count
                new = rewrite_target(m.group(3), holder_old, holder_new)
                count += new != m.group(3)
                return m.group(1) + m.group(2) + new + m.group(4)

            def attr(m):
                nonlocal count
                new = rewrite_target(m.group(2), holder_old, holder_new)
                count += new != m.group(2)
                return m.group(1) + new + m.group(3)

            line = ATTR.sub(attr, MD_LINK.sub(md, line))
        out.append(line)
    return out, count


report = []
for dest, pieces in built.items():
    if (ROOT / dest).exists():
        raise SystemExit(f"El destino ya existe: {dest}")
    lines, total = [], 0
    for chunk, origin in pieces:
        new, n = rewrite(chunk, origin or dest, dest)
        lines += new
        total += n
    text = tidy(lines)
    (ROOT / dest).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / dest).write_text(text, encoding="utf-8")
    report.append(f"{dest}: {len(text.splitlines())} líneas, {total} enlaces reescritos")

names = [n for n in git("ls-files", "-z", "--", "*.md").split("\0") if n]
for name in names:
    if name in OLD or name in built:
        continue
    path = ROOT / name
    original = path.read_text(encoding="utf-8")
    new, n = rewrite(original.splitlines(), name, name)
    if n:
        path.write_text("\n".join(new) + ("\n" if original.endswith("\n") else ""), encoding="utf-8")
        report.append(f"{name}: {n} enlaces reescritos")

git("rm", "-q", "--", *OLD)
test = ROOT / "tests/test_core.py"
code = test.read_text(encoding="utf-8")
if code.count('BASE / "docs/sdd.md"') != 1:
    raise SystemExit("tests/test_core.py: la ruta del contrato no aparece una sola vez")
test.write_text(code.replace('BASE / "docs/sdd.md"', 'BASE / "docs/reference/managed-sdd-contract.md"'),
                encoding="utf-8")
report.append("tests/test_core.py: ruta del contrato actualizada")
print("\n".join(report))
print(f"{len(anchor_map)} anclas trasladadas")
