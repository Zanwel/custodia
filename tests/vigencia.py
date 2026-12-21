#!/usr/bin/env python3
"""Lista las aprobaciones de las especificaciones activas con cambios posteriores a su commit revisado.

Solo lee: no modifica archivos ni el índice de Git. Aplica las reglas de invalidación de la política de QA
(specs/qa-policy.md#invalidación) y deja la decisión sobre cada candidato al coordinador.

Códigos de salida: 0 sin candidatos ni errores, 1 con candidatos, 2 con algún error o uso incorrecto.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Los formatos de índice, tareas e informes los fija y comprueba test_docs.py: se reutilizan sus analizadores.
from test_docs import ROW, SHA, TASK, field, parse_tasks, review_rounds, reviewed_commit  # noqa: E402

ACTIVE = ("DRAFT", "IN_SPEC_REVIEW", "CHANGES_REQUESTED", "READY", "IN_PROGRESS", "IN_FINAL_REVIEW", "BLOCKED")
LINK = re.compile(r"\]\((\d{3,}-[a-z0-9-]+)/spec\.md\)")
REPORT = re.compile(r"^(spec-review|final-review|(T\d{3,})-review)\.md$")
ADMIN_TASK = re.compile(r"^- (Estado|Commit|QA|Bloqueo):")
EDITORIAL = re.compile(r"^Revisión editorial: APPROVED\b", re.M)
# Ajustes de versionado: constante, fila de Configuración y encabezados del registro de cambios.
VERSIONING = {
    "core/common.py": re.compile(r"^VERSION = "),
    "docs/reference/configuration.md": re.compile(r"^\| Versión \|"),
    "CHANGELOG.md": re.compile(r"^## \d+\.\d+\.\d+\b"),
}


class Failure(Exception):
    """Error de una revisión: se informa y se sigue con las demás."""


class Repo:
    def __init__(self, root):
        self.root = Path(root)
        self._blobs = None

    def git(self, *args, check=True):
        done = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        if check and done.returncode:
            raise Failure(done.stderr.strip() or f"git {args[0]} falló")
        return done

    def blob(self, commit, path):
        """Contenido de `path` en `commit`, o None si no existe. Un único proceso para todas las lecturas."""
        if self._blobs is None:
            self._blobs = subprocess.Popen(["git", "cat-file", "--batch"], cwd=self.root, stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE)
        self._blobs.stdin.write(f"{commit}:{path}\n".encode())
        self._blobs.stdin.flush()
        # "<sha> <tipo> <tamaño>" o "<objeto> missing" / "<objeto> ambiguous". El objeto puede llevar espacios:
        # se decide por los últimos campos.
        header = self._blobs.stdout.readline().decode(errors="replace").rstrip("\n").rsplit(" ", 2)
        if len(header) != 3 or not header[2].isdigit():
            return None
        data = self._blobs.stdout.read(int(header[2]))
        self._blobs.stdout.read(1)
        return data.decode(errors="replace") if header[1] == "blob" else None

    def close(self):
        if self._blobs is not None:
            self._blobs.stdin.close()
            self._blobs.stdout.close()
            self._blobs.wait()


def last_round(text):
    """(veredicto, commit revisado) de la última ronda. Cualquiera puede ser None si falta."""
    rounds = review_rounds(text)
    if not rounds:
        return None, None
    part = rounds[-1][2]
    lines = [line for line in part.splitlines() if line.strip()]
    m = re.match(r"^- Veredicto: *(\S+) *$", lines[-1]) if lines else None
    return (m.group(1) if m else None), reviewed_commit(part)


def sections(text):
    """{TNNN: texto de su sección con su encabezado} de un tasks.md, con el encabezado de test_docs.py."""
    found, current = {}, None
    for line in text.splitlines(keepends=True):
        m = TASK.match(line.rstrip("\n"))
        if m:
            current = m.group(2)
            found[current] = ""
        elif line.startswith("## ") or line.startswith("### "):
            current = None
        if current:
            found[current] += line
    return found


def task_paths(body):
    """Rutas del campo Archivos de una tarea. «ambos README» equivale a los dos README."""
    value = field(body, "Archivos") or ""
    paths = re.findall(r"`([^`]+)`", value)
    if "ambos README" in value:
        paths += ["README.md", "README.en.md"]
    return [p for p in dict.fromkeys(paths) if p and not p.startswith("/") and ".." not in PurePosixPath(p).parts]


def covered(path, scope):
    return any(path == item or (item.endswith("/") and path.startswith(item)) for item in scope)


class Review:
    """Una revisión aprobada con su alcance y las reglas para normalizar los archivos antes de compararlos."""

    def __init__(self, number, folder, name, task, scope, final):
        self.number, self.folder, self.name, self.task, self.scope, self.final = number, folder, name, task, scope, final

    def normalize(self, path, text):
        """Texto sin las líneas que la política declara no invalidantes. Un cambio que sobrevive es candidato."""
        if text is None:
            return None
        lines = text.splitlines()
        base = f"specs/{self.folder}/"
        if path == base + "tasks.md":
            if self.task:
                lines = sections(text).get(self.task, "").splitlines()
            lines = [re.sub(r"^### \[[ x]\] ", "### [ ] ", line) for line in lines if not ADMIN_TASK.match(line)]
        elif path == base + "spec.md":
            names = ("Estado", "Bloqueo") if self.final else ("Estado", "Bloqueo", "Versión")
            lines = [line for line in lines if not re.match(rf"^- ({'|'.join(names)}):", line)]
        elif path == "specs/index.md":
            lines = [line for line in lines if not re.match(rf"^\|\s*SPEC-{self.number}\s*\|", line)]
        elif path in VERSIONING and not self.final:
            lines = [line for line in lines if not VERSIONING[path].match(line)]
        return "\n".join(lines).strip()  # el espacio en blanco al principio y al final no es un cambio

    def candidate(self, repo, commit, parent, status, path):
        if re.match(r"specs/[^/]+/reviews/", path):
            return False
        if status[0] in "DR":
            return True
        return self.normalize(path, repo.blob(parent, path)) != self.normalize(path, repo.blob(commit, path))


def reviews(repo, number, folder, head):
    """Revisiones de una especificación en HEAD: (etiqueta, Review o None, estado, detalle)."""
    tasks = {tid: entries[0][1] for tid, entries in parse_tasks(repo.blob(head, f"specs/{folder}/tasks.md") or "")[0].items()}
    artifacts = [f"specs/{folder}/"]
    out = []
    listed = repo.git("ls-tree", "--name-only", f"{head}:specs/{folder}/reviews", check=False).stdout.split()
    for name in sorted(listed):
        m = REPORT.match(name)
        if not m:
            continue
        label = f"SPEC-{number} {m.group(2) or m.group(1)}"
        verdict, commit = last_round(repo.blob(head, f"specs/{folder}/reviews/{name}") or "")
        if verdict != "APPROVED":
            out.append((label, None, "sin aprobación vigente", verdict or "sin veredicto"))
            continue
        try:
            if not commit or not SHA.fullmatch(commit):
                raise Failure("el informe no tiene un commit revisado válido")
            if repo.git("rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}", check=False).returncode:
                raise Failure(f"el commit revisado {commit} no existe")
            if repo.git("merge-base", "--is-ancestor", commit, head, check=False).returncode:
                raise Failure(f"el commit revisado {commit} no está en la historia de HEAD")
            if m.group(2):
                task = m.group(2)
                paths = task_paths(tasks.get(task, ""))
                if not paths:
                    raise Failure(f"{task} no tiene rutas en Archivos")
                review = Review(number, folder, name, task, paths + [f"specs/{folder}/tasks.md"], False)
            elif m.group(1) == "spec-review":
                review = Review(number, folder, name, None, artifacts, False)
            else:
                union = [p for body in tasks.values() for p in task_paths(body)]
                review = Review(number, folder, name, None, artifacts + list(dict.fromkeys(union)), True)
            out.append((label, review, "comparar", commit))
        except Failure as error:
            out.append((label, None, "error", str(error)))
    return out


def changes(repo, commit, scope):
    """[(sha, primer padre, estado, ruta original, cuerpo)] de los commits posteriores en la línea principal."""
    # Con -z Git no cita ni escapa las rutas: estado y rutas van separados por NUL.
    text = repo.git("log", "-z", "--reverse", "--first-parent", "-m", "-M", "--name-status",
                    "--format=%x1e%H%x1f%P%x1f%B%x1f", f"{commit}..HEAD", "--", *scope).stdout
    out = []
    for record in text.split("\x1e")[1:]:
        sha, parents, body, files = record.split("\x1f", 3)
        parent = parents.split()[0] if parents.split() else None
        fields = [field for field in files.strip("\n\x00").split("\x00")]
        index = 0
        while index < len(fields):
            status = fields[index].strip()
            if not status:
                index += 1
                continue
            width = 3 if status[0] in "RC" else 2  # renombrado y copia llevan ruta original y nueva
            paths = fields[index + 1:index + width]
            index += width
            if paths and parent:
                out.append((sha, parent, status, paths[0], body))
    return out


def check(repo, review, commit):
    """[(sha corto, ruta)] de los cambios candidatos a invalidar la aprobación."""
    found = []
    for sha, parent, status, path, body in changes(repo, commit, review.scope):
        if not covered(path, review.scope) or EDITORIAL.search(body):
            continue
        if review.candidate(repo, sha, parent, status, path):
            found.append((sha[:7], path))
    return list(dict.fromkeys(found))


def active(index):
    """(número, carpeta) de las filas activas del índice."""
    found = []
    for m in ROW.finditer(index):
        cells = [cell.strip() for cell in m.group(2).split("|")]
        link = LINK.search(m.group(2))
        if len(cells) > 1 and cells[1] in ACTIVE and link:
            found.append((m.group(1), link.group(1)))
    return found


def run(root, out=print):
    repo = Repo(root)
    code = 0
    try:
        head = repo.git("rev-parse", "HEAD").stdout.strip()
        index = repo.blob(head, "specs/index.md")
        if index is None:
            raise Failure("no hay specs/index.md en HEAD")
        for number, folder in active(index):
            for label, review, state, detail in reviews(repo, number, folder, head):
                if state == "sin aprobación vigente":
                    out(f"{label}: sin aprobación vigente ({detail})")
                    continue
                if state == "error":
                    out(f"{label}: error: {detail}")
                    code = 2
                    continue
                try:
                    found = check(repo, review, detail)
                except Failure as error:
                    out(f"{label}: error: {error}")
                    code = 2
                    continue
                if found:
                    out(f"{label}: candidatos: " + ", ".join(f"{sha} {path}" for sha, path in found))
                    code = max(code, 1)
                else:
                    out(f"{label}: vigente")
    except Failure as error:
        out(f"error: {error}")
        return 2
    finally:
        repo.close()
    return code


def main(argv=None, out=print):
    parser = argparse.ArgumentParser(description="Lista las aprobaciones con cambios posteriores a su commit revisado.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]),
                        help="raíz del repositorio (por defecto, la de este archivo)")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    if not (Path(args.root) / ".git").exists():
        out("error: la raíz no es un repositorio de Git")
        return 2
    return run(args.root, out)


if __name__ == "__main__":
    sys.exit(main())
