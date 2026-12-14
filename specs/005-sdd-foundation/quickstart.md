# Comprobación manual · SPEC-005

[Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

Ejecuta las órdenes desde la raíz del clon de trabajo con el historial de SPEC-005. La base fija es `1509bca`, que ya incluye los traslados previos del responsable. Si falta Git o ese historial, registra la limitación y repite en un clon completo antes de aprobar la conservación y la no regresión.

Durante la implementación prepara solo los archivos revisados de la tarea, incluidos los nuevos. Los apartados 3 a 5 usan el índice de Git. Comprueba que coincide con los archivos de trabajo antes de ejecutar la suite. En la auditoría final el índice y el árbol versionado deben coincidir con el commit revisado. Respeta los archivos ajenos sin seguimiento. Las pruebas usan repositorios temporales. El apartado 9 puede descargar Ruff.

## 1. Preparación

```bash
git status --short
git diff --exit-code         # sin cambios sin preparar en archivos versionados
git diff --cached --stat     # sin salida en la auditoría final
git log --oneline 1509bca^..HEAD
```

## 2. Cobertura y dependencias

Desde T008, `./custodia test` incluye esta comprobación. Hasta entonces, usa esta versión provisional.

```bash
python3 - specs/005-sdd-foundation <<'EOF'
import re, sys
from pathlib import Path
d = Path(sys.argv[1]); spec = (d / "spec.md").read_text(); tasks = (d / "tasks.md").read_text()
items = re.findall(r"^- \*\*(SPEC-\d+-(?:FR|NFR|AC)-\d+)\*\* \(([^)]*)\)", spec, re.M)
defs = dict(items)
reqs = [i for i in defs if "-AC-" not in i]; acs = [i for i in defs if "-AC-" in i]
ac_reqs = {r for a in acs for r in re.findall(r"SPEC-\d+-N?FR-\d+", defs[a])}
blocks = re.split(r"^### \[[ x]\] ", tasks, flags=re.M)[1:]
field = lambda b, n: (re.search(rf"^- {n}: (.*)$", b, re.M) or [0, ""])[1]
used = {i for b in blocks for i in re.findall(r"SPEC-\d+-\w+-\d+", field(b, "Requisitos") + " " + field(b, "Criterios asociados"))}
deps = {b[:4]: re.findall(r"T\d{3}", field(b, "Dependencias")) for b in blocks}
def cyclic(t, seen=()):
    return t in seen or any(cyclic(x, seen + (t,)) for x in deps.get(t, []))
problems = [f"{r} sin criterio" for r in reqs if r not in ac_reqs] + [f"{i} sin tarea" for i in defs if i not in used]
if not reqs or not acs or not blocks or len(items) != len(defs) or len(deps) != len(blocks):
    problems.append("Faltan definiciones o hay identificadores repetidos")
problems += [f"{t} depende de {x} inexistente" for t in deps for x in deps[t] if x not in deps]
problems += [f"{i} inexistente" for i in used | ac_reqs if i not in defs] + [f"{t} en un ciclo" for t in deps if cyclic(t)]
print(f"{len(reqs)} requisitos, {len(acs)} criterios, {len(blocks)} tareas"); print("\n".join(problems) or "Sin incidencias")
raise SystemExit(bool(problems))
EOF
```

El recuento debe coincidir con el [análisis](analysis.md) de la ronda actual y terminar con `Sin incidencias`.

## 3. Enlaces y anclas

Desde T008, `./custodia test` incluye esta comprobación. Hasta entonces, usa esta versión provisional. Examina solo rutas versionadas. Si se ha añadido por error un documento privado o ignorado, detén la revisión y corrige la selección sin abrirlo.

```bash
python3 - <<'EOF'
import re, subprocess, unicodedata
from pathlib import PurePosixPath
from posixpath import normpath
from urllib.parse import unquote
def git(*args):
    return subprocess.check_output(["git", *args]).decode()
files = {PurePosixPath(n) for n in git("ls-files", "-z").split("\0") if n}
dirs = {parent for f in files for parent in f.parents}
names = sorted(f for f in files if f.suffix == ".md")
if any(f.name == "CLAUDE.local.md" or f.match("docs/auditoria-*.md")
       or any(part.startswith(".") for part in f.parts) for f in names):
    raise SystemExit("Ruta de documentación privada en el índice")
texts = {f: git("show", f":{f}") for f in names}
fence = re.compile(r"^\s*(```|~~~)")
def visible(path):
    inside = False
    for n, line in enumerate(texts[path].splitlines(), 1):
        if fence.match(line):
            inside = not inside
        elif not inside:
            yield n, line
def slug(text):
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text).replace("`", "")
    keep = (c for c in text.strip().lower() if c in " -_" or unicodedata.category(c)[0] in "LMN")
    return "".join(keep).replace(" ", "-")
def anchors(path):
    seen, found = {}, set()
    for _, line in visible(path):
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if m:
            base = slug(m.group(1)); k = seen.get(base, 0)
            found.add(base if k == 0 else f"{base}-{k}"); seen[base] = k + 1
    return found
bad = 0
for f in names:
    for n, line in visible(f):
        line = re.sub(r"`[^`]*`", "", line)
        targets = re.findall(r"\]\(\s*<?([^)\s>]+)>?", line) + re.findall(r"""(?:href|src)=["']([^"']+)""", line)
        for t in targets:
            if re.match(r"^[a-z][a-z0-9+.-]*:", t, re.I):
                continue
            rel, _, frag = t.partition("#")
            dest = PurePosixPath(normpath(f.parent / unquote(rel))) if rel else f
            ok = dest in files or dest in dirs
            if ok and frag and dest in texts:
                ok = unquote(frag) in anchors(dest)
            if not ok:
                bad += 1; print(f"{f}:{n}")
print(f"{len(names)} archivos, {bad} enlaces rotos")
raise SystemExit(bool(bad))
EOF
```

La última línea debe indicar `0 enlaces rotos`.

## 4. Conservación del contenido

Comprueba que cada bloque de los documentos antiguos aparece en `docs/` tras normalizar los destinos de los enlaces, los niveles de encabezado y los espacios. Se ejecuta tras T007 y en la auditoría final. En T010 añade los módulos al final de la tabla de arquitectura para conservar el bloque original. El control admite exclusivamente R1 a R3 de las [reescrituras justificadas](plan.md#reescrituras-justificadas). Comprueba además los párrafos de sustitución frente al plan y la correspondencia por destino de la [tabla de traslados](plan.md#tabla-de-traslados).

```bash
python3 - <<'EOF'
import re, subprocess
def git(*args):
    return subprocess.check_output(["git", *args]).decode()
def norm(text):
    text = re.sub(r"\]\([^)]*\)", "]()", text)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M)
    return " ".join(text.split())
paths = git("ls-files", "-z", "--", "docs/*.md").split("\0")
if any(re.match(r"docs/auditoria-", p) or p.endswith("/CLAUDE.local.md") or "/." in p for p in paths):
    raise SystemExit("Ruta privada en el índice de documentación")
def blocks(text):
    return re.split(r"\n\s*\n", text)
new = {norm(b) for p in paths if p for b in blocks(git("show", f":{p}"))}
missing = 0
for old in ("docs/operacion.md", "docs/entorno.md", "docs/sdd.md", "docs/validacion.md"):
    text = git("show", f"1509bca:{old}")
    for n, block in enumerate(blocks(text), 1):
        if block in ("# Operación", "# Validación de Custodia 2.0"):
            continue  # R1
        if old == "docs/sdd.md":
            if block.startswith("Las propuestas del propio supervisor se guardan en "):
                continue  # R2
            block = block.partition("El archivo [constitution.md]")[0]  # R3
        key = norm(block)
        if block.startswith("| Módulo |") or block.startswith("La [especificación del razonamiento adaptativo]"):
            if any(b.startswith(key) for b in new):
                continue  # Ampliación de la tabla al final o frase nueva tras R3
        if key and key not in new:
            missing += 1
            print(f"{old}, bloque {n}")
print(f"{missing} bloques sin trasladar")
raise SystemExit(bool(missing))
EOF
```

El resultado debe indicar `0 bloques sin trasladar`. Las adiciones R4 y R5 se revisan aparte.

## 5. Privacidad

Revisa los nombres de los archivos preparados antes de ejecutar el control. Se comparan los archivos del índice con la base y se comprueba el cuerpo completo de cada mensaje, incluido el del traslado previo. En un archivo que ya existía en la base solo cuentan las coincidencias nuevas: las demás ya estaban publicadas antes de SPEC-005, como los datos sintéticos de `tests/test_core.py`. El patrón solo admite el directorio sintético `/home/local` y la dirección pública de coautoría autorizada en su línea exacta. La búsqueda es orientativa. Revisa también los diffs de cada commit y las evidencias antes de publicarlas.

```bash
python3 - <<'EOF'
import re, subprocess
from collections import Counter
from pathlib import PurePosixPath
def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL).decode()
def base(name):
    try:
        return git("show", f"1509bca:{name}")
    except subprocess.CalledProcessError:
        return ""
sensitive = re.compile(
    r"/home/(?!local(?![\w.-]))[\w.-]+|/Users/[\w.-]+|[\w.%+-]+@[\w.-]+\.[a-z]{2,}|"
    r"claude\.ai/code|^claude[-]session:|session_[\w-]{20,}|sk-[\w-]{16,}|"
    r"gh[pousr]_[\w-]{20,}|github[_]pat_|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}",
    re.I | re.M)
findings = 0
paths = git("diff", "--cached", "--name-only", "--diff-filter=d", "-z", "1509bca").split("\0")
for name in filter(None, paths):
    p = PurePosixPath(name)
    if (p.name == "CLAUDE.local.md" or p.match("docs/auditoria-*.md")
            or any(part.startswith(".") for part in p.parts)):
        raise SystemExit("Ruta posiblemente privada en el índice")
    new = Counter(sensitive.findall(git("show", f":{name}"))) - Counter(sensitive.findall(base(name)))
    if sensitive.search(name) or new:
        print("Revisar el archivo número", paths.index(name) + 1, "del diff")
        findings += 1
messages = git("log", "--format=%B", "1509bca^..HEAD")
messages = re.sub(r"^Co-Authored-By: Claude Opus 5\.5 <noreply@anthropic\.com>$", "", messages, flags=re.M)
findings += len(sensitive.findall(messages))
print(f"{findings} coincidencias que revisar")
raise SystemExit(bool(findings))
EOF
```

Debe indicar `0 coincidencias que revisar`. No copies las coincidencias en registros públicos.

## 6. No regresión y contrato

```bash
git diff --stat 1509bca -- core web custodia pyproject.toml .gitignore      # sin salida
git diff --stat 1509bca -- tests                                            # solo test_core.py (1 línea) y test_docs.py
git diff --stat 1509bca -- docs/panel.png docs/panel.en.png docs/plan-ejemplo.json   # sin salida
python3 - <<'EOF'
import json, subprocess
from pathlib import Path
first = lambda text: text.split("```json\n", 1)[1].split("\n```", 1)[0]
old = subprocess.run(["git", "show", "1509bca:docs/sdd.md"], capture_output=True, text=True, check=True).stdout
json.loads(first(old))
if first(old) != first(Path("docs/reference/managed-sdd-contract.md").read_text()):
    raise SystemExit("Cambió el bloque JSON del contrato")
print("Manifiesto documentado idéntico")
EOF
```

## 7. Suite

```bash
./custodia test
```

La suite debe devolver `OK` con al menos 171 pruebas más las de `tests/test_docs.py` desde T008 y las mismas omisiones que la línea base. La línea base del 2026-12-14 fue de 171 pruebas sin omisiones en 31,7 s.

## 8. Prueba de reanudación con un agente nuevo

1. Abre una sesión o un subagente sin historial previo ni bifurcación de la conversación del implementador.
2. Indícale solo que es un agente nuevo en este repositorio, que debe usar exclusivamente el contenido versionado del repositorio en el commit revisado y que debe citar archivo y sección en cada respuesta.
3. Antes del cuestionario, pídele que localice la especificación activa y la próxima acción, indicando por orden los documentos consultados hasta identificarlas. Registra el recorrido y comprueba que fueron menos de diez documentos. Después pídele que explique qué documentos debe leer, cómo crear una especificación nueva, cómo asignar identificadores, cómo planificar, cómo descomponer tareas, cuándo puede empezar a implementar, qué pruebas debe ejecutar, cómo solicitar una revisión QA, cuándo una tarea está verificada, cuándo una especificación está completada, cómo hacer commits, cuándo debe pedir autorización y cómo continuar tras una interrupción.
4. Registra en `docs/development/validation.md` el agente y modelo usados, un resumen de cada respuesta con su cita y las respuestas incorrectas o incompletas.

## 9. Estilo

```bash
uvx ruff check tests/test_docs.py tests/test_core.py
```

Si `uvx` no puede obtener Ruff, registra la limitación en la revisión de T008.
