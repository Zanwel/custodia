# Comprobación manual · SPEC-005

[Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

Ejecuta las órdenes desde la raíz del repositorio, en la rama `005-sdd-foundation` y con el árbol limpio. Ninguna orden modifica archivos ni contacta con servicios externos, salvo `uvx` en el apartado 9, que puede descargar Ruff.

## 1. Preparación

```bash
git status --short          # sin salida
git log --oneline main..HEAD
```

## 2. Cobertura y dependencias

Desde T008, `./custodia test` incluye esta comprobación. Hasta entonces, usa esta versión provisional:

```bash
python3 - specs/005-sdd-foundation <<'EOF'
import re, sys
from pathlib import Path
d = Path(sys.argv[1]); spec = (d / "spec.md").read_text(); tasks = (d / "tasks.md").read_text()
defs = dict(re.findall(r"^- \*\*(SPEC-\d+-(?:FR|NFR|AC)-\d+)\*\* \(([^)]*)\)", spec, re.M))
reqs = [i for i in defs if "-AC-" not in i]; acs = [i for i in defs if "-AC-" in i]
ac_reqs = {r for a in acs for r in re.findall(r"SPEC-\d+-N?FR-\d+", defs[a])}
blocks = re.split(r"^### \[[ x]\] ", tasks, flags=re.M)[1:]
field = lambda b, n: (re.search(rf"^- {n}: (.*)$", b, re.M) or [0, ""])[1]
used = {i for b in blocks for i in re.findall(r"SPEC-\d+-\w+-\d+", field(b, "Requisitos") + field(b, "Criterios asociados"))}
deps = {b[:4]: re.findall(r"T\d{3}", field(b, "Dependencias")) for b in blocks}
def cyclic(t, seen=()):
    return t in seen or any(cyclic(x, seen + (t,)) for x in deps.get(t, []))
problems = [f"{r} sin criterio" for r in reqs if r not in ac_reqs] + [f"{i} sin tarea" for i in defs if i not in used]
problems += [f"{i} inexistente" for i in used if i not in defs] + [f"{t} en un ciclo" for t in deps if cyclic(t)]
print(f"{len(reqs)} requisitos, {len(acs)} criterios, {len(blocks)} tareas"); print("\n".join(problems) or "Sin incidencias")
EOF
```

Resultado esperado: `43 requisitos, 43 criterios, 14 tareas` y `Sin incidencias`.

## 3. Enlaces y anclas

Desde T008, `./custodia test` incluye esta comprobación. Hasta entonces, usa esta versión provisional, que recorre el Markdown versionado y el nuevo no ignorado:

```bash
python3 - <<'EOF'
import re, subprocess, unicodedata
from pathlib import Path
from urllib.parse import unquote
root = Path.cwd().resolve()
names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "--", "*.md"],
                       capture_output=True, text=True, check=True).stdout.split()
fence = re.compile(r"^\s*(```|~~~)")
def visible(path):
    inside = False
    for n, line in enumerate(path.read_text().splitlines(), 1):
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
for name in names:
    f = root / name
    for n, line in visible(f):
        line = re.sub(r"`[^`]*`", "", line)
        targets = re.findall(r"\]\(\s*<?([^)\s>]+)>?", line) + re.findall(r"""(?:href|src)=["']([^"']+)""", line)
        for t in targets:
            if re.match(r"^[a-z][a-z0-9+.-]*:", t, re.I):
                continue
            rel, _, frag = t.partition("#")
            dest = (f.parent / unquote(rel)).resolve() if rel else f
            ok = dest.exists() and dest.is_relative_to(root)
            ok = ok and not (frag and dest.suffix == ".md" and unquote(frag) not in anchors(dest))
            if not ok:
                bad += 1; print(f"{name}:{n}: {t}")
print(f"{len(names)} archivos, {bad} enlaces rotos")
EOF
```

Resultado esperado: `0 enlaces rotos`.

## 4. Conservación del contenido

Comprueba que cada bloque de los documentos antiguos aparece en `docs/` tras normalizar los destinos de los enlaces, los niveles de encabezado y los espacios. Se ejecuta tras T007 y en la auditoría final.

```bash
python3 - <<'EOF'
import re, subprocess
from pathlib import Path
def norm(text):
    text = re.sub(r"\]\([^)]*\)", "]()", text)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M)
    return " ".join(text.split())
new = norm("\n\n".join(p.read_text() for p in sorted(Path("docs").rglob("*.md"))))
missing = 0
for old in ("docs/operacion.md", "docs/entorno.md", "docs/sdd.md", "docs/validacion.md"):
    text = subprocess.run(["git", "show", f"1509bca:{old}"], capture_output=True, text=True, check=True).stdout
    for block in re.split(r"\n\s*\n", text):
        if norm(block) and norm(block) not in new:
            missing += 1; print(f"{old}: {norm(block)[:110]}")
print(f"{missing} bloques sin trasladar literalmente")
EOF
```

Resultado esperado: solo los bloques de las reescrituras R1, R2 y R3 de [plan.md](plan.md#reescrituras-justificadas). Un H1 retirado puede no aparecer si su texto existe en otro documento.

## 5. Privacidad

```bash
git diff --name-only --diff-filter=d main -- . ':!specs/005-sdd-foundation/quickstart.md' | xargs -r grep -nIE \
  '(/home/[a-z0-9_-]+/|/Users/[A-Za-z]|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}|claude\.ai/code|session_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16})' \
  | grep -v '/home/local'
git log --format=%B main..HEAD | grep -ci 'claude-session'
```

Resultado esperado: ninguna línea en la primera orden y `0` en la segunda. `/home/local` es el directorio personal dentro del sandbox y se excluye, igual que este archivo, que contiene el propio patrón.

## 6. No regresión y contrato

```bash
git diff --stat main -- core web custodia pyproject.toml .gitignore      # sin salida
git diff --stat main -- tests                                            # solo test_core.py (1 línea) y test_docs.py
git diff --stat main -- docs/panel.png docs/panel.en.png docs/plan-ejemplo.json   # sin salida
python3 - <<'EOF'
import json, subprocess
from pathlib import Path
first = lambda text: json.loads(text.split("```json\n", 1)[1].split("\n```", 1)[0])
old = subprocess.run(["git", "show", "1509bca:docs/sdd.md"], capture_output=True, text=True, check=True).stdout
assert first(old) == first(Path("docs/reference/managed-sdd-contract.md").read_text())
print("Manifiesto documentado idéntico")
EOF
```

## 7. Suite

```bash
./custodia test 2>&1 | tail -4
```

Resultado esperado: `OK` con al menos 171 pruebas más las de `tests/test_docs.py`, y las mismas omisiones que la línea base. La línea base del 2026-12-14 fue de 171 pruebas sin omisiones en 31,7 s.

## 8. Prueba de reanudación con un agente nuevo

1. Abre una sesión o un subagente sin historial previo ni bifurcación de la conversación del implementador.
2. Indícale solo que es un agente nuevo en este repositorio, que debe usar exclusivamente sus archivos y que debe citar archivo y sección en cada respuesta.
3. Pídele que responda: qué documentos debe leer, cómo crear una especificación nueva, cómo asignar identificadores, cómo planificar, cómo descomponer tareas, cuándo puede empezar a implementar, qué pruebas debe ejecutar, cómo solicitar una revisión QA, cuándo una tarea está verificada, cuándo una especificación está completada, cómo hacer commits, cuándo debe pedir autorización y cómo continuar tras una interrupción.
4. Registra en `docs/development/validation.md` el agente y modelo usados, un resumen de cada respuesta con su cita y las respuestas incorrectas o incompletas.

## 9. Estilo

```bash
uvx ruff check tests/test_docs.py tests/test_core.py
```

Si `uvx` no puede obtener Ruff, registra la limitación en la revisión de T008.
