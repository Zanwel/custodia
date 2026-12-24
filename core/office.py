"""Registro persistente, planificación y cambios de estado.

Custodia es la fuente de verdad: proyectos, tareas, sesiones, errores y checkpoints viven en
.local/projects.json y en Git. Los agentes son reemplazables: una sesión puede morir en
cualquier momento y el trabajo continúa desde el último estado persistido.
"""

import copy
import datetime
import filecmp
import hashlib
import os
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import time
import traceback
import uuid
from collections import namedtuple
from contextlib import ExitStack, contextmanager
from pathlib import Path

from . import agents, artifacts, authoring, legacy, reasoning, sandbox, spec, stream
from .common import (
    BASE,
    DATA,
    ROOT,
    VERSION,
    Fault,
    Occupied,
    configured,
    context7_secret,
    dependencies,
    flag,
    git,
    git_read_limited,
    health,
    lock,
    now,
    read,
    save,
    settings,
    validate,
)
from .providers import EFFORTS, Watcher
from .telemetry import Meter, Turn, valid_count

IGNORE = """node_modules/
.venv/
__pycache__/
*.pyc
.env
.env.*
!.env.example
*.pem
*.key
dist/
coverage/
test-results/
.custodia/
"""
NOTES = ".custodia/notas"
TASK_ID = re.compile(r"[A-Z][A-Z0-9]{0,7}(?:\.[0-9]{1,3})?")
LIMITS = dict(stalls=3, failures=4, qa=4, retries=10, same=4)
LIGHT_LIMIT = 1 << 30  # bytes de objetos Git por encima de los cuales las copias llevan un .git superficial
LIGHT_DEPTH = 2
GROWTH_LIMIT = 128 << 20  # aumento del almacén de objetos en un punto de control que se avisa
GROWTH_TOTAL = 2 << 30  # tamaño total del almacén que se avisa
EVENTS = 1000  # eventos del historial de cada proyecto
GROWTH_STEP = 1 << 30  # aumento del almacén desde el último aviso de tamaño total que lo repite
REUSE_MIN = 10 * 60 * 1000  # ms: una comprobación más corta se repite siempre tras la revisión
REUSE_AGE = 24 * 3600 * 1000  # ms: antigüedad máxima de la evidencia de una comprobación
CLEAR_FAILURES = 5  # pruebas que fallan a la vez en una comprobación larga y hacen inútil repetirla
CHECK_TIMES = 20  # comandos cuya duración recuerda cada proyecto
DIRTY_LIMIT = 3  # descartes consecutivos de QA de una misma entrega antes de bloquear la tarea
ROUNDS = (600, 1800, 7200)  # esperas de las rondas de recuperación; después, bloqueo
DOC_ATTEMPTS = 8
RISK = re.compile(r"(^|/)(\.env(\..*)?|id_(rsa|ed25519)|credentials\.json|\.npmrc|.*\.(key|pem))$", re.I)
MODES = ("spec", "watch", "plan")
ALLOWED = (Path.home(), Path("/mnt"), Path("/media"), Path("/srv"), Path("/data"))
# Extensiones cuyo cambio en la copia de QA es de seguimiento (documentos y capturas), no del producto.
TRACKING = frozenset({".md", ".markdown", ".rst", ".adoc", ".png", ".jpg", ".jpeg", ".gif", ".webp"})
CHANGES_KEPT = 200
PRODUCTIVITY_PHASES = ("DEV", "FIX", "QA")
PRODUCTIVITY_TIME = ("copy_ms", "agent_ms", "check_ms", "retry_ms", "git_ms", "other_ms")
PRODUCTIVITY_SPLIT = ("wait_first_ms", "generation_ms", "outside_ms")
PRODUCTIVITY_ROW = ("turns", "active_ms", *PRODUCTIVITY_TIME, "attempts", "tools", *PRODUCTIVITY_SPLIT,
                    "split_turns", "requests", "known_in", "known_out", "input", "output")
PRODUCTIVITY_TOTALS = ("since_ms", "approved", "weight", "eligible_first", "first", "fixes", "dirty_out")
PRODUCTIVITY_CYCLE = ("since_ms", "qa_turns", "fixes")


def text(value, name, limit):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit or "\0" in value:
        raise Fault(f"{name} debe tener entre 1 y {limit} caracteres.")
    return value.strip()


def optional(value, name, limit):
    return text(value, name, limit) if isinstance(value, str) and value.strip() else ""


class Halt(Fault):
    """Situación que exige una persona: Custodia no la reintenta sola."""


class Either:
    """Parada global o cancelación de un proyecto concreto."""

    def __init__(self, *events):
        self.events = events

    def is_set(self):
        return any(e.is_set() for e in self.events)

    def wait(self, seconds):
        deadline = time.monotonic() + seconds
        while not self.is_set():
            left = deadline - time.monotonic()
            if left <= 0:
                return False
            self.events[-1].wait(min(left, 0.1))
        return True


def blank_task(key, title, accept, check="", **extra):
    t = dict(
        id=key,
        title=title,
        accept=accept,
        status="pending",
        phase="DEV",
        failures=0,
        stalls=0,
        retries=0,
        rounds=0,
        same=0,
        note="",
        qa=0,
        check=check,
        weight=1,
        deps=[],
        refs=[],
        files=[],
        visual=False,
        retry=0,
    )
    t.update(extra)
    return t


def make_tasks(rows, start=0, taken=(), *, from_spec=False):
    # La especificación validada incluye una auditoría generada aparte del límite del plan.
    if not isinstance(rows, list) or not 1 <= len(rows) <= spec.LIMIT + int(from_spec):
        raise Fault("Incluye entre 1 y 400 tareas.")
    tasks = []
    used = set(taken)
    for i, r in enumerate(rows, start + 1):
        if not isinstance(r, dict):
            raise Fault("Formato de tarea incorrecto.")
        key = r.get("id") or f"T{i:03}"
        if not isinstance(key, str) or not TASK_ID.fullmatch(key) or key in used:
            raise Fault("Identificador de tarea no válido o repetido: " + str(key)[:20])
        used.add(key)
        # Una adopción puede traer trabajo ya aceptado por el proceso anterior.
        done = r.get("done") is True
        weight = r.get("weight", 1)
        t = blank_task(
            key,
            text(r.get("title"), "Tarea", 280),
            text(r.get("accept"), "Criterio", 2800),
            text(r.get("check"), "Prueba de tarea", 1000) if r.get("check") else "",
            weight=weight if from_spec or (type(weight) is int and 1 <= weight <= 8) else 1,
            deps=list(dict.fromkeys(d for d in r.get("deps") or [] if isinstance(d, str)))[:spec.LIMIT],
            refs=[d for d in r.get("refs") or [] if isinstance(d, str)][:60],
            files=[d for d in r.get("files") or [] if isinstance(d, str)][:30],
            visual=r.get("visual") is True,
            audit=r.get("audit") is True,
            milestone=r["milestone"] if isinstance(r.get("milestone"), str) else "",
        )
        if done:
            t.update(status="done", phase="QA", note="Completada antes de la adopción.")
        elif t["audit"]:
            t["phase"] = "QA"
        tasks.append(t)
    return tasks


def migrate_task(t):
    for k, v in dict(weight=1, deps=[], refs=[], files=[], visual=False, retry=0, same=0, rounds=0, retries=0, milestone="").items():
        t.setdefault(k, copy.copy(v))
    return t


DOCS_COMMIT = "Custodia · documentación SDD · "
UNDO_COMMIT = "Custodia · ampliación cancelada"


def authoring_details(d):
    """Indicaciones opcionales para el agente que documenta."""
    names = dict(stack="Tecnologías", must="Imprescindible", avoid="Límites", style="Estilo")
    found = {k: optional(d.get(k), name, 4000) for k, name in names.items()}
    return {k: v for k, v in found.items() if v}


def exclude(work):
    """Añade las exclusiones de Custodia a .git/info/exclude sin tocar archivos versionados."""
    file = work / ".git/info/exclude"
    if file.is_symlink():
        raise Halt("Exclusiones de Git enlazadas")
    file.parent.mkdir(exist_ok=True)
    current = file.read_text() if file.is_file() else ""
    missing = [r for r in IGNORE.splitlines() if r and r not in current.splitlines()]
    if missing:
        with file.open("a") as out:
            out.write(("\n" if current and not current.endswith("\n") else "") + "\n".join(missing) + "\n")


def notes(work, key, limit=3500):
    """Final de las notas del agente, sin seguir enlaces que lleven fuera de la copia."""
    path = work / NOTES / (key + ".md")
    for part in (work / ".custodia", work / NOTES, path):
        if part.is_symlink():
            return ""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return ""
    with os.fdopen(fd, "rb") as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode):
            return ""
        f.seek(max(0, info.st_size - limit))
        return stream.clean(f.read(limit).decode(errors="replace"), limit)


def verify_files(path):
    names = git(path, "ls-files", "-z").split("\0")
    for s in names:
        if s and RISK.search(s) and not s.endswith(".env.example"):
            raise Fault("Archivo privado detectado en el índice: " + s[:80] + ". Retíralo antes de continuar.")


Change = namedtuple("Change", "path kind")


class Changes(list):
    """Diferencias de la copia con el original, con las de producto o pruebas primero y su total."""

    total = 0


def changed_review_files(work, review, tolerate=False):
    """Compara la copia cerrada con el original, sin ejecutar filtros Git de la revisión.

    Devuelve todas las diferencias de las rutas versionadas como `Change(path, kind)`. Con `tolerate`, el cambio de
    contenido de un archivo regular de documentación o de imagen es de seguimiento. Cualquier otra diferencia es de
    producto o pruebas.
    """
    entries = git(work, "ls-files", "--stage", "--recurse-submodules", "-z", raw=True)
    found = []
    safe_parents = set()
    for entry in entries.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        path = Path(os.fsdecode(name))
        label = name.decode(errors="replace")
        if path.is_absolute() or ".." in path.parts:
            raise Halt("El índice contiene una ruta no válida.")
        parent = path.parent
        if parent not in safe_parents:
            if any((work / ancestor).is_symlink() or (review / ancestor).is_symlink()
                   for ancestor in (parent, *parent.parents)):
                found.append(Change(label, "producto"))
                continue
            safe_parents.add(parent)
        original, copied = work / path, review / path
        try:
            mode = original.lstat().st_mode
        except FileNotFoundError:
            if copied.exists() or copied.is_symlink():
                found.append(Change(label, "producto"))
            continue
        try:
            other = copied.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            found.append(Change(label, "producto"))
            continue
        kind = None
        if stat.S_IFMT(mode) != stat.S_IFMT(other):
            kind = "producto"
        elif stat.S_ISLNK(mode):
            if original.readlink() != copied.readlink():
                kind = "producto"
        elif stat.S_ISREG(mode):
            if bool(mode & stat.S_IXUSR) != bool(other & stat.S_IXUSR):
                kind = "producto"
            elif not filecmp.cmp(original, copied, shallow=False):
                kind = "seguimiento" if tolerate and path.suffix.lower() in TRACKING else "producto"
        elif not (meta.startswith(b"160000 ") and stat.S_ISDIR(mode)):
            kind = "producto"
        if kind:
            found.append(Change(label, kind))
    found.sort(key=lambda change: change.kind != "producto")
    changes = Changes(found[:CHANGES_KEPT])
    changes.total = len(found)
    return changes


def only_tracking(work, before, after):
    """Si entre dos commits solo cambia el contenido de documentos o imágenes ya versionados.

    Usa la misma clasificación que `changed_review_files`. Sin cambios, o si Git no puede compararlos, es falso.
    """
    try:
        raw = git(work, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", "--ignore-submodules=none",
                  before, after, raw=True)
    except (Fault, OSError, subprocess.SubprocessError):
        return False
    fields = raw.split(b"\0")[:-1]
    for meta, name in zip(fields[::2], fields[1::2], strict=True):
        # Un alta, una baja y un cambio de tipo o de permiso tienen modos distintos.
        old, new = meta.lstrip(b":").split(b" ")[:2]
        if old != new or not old.startswith(b"100"):
            return False
        if Path(os.fsdecode(name)).suffix.lower() not in TRACKING:
            return False
    return bool(fields)


def stalled_note(note, saved):
    """Nota para la sesión que sigue a un relevo que no cambió código ni pruebas."""
    advice = (
        "Si el criterio está cumplido, no cambies de estrategia: haz una comprobación breve y entrega con OK. "
        "Si falta algo, complétalo en esta sesión." if saved
        else "Completa en esta sesión lo que falte del criterio."
    )
    return f"Ese relevo no cambió código ni pruebas. {advice} Nota de la sesión: {note}"


def short_path(path, limit=50):
    """Ruta sin caracteres de control y recortada por la izquierda, conservando el final."""
    text = re.sub(r"\s+", " ", stream.clean(path, len(path)))
    return text if len(text) <= limit else "…" + text[-(limit - 1):]


def listed_paths(changes, shown=5):
    """Hasta cinco rutas, con las de producto o pruebas primero, y cuántas quedan fuera."""
    names = ", ".join(short_path(c.path) for c in changes[:shown])
    return names + (f" (y {changes.total - shown} más)" if changes.total > shown else "")


def dirty_event(verdict, changes):
    """Texto del historial para un dictamen descartado: dictamen, total y rutas (FR-005)."""
    name = verdict if verdict in ("OK", "DONE", "FAIL", "YIELD") else "sin dictamen"
    return f"{name} · {changes.total} {'archivo' if changes.total == 1 else 'archivos'} · {listed_paths(changes)}"


def dirty_hint(changes):
    """Nota para la revisión siguiente: las rutas y la orden de no tocarlas, sin el dictamen (FR-007)."""
    return f"La copia de la revisión anterior modificó archivos versionados: {listed_paths(changes)}. No los modifiques."


def store_size(work):
    """Bytes del almacén de objetos de Git, sin seguir enlaces."""
    total = 0
    for folder, _, names in os.walk(Path(work) / ".git/objects", followlinks=False):
        for name in names:
            try:
                total += os.lstat(os.path.join(folder, name)).st_size
            except OSError:
                pass
    return total


def light_blocker(work):
    """Motivo por el que el repositorio no admite un .git superficial, o cadena vacía si lo admite."""
    git_dir = Path(work) / ".git"
    if git_dir.is_symlink() or not git_dir.is_dir():
        return ".git no es una carpeta"
    for marker, reason in (("objects/info/alternates", "usa objetos alternos"), ("shallow", "ya es superficial"),
                           ("modules", "tiene submódulos"), ("lfs", "usa LFS")):
        if os.path.lexists(git_dir / marker):
            return reason
    if any(git_dir.glob("sharedindex.*")):
        return "usa un índice dividido"
    if re.search(rb"(?m)^160000 ", git(work, "ls-files", "--stage", raw=True)):
        return "tiene submódulos"
    return ""


def build_light_git(work, folder):
    """.git con los dos últimos commits y la configuración del original, sin remotos ni rutas de origen."""
    clone = folder / "clone"
    git(folder, "clone", "-q", "--depth", str(LIGHT_DEPTH), "--no-local", "--no-checkout",
        Path(work).resolve().as_uri(), str(clone), timeout=900)
    light = clone / ".git"
    shutil.copyfile(Path(work) / ".git/config", light / "config")
    shutil.rmtree(light / "refs/remotes", ignore_errors=True)
    packed = light / "packed-refs"
    if packed.exists():
        keep = [line for line in packed.read_text().splitlines(True) if "refs/remotes/" not in line]
        packed.write_text("".join(keep))
    head = git(work, "rev-parse", "HEAD")
    if git(folder, "--git-dir", str(light), "rev-parse", "HEAD") != head:
        raise Fault("El .git ligero no coincide con HEAD.")
    return light


def light_source(work, tmp, report):
    """.git ligero de esta ejecución o None. Se decide una vez y se recuerda en la carpeta temporal."""
    tmp = Path(tmp)
    ready, off = tmp / "light-git", tmp / "light-off"
    if ready.is_dir():
        return ready
    if off.exists():
        return None
    try:
        if store_size(work) <= LIGHT_LIMIT:
            off.write_text("")
            return None
        blocker = light_blocker(work)
        if blocker:
            off.write_text(blocker)
            report(f"Copias completas de .git: el repositorio {blocker}.")
            return None
        stage = tmp / "light-stage"
        stage.mkdir()
        shutil.move(build_light_git(work, stage), ready)
        shutil.rmtree(stage, ignore_errors=True)
        return ready
    except (OSError, Fault, subprocess.SubprocessError, ValueError) as e:
        shutil.rmtree(tmp / "light-stage", ignore_errors=True)
        shutil.rmtree(ready, ignore_errors=True)
        off.write_text("fallo")
        report("Copias completas de .git: no se pudo preparar la copia ligera · " + stream.clean(e, 160))
        return None


def copy_repository(work, dest, ignore, tmp, report=lambda note: None):
    """Copia el árbol de trabajo. Si el almacén es muy grande, el .git de la copia solo lleva los dos últimos commits."""
    light = light_source(work, tmp, report)
    if light is None:
        shutil.copytree(work, dest, symlinks=True, ignore=ignore)
        return

    def skip(folder, names):
        names = set(ignore(folder, names))
        return names | {".git"} if os.path.samefile(folder, work) else names

    try:
        shutil.copytree(work, dest, symlinks=True, ignore=skip)
        shutil.copytree(light, Path(dest) / ".git", symlinks=True)
        for name in ("index", "info/exclude", "info/attributes"):
            source = Path(work) / ".git" / name
            if source.exists():
                (Path(dest) / ".git" / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, Path(dest) / ".git" / name)
    except (OSError, shutil.Error) as e:
        shutil.rmtree(dest, ignore_errors=True)
        shutil.rmtree(light, ignore_errors=True)
        (Path(tmp) / "light-off").write_text("fallo")
        report("Copias completas de .git: falló la copia ligera · " + stream.clean(e, 160))
        shutil.copytree(work, dest, symlinks=True, ignore=ignore)


RELEASABLE = frozenset({"review", "gate-1", "gate-2"})
RELEASE_NOTE = "No se pudo liberar una copia temporal antes de tiempo. Se limpiará al terminar la ejecución."


def release_copy(tmp, name, report=lambda note: None):
    """Elimina una copia desechable ya agotada: un hijo directo de nombre fijo de la carpeta temporal.

    No sigue enlaces, no recibe rutas del modelo y no oculta el resultado original si falla."""
    if name not in RELEASABLE:
        raise ValueError(name)
    path = Path(tmp) / name

    try:
        if path.is_symlink():
            path.unlink()
        elif path.exists():
            # Un proceso aislado pudo dejar carpetas sin permisos. Se abren antes de borrar, sin seguir enlaces.
            pending = [path]
            while pending:
                folder = pending.pop()
                try:
                    os.chmod(folder, 0o700)
                    with os.scandir(folder) as entries:
                        pending.extend(Path(e.path) for e in entries if e.is_dir(follow_symlinks=False))
                except OSError:
                    pass
            shutil.rmtree(path)
    except OSError:
        report(RELEASE_NOTE)


def store_bytes(work):
    """Bytes que ocupa el almacén de objetos, sueltos y empaquetados, según git count-objects."""
    values = dict(line.split(": ", 1) for line in git(work, "count-objects", "-v").splitlines() if ": " in line)
    return (int(values.get("size", 0)) + int(values.get("size-pack", 0))) * 1024


IMAGE_SUFFIXES = (b".png", b".jpg", b".jpeg", b".gif", b".webp", b".avif")
IMAGE_LIMIT = 2 << 20
IMAGE_RECORD_LIMIT = 4096
IMAGE_TIMEOUT = 5


def checkpoint_images(work, before, after, stop):
    """Cuenta rutas de imágenes y bytes lógicos de blobs únicos; None si la medición queda incompleta."""
    deadline = time.monotonic() + IMAGE_TIMEOUT
    try:
        if len(before) not in (40, 64):
            return None
        oid = rb"[0-9a-f]{%d}" % len(before)
        if any(not re.fullmatch(oid, rev.encode("ascii")) for rev in (before, after)):
            return None
        changes = git_read_limited(
            work, "diff-tree", "-r", "--raw", "--no-abbrev", "--no-renames", "--no-commit-id",
            "--no-ext-diff", "--no-textconv", "-z", before, after, "--",
            deadline=deadline, limit=IMAGE_LIMIT, stop=stop,
        )
        if not changes:
            return dict(added=0, updated=0, size=0)
        fields = changes.split(b"\0", 2 * IMAGE_RECORD_LIMIT + 1)
        if fields[-1] or len(fields) % 2 == 0 or len(fields) > 2 * IMAGE_RECORD_LIMIT + 1:
            return None

        metadata = re.compile(rb":[0-7]{6} ([0-7]{6}) " + oid + rb" (" + oid + rb") ([ADMT])")
        blobs = set()
        added = updated = 0
        for header, path in zip(fields[0:-1:2], fields[1::2]):
            match = metadata.fullmatch(header)
            if not match or not path:
                return None
            mode, blob, status = match.groups()
            if status == b"D" or mode not in (b"100644", b"100755") or not path.lower().endswith(IMAGE_SUFFIXES):
                continue
            blobs.add(blob)
            added += status == b"A"
            updated += status != b"A"

        size = 0
        if blobs:
            ordered = sorted(blobs)
            with tempfile.TemporaryFile() as batch:
                batch.write(b"\n".join(ordered) + b"\n")
                batch.seek(0)
                data = git_read_limited(work, "cat-file", "--batch-check",
                                        deadline=deadline, limit=IMAGE_LIMIT - len(changes), stop=stop, stdin=batch)
            rows = data.split(b"\n")
            if rows[-1] or len(rows) != len(ordered) + 1:
                return None
            for blob, row in zip(ordered, rows[:-1]):
                match = re.fullmatch(blob + rb" blob ([0-9]{1,20})", row)
                if not match:
                    return None
                size += int(match[1])
        if stop.is_set() or time.monotonic() >= deadline:
            return None
        return dict(added=added, updated=updated, size=size)
    except (OSError, Fault, ValueError):
        return None


def image_note(images):
    if images is None:
        return "Medición de imágenes versionadas incompleta"
    added, updated = images["added"], images["updated"]
    if not added and not updated:
        return ""
    return (
        f"Imágenes versionadas · {added} {'nueva' if added == 1 else 'nuevas'}, "
        f"{updated} {'actualizada' if updated == 1 else 'actualizadas'} · "
        f"{images['size']} bytes lógicos de contenido único en el cambio. "
        "Para capturas temporales usa CUSTODIA_SCREENSHOTS_DIR. "
        "Revisa si las pruebas regeneran imágenes ya seguidas."
    )


def growth_note(growth, kinds):
    mib = lambda n: f"{n / (1 << 20):.0f} MiB"
    size = (f"El repositorio creció {mib(growth['delta'])} en este punto de control y su almacén ocupa "
            if "delta" in kinds else "El almacén del repositorio ocupa ")
    return (f"{size}{mib(growth['total'])}. Suele deberse a binarios, como capturas, que las pruebas del proyecto "
            "regeneran y versionan: cada punto de control los guarda de nuevo.")


def checkpoint(folder, label):
    git(folder, "add", "-A", "--", ".")
    verify_files(folder)
    if git(folder, "diff", "--cached", "--name-only"):
        git(folder, "commit", "-qm", label)
    return git(folder, "rev-parse", "HEAD")


def record(p, kind, note):
    p["updated"] = now()
    p["events"] = (p["events"] + [dict(kind=kind, text=stream.clean(note, 420), at=p["updated"])])[-EVENTS:]


def effort_event(p, task, message):
    record(p, "reasoning", f"{task} · {message}")
    p["events"][-1].update(task=task, message=message, effort=p["reasoning"]["effort"])


def safe_folder(raw, managed=(), roots=()):
    """Carpeta de proyecto permitida: real, sin enlaces, fuera de configuraciones y de Custodia."""
    if not isinstance(raw, str) or not raw.strip() or "\0" in raw:
        raise Fault("Indica una ruta absoluta.")
    path = Path(os.path.expanduser(raw.strip()))
    if not path.is_absolute():
        raise Fault("La ruta debe ser absoluta, por ejemplo /home/usuario/proyectos/mi-juego.")
    path = Path(os.path.abspath(path))
    if os.path.realpath(path) != str(path):
        raise Fault("La ruta no puede contener enlaces simbólicos.")
    if not any(path != r and r in path.parents for r in (*ALLOWED, *roots)):
        raise Fault("Usa una carpeta dentro de tu carpeta personal o de /mnt.")
    if any(part.startswith(".") for part in path.parts[1:]):
        raise Fault("Las carpetas ocultas de configuración no se pueden gestionar.")
    if path == BASE or BASE in path.parents or path in BASE.parents:
        raise Fault("La carpeta no puede contener ni estar dentro de Custodia.")
    for other in managed:
        o = Path(other)
        if path == o or o in path.parents or path in o.parents:
            raise Fault("La carpeta ya está gestionada o se solapa con otro proyecto.")
    return path


def weight(tasks, done=True):
    return sum(t.get("weight", 1) for t in tasks if (t["status"] == "done") == done or done is None)


def valid_productivity_row(row):
    return (isinstance(row, dict) and len(row) == len(PRODUCTIVITY_ROW)
            and all(valid_count(row.get(k)) for k in PRODUCTIVITY_ROW)
            and sum(row[k] for k in PRODUCTIVITY_TIME) == row["active_ms"]
            and sum(row[k] for k in PRODUCTIVITY_SPLIT) <= row["agent_ms"]
            and row["split_turns"] <= min(row["turns"], row["requests"])
            and max(row["known_in"], row["known_out"]) <= row["requests"])


def valid_productivity(data):
    return (isinstance(data, dict) and len(data) == len(PRODUCTIVITY_TOTALS) + len(PRODUCTIVITY_PHASES)
            and all(valid_count(data.get(k)) for k in PRODUCTIVITY_TOTALS)
            and all(valid_productivity_row(data.get(phase)) for phase in PRODUCTIVITY_PHASES)
            and data["first"] <= data["eligible_first"] <= data["approved"]
            and data["dirty_out"] <= data["QA"]["output"])


def productivity_cycle(since=0, complete=False):
    return dict(since_ms=since, qa_turns=0, fixes=0, complete=complete)


def valid_productivity_cycle(data):
    return (isinstance(data, dict) and len(data) == len(PRODUCTIVITY_CYCLE) + 1
            and type(data.get("complete")) is bool and all(valid_count(data.get(k)) for k in PRODUCTIVITY_CYCLE)
            and data["fixes"] <= data["qa_turns"])


def productivity_started(task):
    return "productivity_cycle" in task or task["phase"] != "DEV" or task.get("handoff") or task.get("wip")


def discard_productivity(p):
    p["stats"].pop("productivity", None)
    for task in p["tasks"]:
        if "productivity_cycle" in task:
            task["productivity_cycle"] = productivity_cycle()


def current_productivity(p):
    data = p["stats"].get("productivity")
    if "productivity" in p["stats"] and not valid_productivity(data):
        discard_productivity(p)
        return None
    return data


def record_productivity(p, t, phase, qa_before, dirty, row):
    data = current_productivity(p)
    if not valid_productivity_row(row):
        t["productivity_cycle"] = productivity_cycle()
        return
    if data is None:
        data = dict.fromkeys(PRODUCTIVITY_TOTALS, 0)
        data["since_ms"] = now()
        data.update((key, dict.fromkeys(PRODUCTIVITY_ROW, 0)) for key in PRODUCTIVITY_PHASES)
    else:
        data = data.copy()
    data[phase] = {k: data[phase][k] + row[k] for k in PRODUCTIVITY_ROW}
    if dirty:
        data["dirty_out"] += row["output"]

    since = data["since_ms"]
    previous = t.get("productivity_cycle")
    if valid_productivity_cycle(previous) and previous["since_ms"] == since:
        cycle = previous.copy()
    else:
        complete = "productivity_cycle" not in t and phase == "DEV" and qa_before == 0
        cycle = productivity_cycle(since, complete)
    if phase == "QA":
        cycle["qa_turns"] += 1
        cycle["fixes"] += t["phase"] == "FIX"
    approved = phase == "QA" and t["status"] == "done"
    if approved:
        data["approved"] += 1
        data["weight"] += t.get("weight", 1)
        if cycle["complete"]:
            data["eligible_first"] += 1
            data["first"] += cycle["qa_turns"] == 1
            data["fixes"] += cycle["fixes"]

    if not valid_productivity(data) or not valid_productivity_cycle(cycle):
        discard_productivity(p)
        t["productivity_cycle"] = productivity_cycle()
        return
    p["stats"]["productivity"] = data
    if approved:
        t.pop("productivity_cycle", None)
    else:
        t["productivity_cycle"] = cycle


def productivity_ratios(data):
    active, requests, known_in, known_out, tokens_in, tokens_out = (
        sum(data[phase][k] for phase in PRODUCTIVITY_PHASES)
        for k in ("active_ms", "requests", "known_in", "known_out", "input", "output")
    )
    qa = data["QA"]
    approved = data["approved"]
    eligible = data["eligible_first"]
    return dict(
        weight_hour=data["weight"] * 3_600_000 / active if active else None,
        minutes=active / 60_000 / approved if approved else None,
        input=tokens_in / approved if approved and requests and known_in == requests else None,
        output=tokens_out / approved if approved and requests and known_out == requests else None,
        first_pct=100 * data["first"] / eligible if eligible else None,
        fixes=data["fixes"] / eligible if eligible else None,
        dirty_pct=100 * data["dirty_out"] / qa["output"] if qa["output"] and qa["known_out"] == qa["requests"] else None,
    )


def receipt(key, outcomes=("OK", "FAIL", "YIELD"), detailed=False, pending=False):
    """Formato del recibo. `pending` indica que Custodia ejecutará el comando completo sobre la entrega."""
    rows = dict(
        OK="resultado y pruebas verificables",
        DONE="todo el proyecto terminado y verificado",
        FAIL="defecto reproducible y solución propuesta",
        YIELD="avance guardado y próximo paso",
    )
    lines = "\n".join(f"CUS|{key}|{o}|{rows[o]}" for o in outcomes)
    limit = "máximo 900 caracteres"
    if detailed:
        limit += ", o 1800 en un FAIL para citar todos los defectos. Este límite prevalece sobre cualquier otro"
    proof = "No emitas OK si no has comprobado el resultado."
    if pending:
        proof += (" Si el comando completo dura 10 minutos o más y solo falta la ejecución que hace Custodia, "
                  "emite OK: ese OK es lo que la inicia. YIELD es para trabajo tuyo sin terminar o si falta "
                  "algo externo.")
    return f"""Tras ejecutar las pruebas, responde solo con el recibo. Elige UNA línea y sustituye la descripción
por un resumen breve en español ({limit}). Empieza la línea con CUS|, sin prefijo ni markdown.
{lines}
{proof} No hay más llamadas tras el recibo."""


RECOVERY = """RECUPERACIÓN. Varias sesiones no consiguieron avanzar en esta tarea. Cambia de estrategia:
1. Parte de tus notas y del resumen. No repitas lecturas ni investigación.
2. Escribe primero la versión mínima que cumpla una parte del criterio, pruébala y guárdala.
3. Avanza en pasos pequeños y registra cada uno en las notas.
4. Ante dudas de API consulta la documentación (Context7) en lugar de leer el código de las dependencias."""


def outcomes(p):
    return ("OK", "DONE", "FAIL", "YIELD") if p.get("mode") == "watch" else ("OK", "FAIL", "YIELD")


def dirty_count(t, identity):
    """Descartes consecutivos de la entrega actual. Tolera un estado sin el campo o con otra forma."""
    dirty = t.get("dirty")
    if not isinstance(dirty, dict) or dirty.get("identity") != identity:
        return 0
    count = dirty.get("count")
    return count if isinstance(count, int) and not isinstance(count, bool) and count > 0 else 0


def dirty_halt(changes, count):
    """Motivo del bloqueo al alcanzar DIRTY_LIMIT: la causa, cuántos descartes y las últimas rutas."""
    return (f"{count} revisiones de QA seguidas modificaron archivos versionados y se descartaron. "
            f"Últimas rutas: {listed_paths(changes, 3)}. Corrige la causa y desbloquea la tarea.")


SCREENSHOT_ORDER = (
    "Guarda las capturas de exploración y depuración en $CUSTODIA_SCREENSHOTS_DIR. "
    "Conserva las rutas de los recursos y las referencias visuales exigidos. "
    "No copies capturas de diagnóstico a /work.\n"
)


def screenshot_order(vision):
    """Dónde se guardan las capturas y, si el modelo admite imágenes, cómo examinarlas."""
    if not vision:
        return SCREENSHOT_ORDER
    return SCREENSHOT_ORDER + (f"Examina con read, en {sandbox.CAPTURES}, solo las que necesites para comprobar "
                               "el criterio.\n")


QA_ORDER = (
    "En esta revisión no modifiques ningún archivo versionado de la copia. Esto incluye los relevos, decisiones, "
    "evidencias, informes y notas que las instrucciones del proyecto te pidan actualizar durante el desarrollo: "
    "esa obligación es del desarrollador y de Custodia, y aquí prevalece esta orden. Si ejecutas pruebas que "
    "regeneran capturas, no las edites. Escribe las sondas en /tmp con shell. Entrega tus hallazgos solo en el recibo.\n"
)

TOOLS_ORDER = (
    "Las herramientas de archivos (read, write, edit, grep y glob) solo alcanzan /work. La excepción es "
    f"{sandbox.CAPTURES}, donde read, grep y glob pueden leer. Para leer en el resto de /tmp o escribir en /tmp "
    "usa shell. Llama a cada herramienta por su nombre exacto, tal como la sesión la anuncia.\n"
)

QA_TASK_VERDICT = (
    "Emite FAIL solo ante un incumplimiento del criterio, una regresión demostrada o un defecto de seguridad "
    "verificable. Cita el criterio incumplido o describe la regresión o el defecto de seguridad. "
    "Da los pasos para reproducirlo, el resultado esperado y el observado. "
    "Antes de emitir OK reúne evidencia del cumplimiento. Puedes incluir preferencias y otros hallazgos que "
    "queden fuera de esos tres motivos al final de la nota como observaciones opcionales si caben. "
    "Si hay tanto una sugerencia como un defecto que cumple uno de los tres motivos, emite FAIL por ese defecto."
)

QA_METHOD = (
    "Comprueba primero el criterio con una prueba focalizada y después las regresiones y las pruebas "
    "obligatorias. La evidencia debe ser de esta entrega, nunca de notas de desarrollo ni de revisiones "
    "anteriores. Repite una sonda voluntaria solo si cambian las condiciones o falta evidencia. "
    "Revisa todo el criterio antes de emitir FAIL, sin detenerte en el primer defecto, y cita en el recibo todos "
    "los que encuentres, con el más grave primero. Comprueba con evidencia directa cada prohibición y restricción "
    "del criterio, por ejemplo buscando en el código lo que prohíbe, y contrasta el resultado antes de afirmar que "
    "se cumple. El criterio prevalece sobre las decisiones anteriores anotadas en el proyecto."
)

CRITERION_ORDER = (
    "El criterio obligatorio prevalece sobre las decisiones anteriores anotadas en el proyecto. Si una lo "
    "contradice, cumple el criterio e indícalo en tu evidencia.\n"
)

RUN_ORDER = (
    "Mientras se ejecutan pruebas de navegador o una suite larga, no hagas otro trabajo ni lances otras pruebas: "
    "compiten por los mismos recursos y provocan fallos por tiempo agotado. Dales tiempo suficiente y espera a que "
    "terminen, también si pasan a segundo plano. Repite aislado un fallo por tiempo agotado antes de tratarlo como "
    "un defecto.\n"
)


def valid_checked(value):
    """Evidencia de una comprobación superada, con todos sus campos y tipos."""
    return (isinstance(value, dict)
            and all(isinstance(value.get(k), str) and value[k] for k in ("head", "command", "version", "log"))
            and isinstance(value.get("display"), bool)
            and all(type(value.get(k)) is int and value[k] >= 0 for k in ("at", "ms"))
            and "/" not in value["log"])


def ordinary_review(p, t):
    return t["phase"] == "QA" and not t.get("audit") and p.get("mode") in ("plan", "spec")


def reusable_check(p, t):
    """Evidencia que evita repetir una comprobación larga en una revisión ordinaria, o None."""
    value = t.get("checked")
    if not ordinary_review(p, t) or not valid_checked(value):
        return None
    same = (value["head"] == p["head"] and value["command"] == (t.get("check") or p.get("check"))
            and value["display"] == bool(p.get("display")) and value["version"] == VERSION)
    return value if same and value["ms"] >= REUSE_MIN and 0 <= now() - value["at"] <= REUSE_AGE else None


def check_key(command, tid):
    """Huella de un comando. Dos que solo se diferencian en el identificador de su tarea comparten la misma."""
    command = re.sub(r"(?<![A-Za-z0-9])" + re.escape(tid) + r"(?!\.?[0-9]|[A-Za-z])", "{id}", command)
    return hashlib.sha256(command.encode()).hexdigest()[:16]


def expected_check(p, t):
    """Duración de la última comprobación del comando de la tarea en ms, o None si no se conoce."""
    command, times = t.get("check") or p.get("check"), p.get("check_times")
    ms = times.get(check_key(command, t["id"])) if command and isinstance(times, dict) else None
    return ms if type(ms) is int and ms >= 0 else None


def long_check(p, t):
    ms = expected_check(p, t)
    return ms if ms is not None and ms >= REUSE_MIN else None


def remember_check(p, key, ms):
    times = p.get("check_times")
    times = {k: v for k, v in times.items() if k != key} if isinstance(times, dict) else {}
    p["check_times"] = dict([*times.items(), (key, ms)][-CHECK_TIMES:])


def review_first(p, t):
    """Duración prevista de la comprobación si la entrega debe revisarse antes de ejecutarla, o None."""
    if (t["phase"] not in ("DEV", "FIX") or p.get("mode") not in ("plan", "spec") or t.get("audit")
            or t.get("check_first") is True):
        return None
    return long_check(p, t)


def reuse_order(p, t):
    """Aviso al revisor de que el comando completo ya pasó sobre este commit, o una cadena vacía."""
    value = reusable_check(p, t)
    if not value:
        return ""
    return (
        f"Custodia ya superó el comando de comprobación completo sobre este mismo commit "
        f"({value['ms'] // 60000} min). No lo repitas entero, salvo que el criterio exija una evidencia que esa "
        "ejecución no cubre. Donde se te pida ejecutar la comprobación, usa pruebas focalizadas del criterio y de "
        "las regresiones probables.\n"
    )


def check_order(p, t):
    """Quién ejecuta el comando completo y qué debe ejecutar el agente, o una cadena vacía si no procede."""
    if not (t.get("check") or p.get("check")):
        return ""
    ms = long_check(p, t)
    focused = "donde se te pida ejecutar la comprobación, usa pruebas focalizadas del criterio y de las regresiones probables"
    if t["phase"] == "QA":
        if not ordinary_review(p, t) or not ms or reusable_check(p, t):
            return ""
        return (
            f"Custodia ejecutará el comando de comprobación completo, de unos {ms // 60000} min, sobre este mismo "
            "commit si tu dictamen es favorable. No lo ejecutes entero ni rechaces la entrega porque esté pendiente: "
            f"esa ejecución cubre las partes del criterio que piden pruebas incluidas en el comando. Por tanto, {focused}.\n"
        )
    known = (f"La última vez duró {ms // 60000} min: no lo ejecutes entero. Por tanto," if ms
             else "Si dura 10 minutos o más, no lo ejecutes entero. En ese caso,")
    if stream.missing_tests(t.get("note")):
        start = ("La línea «Corrige todas las que fallaron» no cita todas las pruebas que fallaron: empieza por las que cita y "
                 "busca las demás. Ejecuta el comando completo si dura menos de 10 minutos. Si dura más, ejecuta por partes "
                 "los archivos de prueba que pueda afectar la misma causa.\n")
    else:
        start = stream.split_failures(t.get("note"))[1] and (
            "Para reproducir el fallo bastan las pruebas de la línea «Corrige todas las que fallaron»: no necesitas el "
            "comando completo. Después verifica la corrección como se indica a continuación.\n")
    return start + (
        f"Custodia ejecuta el comando de comprobación completo sobre tu entrega, y nada más. {known} {focused}, y las "
        "partes rápidas del comando. Esa ejecución cubre las partes del criterio que piden pruebas incluidas en el "
        "comando: decláralas pendientes en tu evidencia, nunca superadas. Custodia no ejecuta las demás: si las pide el "
        "criterio o puede romperlas tu cambio, ejecútalas tú, focalizadas si el criterio no exige la completa, y no las "
        "dejes pendientes para Custodia. No entregues con una prueba rota por tu cambio, esté o no en el comando: corrige "
        "el código o, si el criterio cambia lo que esa prueba espera, actualiza la prueba. "
        f"El comando se corta tras {sandbox.CHECK_IDLE // 60} min sin salida ni CPU, "
        f"{sandbox.CHECK_SILENCE // 60} min sin salida nueva u {sandbox.CHECK_CAP // 3600} h en total: si creas una prueba "
        "larga, haz que escriba su avance al menos cada 5 min.\n"
    )


def scope_order(p, t):
    """Qué evidencia no puede esperar el revisor de la comprobación, o una cadena vacía si no hay comando."""
    if not ordinary_review(p, t) or not (t.get("check") or p.get("check")):
        return ""
    return (
        "La comprobación de Custodia solo cubre lo que incluye su comando. Obtén tú la evidencia de lo demás que pida el "
        "criterio. Una ejecución acortada no demuestra una duración exigida, salvo que ese comando incluya la completa.\n"
    )


NETWORK = (
    "Tienes Internet mediante un proxy HTTP y HTTPS hacia destinos públicos, y la herramienta Context7 "
    "con documentación actual de bibliotecas: consúltala antes de usar una API que no domines. "
    "No hay acceso al equipo anfitrión ni a su red local."
)
OFFLINE = "No hay acceso a Internet."


def brief(p, t, online, memory="", context="", display=False, vision=False):
    phase = t["phase"]
    watch = p.get("mode") == "watch"
    if t.get("audit") and phase == "QA":
        role = (
            "Auditor final independiente. Trabajas en una copia que se descartará. Verifica el producto COMPLETO "
            "contra la definición de terminado y los requisitos obligatorios: ejecuta todas las pruebas, la "
            "compilación y el producto real. Busca defectos, regresiones y huecos. Si algo falla devuelve FAIL "
            "con una lista precisa de defectos reproducibles."
        )
    elif phase == "QA":
        role = (
            "Revisor independiente. Trabajas en una copia que se descartará. No edites el producto. "
            "Contrasta el criterio con el código, ejecuta las pruebas e intenta reproducir defectos. "
        )
        role += QA_TASK_VERDICT + " " + QA_METHOD if ordinary_review(p, t) else "Si algo falla devuelve FAIL con una reproducción precisa."
    elif phase == "FIX":
        role = (
            "Desarrollador en corrección. La revisión independiente encontró el defecto indicado abajo. "
            "Corrígelo, añade una prueba de regresión y verifica el criterio completo."
        )
    elif watch:
        role = (
            "Desarrollador autónomo. Sigue la documentación e instrucciones del propio proyecto (AGENTS.md, "
            "CLAUDE.md, README, docs, planes y listas de tareas). Elige el siguiente trabajo pendiente según "
            "ese plan, complétalo y verifícalo. Marca el avance en los documentos de seguimiento del proyecto "
            "si existen. Emite OK al terminar una unidad verificable y DONE solo cuando TODO el proyecto esté "
            "terminado."
        )
    else:
        role = (
            "Desarrollador. Implementa únicamente la tarea indicada en /work, comprueba los resultados, "
            "corrige fallos y deja los archivos listos para revisión."
        )
    network = (
        NETWORK + " La comprobación de Custodia se ejecuta sin "
        "Internet: deja en /work las dependencias que necesiten las pruebas."
        if online
        else OFFLINE
    )
    visual = ""
    if phase == "QA" and (t.get("visual") or (t.get("audit") and display and vision)):
        visual = (
            "\nAbre el producto en el navegador de la pantalla virtual (Playwright). "
            f"Toma la captura en $CUSTODIA_SCREENSHOTS_DIR y examínala con read en {sandbox.CAPTURES}. "
            "Comprueba el criterio y el diseño. "
            "Si falla la lectura, indica la falta de evidencia en el recibo y no des por verificada "
            "la parte visual."
            if display and vision
            else "\nTarea visual: valida el resultado con pruebas de navegador si el proyecto las tiene."
        )
    memo = (
        ""
        if phase == "QA"
        else f"""Mantén /work/{NOTES}/{t["id"]}.md (fuera de Git) con hallazgos, decisiones, archivos clave y
siguiente paso. Actualízalo cada vez que avances: sobrevive a compactaciones, cortes y relevos.
"""
    )
    specs = ""
    if p.get("mode") == "spec":
        specs = (
            "Especificación del proyecto en spec/ (contrato custodia-sdd/1) e instrucciones en AGENTS.md. "
            "Abajo tienes solo las secciones que cita esta tarea; abre otras partes de spec/ solo si las necesitas.\n"
        )
        if t.get("files"):
            specs += "Archivos previstos: " + ", ".join(t["files"]) + "\n"
        if context:
            specs += "\n--- Especificación relevante ---\n" + context + "\n--- Fin ---\n"
    check = t.get("check") or p.get("check") or "(sin comando: verifica con las pruebas del proyecto)"
    note = t.get("note") or "Primer intento"
    if phase == "QA" and ordinary_review(p, t):
        # Sin notas de desarrollo ni de sesiones ajenas: solo la indicación del supervisor de esta entrega.
        kept = t.get("note") if t.get("reason") == "QA_DIRTY" else ""
        turns = t.get("qa", 0)
        note = (f"Nueva revisión tras {turns} {'vuelta' if turns == 1 else 'vueltas'} a corrección en esta ronda"
                if turns > 0 else "Revisión de la entrega actual")
        note = f"{note}. {kept}" if kept else note
    order = check_order(p, t)
    ending = receipt(t["id"], outcomes(p), ordinary_review(p, t), bool(order))
    return f"""Custodia · {phase} · {t["id"]} · {p["name"]}
{role}{visual}
Proyecto: {p["goal"]}
Tarea: {t["title"]}
Criterio obligatorio:
{t["accept"]}
Comando de comprobación: {check}
Base Git: {p["head"]}. Fase: {phase}.
Continuidad o defecto anterior: {note}.
{specs}{network}
{QA_ORDER if phase == "QA" else CRITERION_ORDER}{reuse_order(p, t)}{order}{scope_order(p, t)}{RUN_ORDER}{TOOLS_ORDER}{screenshot_order(vision)}Respeta las instrucciones locales compatibles. Sin sudo, subagentes, compras, publicaciones, cuentas,
secretos ni cambios en .git. Usa solo /work y temporales del entorno aislado. Custodia gestiona Git.
No falsees pruebas ni reduzcas el alcance. No solicites confirmaciones. Lee solo lo necesario: busca con
grep y lee rangos de líneas en archivos grandes. Limita la salida de herramientas.
{memo}{memory + chr(10) if memory else ""}{ending}"""


NUDGE = dict(
    SILENT="La sesión terminó sin un recibo válido. {note} "
    "Ejecuta la comprobación en esta continuación antes de emitir OK o DONE. "
    "Si ya terminaste, verifica y emite el recibo. "
    "Si no, continúa trabajando hasta cumplir el criterio.",
    RETRY="La sesión se interrumpió por un fallo técnico ({note}). Retoma el trabajo donde lo dejaste.",
    GATE="Emitiste OK, pero la comprobación independiente de Custodia falló:\n{note}\nCorrige el producto y "
    "vuelve a verificar.",
    NOCHANGE="Emitiste OK, pero no hay cambios en el repositorio. Implementa la tarea en /work.",
    FAIL="Declaraste FAIL ({note}). Custodia necesita que la tarea avance: busca otra vía, consulta la "
    "documentación y continúa. Si de verdad falta algo externo, detalla qué con YIELD.",
    STOP="La sesión se pausó. Retoma el trabajo donde lo dejaste.",
    QA_LIMIT="La respuesta agotó la salida sin actuar. {note}",
)

QA_LIMIT_GUIDANCE = (
    "Empieza por una sola comprobación pendiente del criterio obligatorio. "
    "Si aún no hay evidencia verificable, ejecuta el comando de comprobación indicado "
    "o una prueba focalizada del criterio cuando falte ese comando. Continúa la revisión con el resultado."
)


def nudge(p, t, kind, note, online=True, vision=False):
    """Mensaje para continuar la misma sesión de OpenCode, con su contexto intacto."""
    repeat = ""
    if t.get("same", 0) >= 2:
        repeat = f"\nEste mismo error se ha repetido {t['same']} veces: no insistas en el mismo enfoque."
    instruction = NUDGE.get(kind, NUDGE["SILENT"])
    verdict = ""
    if ordinary_review(p, t):
        if kind == "SILENT" or kind not in NUDGE:
            instruction = ("La sesión terminó sin un recibo válido. {note} "
                           "Ejecuta la comprobación en esta continuación antes de emitir OK. Completa la revisión.")
        verdict = QA_TASK_VERDICT + " " + QA_METHOD + "\n"
    elif t["phase"] != "QA":
        verdict = CRITERION_ORDER
    # La sesión pudo empezar cuando aún se podía desactivar la red.
    network = "Tienes Internet mediante un proxy y la herramienta Context7.\n" if online else ""
    order = check_order(p, t)
    ending = receipt(t["id"], outcomes(p), ordinary_review(p, t), bool(order))
    # La enumeración va aparte: no se recorta y llega aunque la instrucción no cite la nota.
    note, listed = stream.split_failures(note)
    listed = listed and "\n" + listed
    return f"""Custodia · {t["phase"]} · {t["id"]}
{instruction.format(note=stream.clean(note, 1800))}{repeat}{listed}
{verdict}{network}{reuse_order(p, t)}{order}{scope_order(p, t)}{RUN_ORDER}{screenshot_order(vision)}{ending}"""


def receipt_prompt(t, outcome):
    return (
        f"Custodia · {t['phase']} · {t['id']}\n"
        "Corrige solo el formato del recibo con la evidencia de esta misma sesión. "
        "Responde sin llamar herramientas, en una sola línea, con un resumen de hasta 900 caracteres.\n"
        f"CUS|{t['id']}|{outcome}|resultado y evidencia"
    )


def signature(note):
    return re.sub(r"[0-9]+", "#", re.sub(r"\s+", " ", str(note or "")))[:160]


def quota_retry(reset):
    current = now()
    if isinstance(reset, (int, float)) and current < reset < current + 7 * 86_400_000:
        return reset + 60_000
    return current + 30 * 60 * 1000


def supervisor_guide(body):
    """Contenido de la última guía, sin contar títulos ni secciones ajenas."""
    guide = None
    for line in body.splitlines():
        if line.strip() == "## Guía del supervisor":
            guide = []
        elif guide is not None:
            if re.match(r"^#{1,2}\s", line):
                break
            guide.append(line)
    return "\n".join(guide or []).strip()


class Office:
    def __init__(self, root=ROOT, data=DATA, config=None):
        self.root = root.resolve()
        self.data = data
        self.data.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.file = data / "projects.json"
        self.items = read(self.file, [])
        self.fixed = config is not None
        self.conf = config or settings()
        self.stop = threading.Event()
        self.wake = threading.Event()
        self.mu = threading.RLock()
        self.workers = []
        self.engine = dict(ok=False, detail="Comprobando")
        self.deps = dependencies()
        self.clouds = agents.available()
        self.busy = {}
        self.cancel = {}
        self.wait = ""
        self.next_health = 0
        self.offline = 0
        self.meter = Meter()
        self.meter.target(self.conf["endpoint"], self.conf["model"])
        self.watcher = Watcher()
        self.models = []
        self.discovery = 0
        self.reasoning_epoch = 0
        self.rejection_file = data / "reasoning-rejected.json"
        try:
            self.rejected = read(self.rejection_file, None) == reasoning.profile(self.conf)
        except (OSError, ValueError):
            self.rejected = True
        self.saved = time.monotonic()

        for p in self.items:
            self.migrate(p)
            for task in p["tasks"]:
                if task.pop("qa_gate", None):
                    task.update(session=None, resume=False, reason="")
                    record(p, "rotate", f"{task['id']} · Repetición interrumpida. Se abrirá una revisión nueva.")
                state = task.get("adaptive", {})
                if self.conf.get("reasoning_policy") != "adaptive" or state.get("profile") != reasoning.profile(self.conf):
                    reasoning.reset(task, keep_budget=True)
            doc = p.get("doc") or {}
            if doc.get("status") == "stopping":
                doc["status"] = "draft"
            if doc.get("status") == "running":
                doc["status"] = "queued"
                record(p, "rotate", "Documentación interrumpida. Se retomará la misma sesión.")
            assist = p.get("assist") or {}
            if assist.get("status") == "running":
                assist["status"] = "stopped"
                for task in p["tasks"]:
                    if task["id"] == assist["task"]:
                        task.update(retry=0, escalated=True)
                record(p, "rotate", "Escalado interrumpido. Se continuará con el agente local.")
                if p.pop("pause", False):
                    p["status"] = "paused"
            if p["status"] == "running":
                p["status"] = "paused" if p.pop("pause", False) else "queued"
                for t in p["tasks"]:
                    if t["status"] == "running":
                        t["status"] = "pending"
                record(p, "rotate", "Se recuperó la cola tras una interrupción.")
                self.recover(p)
        self.persist()

    # Registro
    def migrate(self, p):
        if not Path(p["path"]).is_absolute():
            p["path"] = str(self.root / p["path"])
        p.setdefault("mode", "plan")
        p.setdefault("stage", "build")
        p.setdefault("stats", {})
        for k in ("active_ms", "build_ms", "wait_ms", "sessions", "tokens_in", "tokens_out", "errors", "done_weight"):
            p["stats"].setdefault(k, 0)
        current_productivity(p)
        for t in p["tasks"]:
            migrate_task(t)
            if "productivity_cycle" in t and not valid_productivity_cycle(t["productivity_cycle"]):
                t["productivity_cycle"] = productivity_cycle()
        return p

    def recover(self, p):
        """Tras un corte, adopta el commit de la última sesión si es suyo y desciende de la base."""
        t = next((x for x in p["tasks"] if x.get("id") == p.get("active")), None)
        try:
            current = self.path(p)
        except Fault:
            return
        if not t or not current.is_dir() or not (current / ".git").is_dir():
            return
        head = git(current, "rev-parse", "HEAD")
        if head != p["head"] and t["phase"] != "QA":
            label = git(current, "log", "-1", "--format=%s")
            if label.startswith(f"Custodia · {t['id']} · {t['phase']} · ") and git(
                current, "log", "-1", "--format=%P"
            ) == p["head"]:
                p["head"] = head
                t.update(wip=True, note=stream.keep_failures(
                    t.get("note"), "Checkpoint recuperado. Vuelve a verificar la entrega."))
                record(p, "git", "Recuperado · " + head[:8])

    def persist(self):
        save(self.file, self.items)
        self.saved = time.monotonic()

    def start(self):
        lanes = [("local", i) for i in range(4)] + [("cloud", 0)]
        for lane, i in lanes:
            w = threading.Thread(target=self.loop, args=(lane, i), daemon=True, name=f"custodia-{lane}-{i}")
            w.start()
            self.workers.append(w)
        w = threading.Thread(target=self.monitor, daemon=True, name="custodia-monitor")
        w.start()
        self.workers.append(w)

    def close(self):
        self.stop.set()
        self.wake.set()
        for w in self.workers:
            w.join(timeout=15)

    def managed(self, skip=None):
        return [p["path"] for p in self.items if p is not skip]

    def allowed_sources(self):
        managed = set(self.managed())
        return sorted(
            [
                f.name
                for f in self.root.iterdir()
                if str(f) not in managed
                and not f.is_symlink()
                and f != BASE
                and not f.name.startswith(".")
                and (f / ".git").is_dir()
                and not (f / ".git").is_symlink()
                and not (f / ".watch").exists()
            ]
        )

    def progress(self, p):
        def percent(done, total):
            if not total:
                return None
            return 100 if done == total else min(99.99, round(100 * done / total, 2))

        tasks = p["tasks"]
        total = weight(tasks, None)
        done = weight(tasks, True)
        out = dict(
            done=sum(t["status"] == "done" for t in tasks),
            total=len(tasks),
            blocked=sum(t["status"] == "blocked" for t in tasks),
            weight_done=done,
            weight_total=total,
            percent=percent(done, total),
        )
        if p.get("mode") == "watch":
            out["percent"] = 100 if p["status"] == "done" else None
            if p.get("progress") and p["status"] != "done":
                try:
                    found = spec.progress_file(self.path(p), p["progress"])
                except Fault:
                    found = None
                if found:
                    out.update(file=found, percent=percent(found["done"], found["total"]))
        stones = []
        for stone in p.get("milestones") or []:
            rows = [t for t in tasks if t.get("milestone") == stone["id"]]
            if rows:
                part, whole = weight(rows, True), weight(rows, None)
                stones.append(dict(stone, done=sum(t["status"] == "done" for t in rows), total=len(rows),
                                   weight_done=part, weight_total=whole, percent=percent(part, whole)))
        out["milestones"] = stones
        st = p.get("stats") or {}
        if st.get("done_weight") and done < total and st.get("done_count", 0) >= 2:
            out["eta_ms"] = round(st.get("build_ms", st["active_ms"]) / st["done_weight"] * (total - done))
        return out

    def session_state(self, pid):
        if pid in self.cancel and self.cancel[pid].is_set():
            return "pausando"
        activity = self.busy[pid].get("activity")
        return activity.state if activity else "trabajando"

    def snapshot(self):
        with self.mu:
            projects = copy.deepcopy(self.items)
            for p in projects:
                productivity = current_productivity(p)
                if productivity is not None:
                    productivity["ratios"] = productivity_ratios(productivity)
                p["progress"] = self.progress(next(q for q in self.items if q["id"] == p["id"]))
                if "adaptive_effort" in p["stats"] and reasoning.effort_stats(p["stats"]["adaptive_effort"]) is None:
                    p["stats"].pop("adaptive_effort")
                if p["status"] == "queued":
                    # Una dependencia pendiente no adelanta el turno de la tarea que la necesita.
                    p["retry"] = min((t["retry"] for t in self.eligible(p)), default=0)
                live = self.busy.get(p["id"])
                if live:
                    a = live.get("activity")
                    if a:
                        a.add_totals(p["stats"])
                    p["live"] = dict(
                        reasoning=live.get("decision"),
                        reasoning_stats=a.reasoning.summary() if a and a.reasoning else None,
                        lane=live["lane"],
                        kind=live["kind"],
                        task=live.get("task"),
                        phase=live.get("phase"),
                        since=live["since"],
                        state=self.session_state(p["id"]),
                        tokens_in=a.tokens_in if a else 0,
                        tokens_out=a.tokens_out if a else 0,
                    )
            data = dict(
                projects=projects,
                busy=list(self.busy),
                waiting=self.wait,
                engine=dict(self.engine),
                config=self.conf.copy(),
                reasoning_rejected=self.rejected,
                reasoning_levels=EFFORTS,
                root=str(self.root),
                home=str(Path.home()),
                deps=self.deps,
                agents=self.clouds,
                sources=self.allowed_sources(),
                context7=bool(context7_secret()),
                display=sandbox.display_ready(),
                models=self.models,
                at=now(),
            )
        for folder in legacy.find(self.root):
            try:
                data["projects"].append(legacy.snapshot(folder, reserved=bool(data["busy"])))
            except (OSError, ValueError, TypeError, KeyError, AttributeError, Fault):
                data["waiting"] = "No se pudo leer el estado de " + folder.name
        return data

    def telemetry(self):
        data = self.meter.snapshot()
        with self.mu:
            data["live"] = [
                dict(
                    project=pid,
                    name=next((p["name"] for p in self.items if p["id"] == pid), ""),
                    lane=b["lane"],
                    kind=b["kind"],
                    task=b.get("task"),
                    phase=b.get("phase"),
                    reasoning=b.get("decision"),
                    since=b["since"],
                    state=self.session_state(pid),
                    **(b["activity"].telemetry() if b.get("activity") else {}),
                )
                for pid, b in self.busy.items()
            ]
        return data

    def path(self, p):
        file = Path(p["path"])
        if not file.is_absolute() or file.is_symlink() or os.path.realpath(file) != str(file) or file == BASE:
            raise Fault("Ruta de proyecto no válida")
        return file

    def feed(self, pid):
        with self.mu:
            p = next((x for x in self.items if x["id"] == pid), None)
            if p:
                decision = p.get("reasoning")
                stats = p.get("reasoning_stats")
                activity = self.busy.get(pid, {}).get("activity")
                if activity and activity.reasoning:
                    stats = activity.reasoning.summary()
                path = self.data / "runs" / p["id"] / p["log"] if p.get("log") else None
            else:
                folder = next((f for f in legacy.find(self.root) if "ext-" + f.name == pid), None)
                if not folder:
                    raise Fault("Proyecto desconocido")
                path = legacy.current(folder)
        out = stream.last(path)
        if p and p.get("log_kind") == "cloud" and path:
            out = stream.cloud(path)
        if p:
            out.update(reasoning=decision, reasoning_stats=stats)
        return out

    def agent(self, p, role):
        return self.data / "agents" / p["id"] / role

    # Alta de proyectos
    def inspect(self, d):
        """Vista previa de una carpeta antes de añadirla o de un proyecto antes de ampliarlo. Solo lee."""
        if d.get("id"):
            path = next((self.path(p) for p in self.items if p["id"] == d["id"]), None)
            if path is None:
                raise Fault("Este proyecto no admite cambios desde este panel.")
        else:
            path = safe_folder(d.get("path"), self.managed(), (self.root,))
        out = dict(path=str(path), exists=path.is_dir())
        if not out["exists"]:
            out["parent"] = path.parent.is_dir()
            return out
        out["git"] = (path / ".git").is_dir() and not (path / ".git").is_symlink()
        if out["git"]:
            try:
                out["head"] = git(path, "rev-parse", "--verify", "HEAD")[:12]
            except Fault:
                out["head"] = None
            # Sin bloqueos opcionales: no estorba a la sesión que esté guardando un commit.
            out["dirty"] = bool(git(path, "--no-optional-locks", "status", "--porcelain")) if out["head"] else None
        else:
            out["empty"] = not any(path.iterdir())
        out["survey"] = {k: v for k, v in authoring.survey(path).items() if k in ("files", "code", "tests", "languages")}
        out["docs"] = [n for n in ("AGENTS.md", "CLAUDE.md", "README.md", "docs", "spec") if (path / n).exists()]
        if spec.present(path):
            errors, warnings, m = spec.validate(path)
            tasks = (m or {}).get("tasks")
            out["spec"] = dict(valid=not errors, errors=errors[:8], tasks=len(tasks) if isinstance(tasks, list) else 0)
        return out

    def prepare(self, path, d, name):
        """Repositorio listo para gestionar: Git inicializado y árbol limpio, sin perder trabajo ajeno.

        Si algo falla, se retira solo lo que Custodia acaba de crear.
        """
        new = not path.exists()
        if new:
            path.mkdir()
        if not path.is_dir():
            raise Fault("La ruta no es una carpeta.")
        with lock(path, False):
            return self._prepare_locked(path, d, name, new)

    def _prepare_locked(self, path, d, name, new):
        made_git = False
        try:
            if new:
                (path / "README.md").write_text("# " + name + "\n")
            if not (path / ".git").exists():
                if not new and not flag(d.get("init"), False) and any(path.iterdir()):
                    raise Fault("La carpeta no es un repositorio Git. Marca «Inicializar Git» para crearlo.")
                git(path, "init", "-q", "-b", "main")
                made_git = True
                if not (path / ".gitignore").exists():
                    (path / ".gitignore").write_text(IGNORE)
            if (path / ".git").is_symlink():
                raise Fault("El directorio .git no puede ser un enlace.")
            exclude(path)
            try:
                git(path, "rev-parse", "--verify", "HEAD")
                has_head = True
            except Fault:
                has_head = False
            dirty = bool(git(path, "status", "--porcelain"))
            if has_head and dirty and not flag(d.get("baseline"), False):
                raise Fault(
                    "El repositorio tiene cambios sin confirmar. Confírmalos o marca «Guardar los cambios actuales "
                    "en un commit de partida»."
                )
            if dirty or not has_head:
                git(path, "add", "-A", "--", ".")
                verify_files(path)
                git(path, "commit", "-qm", "Custodia · punto de partida", "--allow-empty")
            verify_files(path)
            return git(path, "rev-parse", "HEAD")
        except Exception:
            if new:
                shutil.rmtree(path, ignore_errors=True)
            elif made_git:
                shutil.rmtree(path / ".git", ignore_errors=True)
                if (path / ".gitignore").read_text() == IGNORE:
                    (path / ".gitignore").unlink()
            raise

    def blank(self, d, name, path, mode):
        if any(p["name"].casefold() == name.casefold() for p in self.items):
            raise Fault("El nombre ya existe.")
        p = dict(
            id=uuid.uuid4().hex[:12],
            name=name,
            path=str(path),
            mode=mode,
            stage="build",
            goal="",
            check=optional(d.get("check"), "Prueba", 1000),
            tasks=[],
            status="paused",
            active=None,
            created=now(),
            updated=now(),
            events=[],
            external=False,
            display=flag(d.get("display"), False),
            stats={},
        )
        return self.migrate(p)

    def create(self, d):
        name = text(d.get("name"), "Nombre", 70)
        mode = d.get("mode") or "plan"
        if mode not in MODES:
            raise Fault("Modo de trabajo no válido.")
        src = d.get("from") or ""
        if src.startswith("adopt:"):
            if src[6:] not in self.allowed_sources():
                raise Fault("Repositorio no disponible para adoptar.")
            d = dict(d, path=str(self.root / src[6:]), location="existing")
            src = ""
        if src and src not in self.allowed_sources():
            raise Fault("Origen no disponible.")
        if d.get("location") == "existing":
            path = safe_folder(d.get("path"), self.managed(), (self.root,))
            if not path.is_dir():
                raise Fault("La carpeta no existe.")
        else:
            folder = text(d.get("folder") or d.get("path"), "Carpeta", 72)
            if not re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_.-]*", folder):
                raise Fault("Carpeta no válida. Usa letras, números, puntos, guiones y guiones bajos.")
            parent = Path(d.get("parent") or self.root)
            if not parent.is_dir():
                raise Fault("La carpeta superior no existe.")
            path = safe_folder(str(parent / folder), self.managed(), (self.root,))
            if path.exists():
                raise Fault("La carpeta de destino ya existe. Elige otro nombre o añádela como existente.")
        p = self.blank(d, name, path, mode)
        if mode == "spec":
            agent = d.get("agent") or ""
            if agent and agent not in ("claude", "codex", "opencode"):
                raise Fault("Agente de documentación no válido.")
            request = optional(d.get("prompt") or d.get("goal"), "Descripción", 20000)
            details = authoring_details(d)
            if agent and not request:
                raise Fault("Describe el proyecto que debe documentar el agente.")
            if not agent:
                if not (path.is_dir() and spec.present(path)):
                    raise Fault("Elige un agente para documentar o añade una carpeta con spec/custodia.json.")
                errors = spec.validate(path)[0]
                if errors:
                    raise Fault("La especificación no es válida: " + " ".join(errors[:4]))
        elif mode == "watch":
            p["goal"] = text(d.get("goal") or d.get("prompt"), "Instrucciones", 4000)
            p["progress"] = optional(d.get("progress"), "Archivo de progreso", 300)
            if p["progress"] and spec.inside(path, p["progress"]) is None:
                raise Fault("Archivo de progreso no válido.")
            p["tasks"] = [
                blank_task(
                    "W", "Trabajo continuo según la documentación del proyecto", p["goal"], weight=1
                )
            ]
        else:
            p["goal"] = text(d.get("goal"), "Objetivo", 4000)
            p["check"] = text(d.get("check"), "Prueba", 1000)
            p["tasks"] = make_tasks(d.get("tasks"))
        if mode == "spec" and agent:
            p.update(stage="docs", goal=request[:4000])
            p["doc"] = dict(
                agent=agent, prompt=request, status="draft", attempts=0, errors=[], warnings=[], session=None,
                kind="new", details=details,
            )
            record(p, "create", f"Proyecto creado. Documentación con {agents.LABEL[agent]} pendiente de autorizar.")
            if flag(d.get("start"), False):
                self.queue_docs(p)
        if src:
            with lock(self.root / src, False):
                self.copy_from(p, src, path, name)
        else:
            p["head"] = self.prepare(path, d, name)
        if mode == "spec" and agent and authoring.survey(path)["code"]:
            p["doc"]["kind"] = "feature"
        if mode == "spec" and agent and (base := authoring.baseline(path)):
            p["doc"].update(base=base, adopt=True)
        if mode == "spec" and not agent:
            with lock(path, False):
                self.import_spec(p, path, adopt=True)
        elif mode != "spec":
            record(p, "create", "Proyecto añadido en pausa")
        self.items.append(p)
        return p["id"]

    def copy_from(self, p, src, dest, name):
        with tempfile.TemporaryDirectory(prefix=".custodia-import-", dir=dest.parent) as tmp:
            work = Path(tmp) / "repo"
            git(
                Path(tmp), "clone", "--quiet", "--no-local", "--depth=1", "--single-branch", "--no-tags", "--",
                str(self.root / src), str(work),
            )
            git(work, "remote", "remove", "origin")
            verify_files(work)
            exclude(work)
            p["head"] = checkpoint(work, "Custodia · punto de partida")
            if dest.exists():
                raise Fault("Destino ocupado")
            work.rename(dest)

    def extend(self, p, d):
        """Documenta una ampliación. El plan, el modo y el estado actuales se conservan hasta importarla."""
        if p["stage"] != "build" or p["status"] not in ("paused", "blocked", "done") or p["id"] in self.busy:
            raise Fault("Pausa el proyecto y espera a que termine su sesión antes de ampliarlo.")
        if (p.get("assist") or {}).get("status") in ("queued", "running"):
            raise Fault("El supervisor de escalado tiene una consulta pendiente en este proyecto.")
        agent = d.get("agent")
        self.documenter(agent)
        doc = dict(
            agent=agent, prompt=text(d.get("prompt"), "Descripción", 20000), status="draft", attempts=0, errors=[],
            warnings=[], session=None, kind="feature", details=authoring_details(d),
        )
        work = self.path(p)
        if not (work / ".git").is_dir():
            raise Fault("No se encuentra el repositorio del proyecto.")
        if p["mode"] == "spec":
            doc["base"] = authoring.baseline(work, p["tasks"])
            saved = {t["id"]: t.get("fingerprint") for t in p["tasks"] if t["status"] == "done" and not t.get("audit")}
            if not doc["base"] or doc["base"]["done"] != saved:
                raise Fault("La especificación del repositorio ya no coincide con el plan importado. Pulsa Releer "
                            "especificación antes de ampliar el proyecto.")
        elif p["mode"] == "plan":
            doc["plan"] = [{k: t[k] for k in ("id", "title", "status", "accept")} for t in p["tasks"]]
        elif base := authoring.baseline(work):
            # Custodia no gestionaba las tareas de este manifiesto: valen las marcas que ya tenía.
            doc.update(base=base, adopt=True)
        if p.get("retired"):
            doc["reserved"] = p["retired"]
        head = self.prepare(work, dict(baseline=d.get("baseline")), p["name"])
        doc["previous"] = dict(doc=p.get("doc") or None, head=head)
        p.update(head=head, stage="docs", doc=doc)
        record(p, "create", f"Ampliación preparada. Documentación con {agents.LABEL[agent]} pendiente de autorizar.")
        if flag(d.get("start"), True):
            self.queue_docs(p)

    def discard(self, p):
        """Cancela una ampliación. El borrador queda en git stash o en el historial, que no se reescribe."""
        doc = p.get("doc") or {}
        if p["stage"] != "docs" or "previous" not in doc or p["id"] in self.busy:
            raise Fault("Detén la documentación de la ampliación antes de cancelarla.")
        start = doc["previous"]["head"]
        work = self.path(p)
        with lock(work, False):
            try:
                git(work, "merge-base", "--is-ancestor", start, "HEAD")
                own = all(label.startswith((DOCS_COMMIT, UNDO_COMMIT))
                          for label in git(work, "log", "--format=%s", f"{start}..HEAD").splitlines())
            except Fault:
                own = False
            if not own:
                raise Fault("El repositorio tiene commits ajenos a la documentación. Revísalo antes de cancelar.")
            if git(work, "status", "--porcelain"):
                git(work, "stash", "push", "--quiet", "--include-untracked", "-m", "Custodia · borrador de la ampliación")
            if git(work, "rev-parse", "HEAD^{tree}") != git(work, "rev-parse", start + "^{tree}"):
                git(work, "read-tree", "-m", "-u", "HEAD", start)
                git(work, "commit", "-qm", UNDO_COMMIT)
            head = git(work, "rev-parse", "HEAD")
        p.update(head=head, stage="build")
        if doc["previous"]["doc"]:
            p["doc"] = doc["previous"]["doc"]
        else:
            p.pop("doc")
        record(p, "pause", "Ampliación cancelada. El borrador se conserva en Git.")

    def import_docs(self, p):
        """Importa la documentación terminada. Si falla, el proyecto queda como estaba."""
        doc = p["doc"]
        work = self.path(p)
        before = {k: copy.deepcopy(p[k]) for k in ("mode", "tasks", "history", "retired", "status", "begun") if k in p}
        try:
            if p["mode"] != "spec":
                done = [dict(id=t["id"], title=t["title"]) for t in p["tasks"] if t["status"] == "done"]
                if p["mode"] == "plan" and done:
                    p["history"] = done
                if p["mode"] == "plan":
                    p["retired"] = [t["id"] for t in p["tasks"]]
                p.update(mode="spec", tasks=[])
            self.import_spec(p, work, adopt=bool(doc.get("adopt")))
        except Fault:
            p.pop("history", None)
            p.pop("retired", None)
            p.update(before)
            raise
        if p["status"] == "blocked":
            p["status"] = "paused"
        m = spec.validate(work)[2]
        doc.pop("previous", None)
        # El plan recién documentado espera la autorización del usuario.
        p.pop("begun", None)
        doc.update(
            summary={k: len(m.get(k) or []) for k in ("requirements", "decisions", "milestones", "tasks")},
            assumptions=authoring.assumptions(work)[:4000],
        )

    def import_spec(self, p, work, *, adopt=False):
        errors, warnings, m = spec.validate(work)
        if errors:
            raise Fault("La especificación no es válida: " + " ".join(errors[:4]))
        rows = spec.tasks(m, adopt=adopt)
        if (p.get("doc") or {}).get("kind") == "feature":
            authoring.release(rows[-1], m, authoring.superseded(work, m))
        fingerprints = spec.fingerprints(work, m)
        old = {t["id"]: t for t in p["tasks"]}
        tasks = make_tasks([dict(r, accept=r["accept"] or "-") for r in rows], from_spec=True)
        productivity = current_productivity(p)
        for t in tasks:
            prev = old.get(t["id"])
            t["fingerprint"] = fingerprints[t["id"]]
            if prev and prev.get("fingerprint") == t["fingerprint"]:
                # Una relectura sin cambios conserva también QA, sesiones y esperas pendientes.
                t.update(prev, check=t["check"], weight=t["weight"], refs=t["refs"], deps=t["deps"], files=t["files"],
                         milestone=t["milestone"], accept=t["accept"])
            elif prev:
                if prev.get("escalated"):
                    t.update(escalated=True, rounds=prev.get("rounds", 0))
                if not t.get("audit"):
                    if prev["status"] == "done":
                        if productivity is not None:
                            t["productivity_cycle"] = productivity_cycle(productivity["since_ms"], complete=True)
                    elif productivity_started(prev):
                        t["productivity_cycle"] = productivity_cycle()
        if p["status"] == "done" and any(t["status"] != "done" for t in tasks):
            p["status"] = "paused"
            p["stats"].pop("finished", None)
        assist = p.get("assist") or {}
        if assist.get("status") == "queued":
            tid = assist["task"]
            if tid not in fingerprints or old.get(tid, {}).get("fingerprint") != fingerprints[tid]:
                p.pop("assist")
        p.update(
            tasks=tasks,
            goal=m["project"]["goal"][:4000],
            check=m["project"]["check"][:1000],
            stage="build",
            display=p.get("display") or bool(m["project"].get("display")),
            milestones=[dict(id=x["id"], title=x["title"].strip()[:200]) for x in m.get("milestones") or []],
        )
        p.setdefault("doc", {})["warnings"] = warnings[:20]
        record(
            p,
            "done",
            f"Especificación válida: {len(tasks)} tareas, peso total {weight(tasks, None)}.",
        )

    def documenter(self, agent):
        """Comprueba que el agente puede documentar en este equipo."""
        if agent not in ("claude", "codex", "opencode"):
            raise Fault("Agente de documentación desconocido.")
        available = self.clouds if agent in agents.CLOUD else self.deps
        if not available.get(agent):
            raise Fault(f"{agents.LABEL[agent]} no está disponible en este equipo.")

    def queue_docs(self, p, extra="", agent=None):
        doc = p["doc"]
        if agent is None:
            agent = doc["agent"]
        self.documenter(agent)
        if agent != doc["agent"]:
            doc.update(agent=agent, session=None)
        if doc["status"] == "failed":
            doc["attempts"] = 0
        if extra:
            doc["extra"] = (doc.get("extra", "") + "\n" + extra).strip()[-6000:]
            doc["pending_extra"] = (doc.get("pending_extra", "") + "\n" + extra).strip()[-6000:]
            if doc.get("review") == "passed":
                doc["review"] = "pending"
        doc.update(status="queued", retry=0)
        p["stage"] = "docs"
        record(p, "queue", f"Documentación en cola con {agents.LABEL[doc['agent']]}")

    # Acciones del panel
    def external(self, d):
        pid = d.get("id")
        folder = next((f for f in legacy.find(self.root) if "ext-" + f.name == pid), None)
        if not folder:
            raise Fault("Supervisor externo desconocido.")
        if d["action"] == "halt":
            return legacy.halt(folder)
        with self.mu:
            if self.busy:
                raise Fault("Espera al cierre de la sesión de Custodia en curso.")
            legacy.launch(folder)
        self.wake.set()
        return pid

    def change(self, d):
        action = d.get("action")
        if action in ("launch", "halt"):
            return self.external(d)
        # Las consultas a los motores no deben impedir una pausa en otro hilo.
        if action == "discover":
            from .providers import discover

            with self.mu:
                self.discovery += 1
                ticket = self.discovery
            found = discover()
            with self.mu:
                if ticket == self.discovery:
                    self.models = found
                    if not self.fixed:
                        self._refresh_levels(found)
                    if self.rejected:
                        self._clear_rejection()
                        self.reasoning_epoch += 1
                return len(self.models)
        if action == "configure":
            with self.mu:
                prior = self.conf
                data = dict(prior, **d)
            conf = validate(data) if self.fixed else configured(data)
            if self.fixed and reasoning.profile(conf) == reasoning.profile(prior):
                conf["reasoning_levels"] = prior.get("reasoning_levels", [])
        with self.mu:
            if action == "create":
                ans = self.create(d)
            elif action == "configure":
                if self.conf is not prior:
                    raise Fault("La configuración cambió. Actualiza la página y vuelve a intentarlo.")
                save(self.data / "motor.json", {
                    k: v for k, v in conf.items() if k not in ("rotate", "source", "reasoning_levels")
                })
                self._apply_model(conf, explicit=True)
                self.discovery += 1
                self.meter.target(self.conf["endpoint"], self.conf["model"])
                self.engine = dict(ok=False, detail="Comprobando")
                self.next_health = 0
                ans = True
            elif action == "refresh":
                self.next_health = 0
                self.clouds = agents.available()
                self.deps = dependencies()
                ans = True
            elif action == "inspect":
                return self.inspect(d)
            else:
                ans = self.project_action(action, d)
            self.persist()
            self.wake.set()
            return ans

    def _refresh_levels(self, models):
        # Al desaparecer el perfil también caducan sus niveles confirmados.
        levels = next((
            m.get("reasoning_levels", []) for m in models
            if isinstance(m, dict) and m.get("model") == self.conf["model"]
            and m.get("endpoint") == self.conf["endpoint"]
        ), [])
        if levels != self.conf.get("reasoning_levels", []):
            effort = self.conf["reasoning_effort"]
            if levels and effort not in levels:
                effort = "auto"
            self._apply_model(dict(self.conf, reasoning_levels=levels, reasoning_effort=effort))
            self.persist()

    def _clear_rejection(self):
        if self.rejected:
            save(self.rejection_file, None)
            self.rejected = False

    def _remember_rejection(self, p, busy):
        if (not busy["activity"].rejected_effort or self.rejected or busy["epoch"] != self.reasoning_epoch
                or busy["discovery"] != self.discovery):
            return
        self.rejected = True
        try:
            save(self.rejection_file, reasoning.profile(busy["conf"]))
        except OSError:
            record(p, "error", "No se pudo guardar la incompatibilidad del motor.")
        effort_event(p, busy["task"], "El motor rechazó el nivel solicitado")

    def _apply_model(self, conf, *, explicit=False):
        previous = self.conf
        if explicit or reasoning.profile(previous) != reasoning.profile(conf):
            self._clear_rejection()
        if (reasoning.profile(previous) != reasoning.profile(conf)
                or previous.get("reasoning_policy", "configured") != conf["reasoning_policy"]
                or previous.get("reasoning_levels", []) != conf.get("reasoning_levels", [])):
            self.reasoning_epoch += 1
            for p in self.items:
                for task in p["tasks"]:
                    reasoning.reset(task, keep_budget=True)
        self.conf = conf

    def suspend(self, p, reason):
        """Pausa un proyecto. Con una sesión activa pide su cierre y el turno guarda el avance."""
        if p["id"] in self.busy:
            p["pause"] = True
            self.cancel.setdefault(p["id"], threading.Event()).set()
            record(p, "pause", reason + ". Deteniendo la sesión y guardando el avance.")
        else:
            p["status"] = "paused"
            record(p, "pause", reason)

    def adopt_head(self, p):
        """Al reintentar un proyecto bloqueado se continúa desde los commits hechos fuera de Custodia."""
        try:
            work = self.path(p)
        except Fault:
            # El turno siguiente bloquea el proyecto con su motivo.
            return
        if (work / ".git").is_symlink() or not (work / ".git").is_dir():
            return
        with lock(work, False):
            head, previous = git(work, "rev-parse", "HEAD"), p["head"]
            if head == previous:
                return
            if p["mode"] == "spec":
                self.import_spec(p, work)
            p["head"] = head
            record(p, "git", f"Se continúa desde el commit {head[:8]}, hecho fuera de Custodia. El anterior era {previous[:8]}.")

    def project_action(self, action, d):
        p = next((p for p in self.items if p["id"] == d.get("id")), None)
        if not p:
            raise Fault("Este proyecto no admite cambios desde este panel.")
        status = p["status"]
        doc = p.get("doc") or {}
        if p["id"] in self.busy and action in ("forget", "reload", "document", "edit", "display", "extend", "discard"):
            raise Fault("Espera al cierre de la sesión de este proyecto.")
        if p["stage"] == "docs" and action in ("append", "edit", "unblock", "reload"):
            raise Fault("El plan no se puede cambiar durante la fase de documentación.")
        if action == "extend":
            self.extend(p, d)
        elif action == "discard":
            self.discard(p)
        elif action == "document" and p["stage"] == "docs" and doc.get("agent"):
            self.queue_docs(p, optional(d.get("extra"), "Instrucciones", 6000), d.get("agent"))
        elif action == "stopdocs" and doc.get("status") in ("queued", "running", "invalid", "limit"):
            if doc["status"] == "running":
                self.cancel.setdefault(p["id"], threading.Event()).set()
                doc["status"] = "stopping"
                record(p, "pause", "Deteniendo la documentación")
            else:
                doc["status"] = "draft"
                record(p, "pause", "Documentación detenida")
        elif action == "reload" and p["mode"] == "spec" and p["stage"] == "build" and status != "running":
            work = self.path(p)
            with lock(work, False):
                head = git(work, "rev-parse", "HEAD")
                self.import_spec(p, work)
                p["head"] = head
        elif action == "resume" and status in ("paused", "blocked", "done") and p["stage"] == "build":
            if not any(t["status"] != "done" for t in p["tasks"]):
                raise Fault("No quedan tareas. Añade otra para continuar.")
            if status == "blocked" or any(t["status"] == "blocked" for t in p["tasks"]):
                self.adopt_head(p)
            for t in p["tasks"]:
                if t["status"] == "blocked" or (status == "blocked" and t["status"] == "pending"):
                    if t["status"] == "blocked":
                        reasoning.reset(t)
                        if t.pop("dirty", None):
                            t["note"] = ""
                    t.update(status="pending", failures=0, stalls=0, retries=0, same=0, rounds=0, retry=0, qa=0)
            p.update(status="queued", pause=False, begun=True)
            record(p, "queue", "Proyecto en cola")
        elif (action == "pause" and status in ("queued", "running")) or (action == "abort" and status == "running"):
            self.suspend(p, "Pausa solicitada" if p["id"] in self.busy else "Proyecto en pausa")
        elif action == "display" and status != "running":
            p["display"] = not p.get("display", False)
            record(p, "create", "Pantalla virtual " + ("activada" if p["display"] else "desactivada"))
        elif action == "now":
            for t in p["tasks"]:
                t["retry"] = 0
            if doc:
                doc["retry"] = 0
            record(p, "queue", "Reintento adelantado")
        elif action in ("first", "up", "down", "last"):
            slots = [
                i for i, item in enumerate(self.items)
                if item["id"] not in self.busy
                and (item["status"] == "queued" or (item.get("doc") or {}).get("status") in ("queued", "invalid"))
            ]
            waiting = [self.items[i] for i in slots]
            if p not in waiting:
                raise Fault("El proyecto ya no está en espera.")
            i = waiting.index(p)
            j = dict(first=0, up=max(0, i - 1), down=i + 1, last=len(waiting) - 1)[action]
            waiting.insert(j, waiting.pop(i))
            for slot, item in zip(slots, waiting):
                self.items[slot] = item
        elif action == "unblock":
            t = next((t for t in p["tasks"] if t["id"] == d.get("task")), None)
            if not t or t["status"] != "blocked":
                raise Fault("La tarea no está bloqueada.")
            reasoning.reset(t)
            if t.pop("dirty", None):
                t["note"] = ""
            t.update(status="pending", failures=0, stalls=0, retries=0, same=0, rounds=0, retry=0, qa=0, session=None, resume=False)
            if status == "blocked":
                p["status"] = "paused"
            record(p, "queue", t["id"] + " · Desbloqueada a mano")
        elif action == "append" and p["mode"] == "plan":
            p["tasks"].extend(make_tasks(d["tasks"], len(p["tasks"]), {t["id"] for t in p["tasks"]}))
            if status == "done":
                p["status"] = "paused"
            record(p, "create", "Plan ampliado")
        elif action == "edit" and p["mode"] == "plan" and status in ("paused", "blocked"):
            task = next((t for t in p["tasks"] if t["status"] != "done"), None)
            if not task or task["id"] != d.get("task") or task["status"] not in ("pending", "blocked"):
                raise Fault("La tarea indicada ya no es la próxima tarea editable.")
            revision = task.get("revision", 0)
            if str(d.get("revision", 0)) != str(revision):
                raise Fault("El criterio ha cambiado. Vuelve a abrir la tarea.")
            check = text(d.get("check"), "Prueba", 1000)
            accept = text(d.get("accept"), "Criterio", 2800)
            if (accept != task["accept"] or check != (task.get("check") or p["check"])) and productivity_started(task):
                task["productivity_cycle"] = productivity_cycle()
            reasoning.reset(task)
            task.pop("qa_output", None)
            task.pop("checked", None)
            task.pop("check_first", None)
            task.update(check=check, accept=accept, revision=revision + 1, phase="QA" if task.get("audit") else "DEV",
                        note="", qa=0, session=None, resume=False)
            if task["status"] == "blocked":
                task["status"] = "pending"
            record(p, "create", "Se actualizó el criterio de " + task["id"])
        elif action == "forget" and status in ("paused", "done", "blocked") and doc.get("status") != "running":
            self.items.remove(p)
        else:
            raise Fault("Acción no disponible para el estado actual.")
        return p["id"]

    # Planificación
    def eligible(self, p):
        tasks = p["tasks"]
        if p["mode"] != "spec":
            t = next((t for t in tasks if t["status"] != "done"), None)
            return [t] if t and t["status"] != "blocked" else []
        done = {t["id"] for t in tasks if t["status"] == "done"}
        return [t for t in tasks if t["status"] in ("pending", "running") and all(x in done for x in t["deps"])]

    def pick(self, p):
        assist = p.get("assist") or {}
        waiting = assist.get("task") if assist.get("status") == "queued" else None
        ready = [t for t in self.eligible(p) if t["id"] != waiting and t.get("retry", 0) <= now()]
        # Primero la tarea con una sesión a medias, para no dispersar el trabajo.
        return next((t for t in ready if t.get("resume") or t.get("wip")), ready[0] if ready else None)

    def revoke(self, p):
        """Retira una consulta en cola si su supervisor ya no es el configurado."""
        assist = p.get("assist") or {}
        if assist.get("status") != "queued" or assist["agent"] == self.conf.get("escalate"):
            return
        assist["status"] = "stopped"
        for t in p["tasks"]:
            if t["id"] == assist["task"]:
                t.update(retry=0, escalated=False)
        record(p, "rotate", f"{assist['task']} · Consulta a {agents.LABEL[assist['agent']]} retirada: ya no es el supervisor configurado.")
        self.persist()

    def claim(self, lane):
        """Asigna un turno solo después de reservar el repositorio para toda la operación."""
        with self.mu:
            if self.stop.is_set() or (lane == "local" and not self.engine["ok"]):
                return None
            for p in self.items:
                pid = p["id"]
                if pid in self.busy:
                    continue
                self.revoke(p)
                doc = p.get("doc") or {}
                assist = p.get("assist") or {}
                if p["stage"] == "docs":
                    if doc.get("status") not in ("queued", "invalid") or doc.get("retry", 0) > now():
                        continue
                    if (doc["agent"] == "opencode") != (lane == "local"):
                        continue
                    kind, task, phase = "docs", "DOCS", "DOCS"
                elif p["status"] != "queued":
                    continue
                elif lane == "cloud" and assist.get("status") == "queued":
                    kind, task, phase = "assist", assist["task"], "ESCALADO"
                elif lane == "local" and (t := self.pick(p)):
                    kind, task, phase = "build", t["id"], t["phase"]
                else:
                    continue

                with ExitStack() as lease:
                    # Varios turnos pueden coexistir. El actualizador necesita la instalación en exclusiva.
                    try:
                        lease.enter_context(lock(BASE / "core", False, shared=True))
                    except Occupied:
                        self.wait = "Actualizando Custodia"
                        return None
                    try:
                        lease.enter_context(lock(self.path(p), False))
                    except Occupied:
                        self.wait = "Otro proceso está usando el repositorio"
                        continue
                    except (Fault, OSError):
                        if kind == "docs":
                            doc["status"] = "failed"
                        else:
                            p["status"] = "blocked"
                        record(p, "error", "No se puede reservar el repositorio. Revisa la carpeta y los permisos.")
                        if kind != "docs":
                            self.stop_queue(p)
                        self.persist()
                        continue

                    turn = Turn(p["mode"] in ("plan", "spec") and not t.get("audit")) if kind == "build" else None
                    if kind == "docs":
                        doc["status"] = "running"
                        label = f"Documentando con {agents.LABEL[doc['agent']]} · intento {doc.get('attempts', 0) + 1}"
                        suffix = "DOCS"
                    elif kind == "assist":
                        assist["status"] = "running"
                        label = f"{task} · Escalado a {agents.LABEL[assist['agent']]}"
                        suffix = "ASSIST"
                    else:
                        t["status"] = "running"
                        p.update(status="running", active=task)
                        label = phase + " · " + task + " · " + t["title"]
                        suffix = task + "-" + phase
                        self.wait = ""
                    p.update(log=f"{time.time_ns()}-{suffix}.jsonl", log_kind="cloud" if lane == "cloud" else "opencode")
                    conf = self.conf.copy()
                    decision = None
                    if lane == "local":
                        decision = reasoning.decide(conf, t if kind == "build" else None, self.rejected)
                        decision["phase"] = phase
                        conf["reasoning_effort"] = decision["effort"]
                        if decision["policy"] == "adaptive" and decision != p.get("reasoning"):
                            record(p, "reasoning", f"{task} · Razonamiento · {decision['effort']}")
                            p["events"][-1].update(decision=decision, task=task)
                    p["reasoning"] = decision
                    p.pop("reasoning_stats", None)
                    activity = sandbox.Activity(self.meter.period, turn) if lane == "local" else None
                    if kind == "build":
                        activity.reasoning = reasoning.Trace(decision)
                    record(p, "run", label)
                    self.persist()
                    snapshot = copy.deepcopy(p)
                    self.busy[pid] = dict(
                        lane=lane, kind=kind, task=task, phase=phase, since=now(), log=p["log"],
                        conf=conf, decision=decision, epoch=self.reasoning_epoch, discovery=self.discovery,
                        activity=activity,
                        lease=lease.pop_all(),
                    )
                    return kind, snapshot
            return None

    def _reserve_refocus(self, pid, log):
        """Reservar y persistir antes de cortar. Una sesión anterior no puede cancelar otra."""
        with self.mu:
            running = self.busy.get(pid)
            if (not running or running["log"] != log or running["epoch"] != self.reasoning_epoch
                    or running["phase"] not in ("DEV", "FIX") or self.stop.is_set()
                    or not running["activity"].reasoning.limit):
                return False
            p = next((p for p in self.items if p["id"] == pid), None)
            if not p or p.get("pause") or p.get("active") != running["task"]:
                return False
            task = next(t for t in p["tasks"] if t["id"] == running["task"])
            if task.get("adaptive", {}).get("used"):
                return False
            prior = task.copy()
            events, updated = p["events"], p["updated"]
            reasoning.intervene(task)
            task["adaptive"]["profile"] = reasoning.profile(running["conf"])
            task.update(session=None, resume=False)
            effort_event(p, task["id"], "Relevo por generación prolongada")
            try:
                self.persist()
            except OSError:
                p.update(events=events, updated=updated)
                task.clear()
                task.update(prior)
                return False
            return True

    @contextmanager
    def _finishing(self, snapshot):
        """Un resultado tardío nunca debe cerrar el turno de una sesión posterior."""
        pid = snapshot["id"]
        with self.mu:
            running = self.busy.get(pid)
            if not running or running["log"] != snapshot["log"]:
                yield None
                return
            try:
                yield next((p for p in self.items if p["id"] == pid), None)
                self.persist()
            finally:
                self.busy.pop(pid, None)
                self.cancel.pop(pid, None)
                running["lease"].close()

    def _reserve_qa_output(self, snapshot):
        """Persiste la intervención antes de permitir que la pasarela corte el turno."""
        with self.mu:
            p = next((p for p in self.items if p["id"] == snapshot["id"]), None)
            busy = self.busy.get(snapshot["id"])
            if (not p or not busy or busy["log"] != snapshot["log"] or busy["phase"] != "QA"
                    or p["active"] != snapshot["active"] or self.stopper(p).is_set()):
                return None
            task = next(t for t in p["tasks"] if t["id"] == p["active"])
            previous = task.get("qa_output")
            state = previous if previous and previous["head"] == p["head"] else {}
            if state.get("reserved") == snapshot["log"]:
                return "QA_LIMIT"
            count = state.get("count", 0)
            if count >= 2:
                return "RETRY"
            task["qa_output"] = dict(head=p["head"], count=count + 1, pending=True, reserved=snapshot["log"])
            if count:
                prior_session = task.get("session"), task.get("resume")
                task.update(session=None, resume=False)
            events, updated = p["events"], p["updated"]
            action = "continuación enfocada" if not count else "relevo de la sesión de QA"
            record(p, "rotate", f"{task['id']} · Límite de salida sin acciones · {action}")
            try:
                self.persist()
            except OSError:
                p.update(events=events, updated=updated)
                if previous is None:
                    task.pop("qa_output", None)
                else:
                    task["qa_output"] = previous
                if count:
                    task["session"], task["resume"] = prior_session
                return None
            return "QA_LIMIT"

    @staticmethod
    def verify_qa_base(work, head):
        if git(work, "status", "--porcelain") or git(work, "rev-parse", "HEAD") != head:
            raise Halt("El producto cambió antes de completar QA. Revisa el repositorio.")

    @staticmethod
    def check_event(p, task, attempt, log, result, note, attachment=""):
        label = "Comprobación" if attempt == 1 else "Repetición"
        details = (task, label, log, note)
        kind = "qa" if result in ("OK", "STOP") else "error"
        record(p, kind, " · ".join(filter(None, details)))
        if attachment:
            record(p, "qa", f"{task} · {label} · Adjuntos locales · {attachment}")

    @staticmethod
    def delivery_identity(p, t):
        return dict(head=p["head"], phase=t["phase"],
                    criterion=t.get("fingerprint") or t.get("revision", 0), command=t.get("check") or p.get("check"))

    def qa_identity(self, p, t):
        return dict(self.delivery_identity(p, t), review=p["log"])

    def save_turn(self, p, t, work, result):
        """Checkpoint de desarrollo o corrección con sus medidas.

        Quedan en el registro del turno para que `finish` los conserve si algo falla después.
        """
        running = self.busy[p["id"]]
        saved = running.setdefault("saved", {})
        if "before" not in saved:
            try:
                saved["before"] = store_bytes(work)
            except (OSError, Fault, subprocess.SubprocessError, ValueError):
                saved["before"] = None
        with running["activity"].turn.measure("git"):
            head = checkpoint(work, f"Custodia · {t['id']} · {t['phase']} · {result}")
        if head == saved.get("head"):
            return head
        saved["head"] = head
        try:
            after = store_bytes(work)
            if saved["before"] is not None:
                saved["growth"] = dict(delta=max(0, after - saved["before"]), total=after)
        except (OSError, Fault, subprocess.SubprocessError, ValueError):
            pass
        if head != p["head"]:
            stop = self.stopper(p)
            images = checkpoint_images(work, p["head"], head, stop)
            if images is not None or not stop.is_set():
                # Una pausa cancela la medición: no es un fallo del que avisar.
                saved["image_note"] = image_note(images)
        return head

    def note_check(self, p, t, command, passed, ms=None):
        """Guarda al momento cómo terminó una comprobación, para que una interrupción posterior no lo pierda."""
        with self.mu:
            current = next(item for item in self.items if item["id"] == p["id"])
            active = next(item for item in current["tasks"] if item["id"] == t["id"])
            if passed:
                active.pop("check_first", None)
            else:
                active["check_first"] = True
            if ms is not None and (passed or ms >= REUSE_MIN):
                remember_check(current, check_key(command, t["id"]), ms)
            self.persist()

    def check_delivery(self, p, t, work, tmp, log, command, skip, out):
        """Comprueba una entrega y, tras un fallo de QA que no sea claro, prueba una vez sobre otra copia."""
        qa = t["phase"] == "QA"
        stop = self.stopper(p)
        turn = self.busy[p["id"]]["activity"].turn
        failures = []
        for attempt in range(1, (2 if qa else 1) + 1):
            gate = Path(tmp) / f"gate-{attempt}"
            suffix = ".check.log" if attempt == 1 else ".retry.check.log"
            check_log = log.with_suffix(suffix)
            if qa:
                self.verify_qa_base(work, p["head"])
            result, note = "OK", "Pruebas superadas"
            attachment, tests, clear = "", (), ""
            try:
                if stop.is_set():
                    raise sandbox.Stop()
                with turn.measure("copy"):
                    copy_repository(work, gate, skip, tmp, out.setdefault("copy_notes", []).append)
                start = time.monotonic()
                with turn.measure("check" if attempt == 1 else "retry"):
                    sandbox.check(gate, check_log, command, stop, self.agent(p, "cache"), p.get("display", False))
                elapsed = int((time.monotonic() - start) * 1000)
                self.note_check(p, t, command, True, elapsed)
            except sandbox.Stop:
                result, note = "STOP", "Comprobación interrumpida"
            except sandbox.CheckFailed as e:
                elapsed = int((time.monotonic() - start) * 1000)
                self.note_check(p, t, command, False, elapsed)
                result, note, tests = "GATE", e.summary, e.tests
                if elapsed >= REUSE_MIN and len(tests) >= CLEAR_FAILURES:
                    clear = note.split(" · ")[1].lower()  # «fallaron N pruebas», con el recuento del resumen
                try:
                    attachment = artifacts.preserve(gate, check_log)
                except OSError:
                    attachment = "No se pudieron guardar los adjuntos"
            except sandbox.CheckUnfinished as e:
                self.note_check(p, t, command, False)
                # En QA nadie puede corregir la entrega: reintentar repetiría la revisión sin fin.
                # Un comando demasiado largo o que no informa tampoco se arregla reintentando, en ninguna fase.
                result = "GATE" if e.overrun or ordinary_review(p, t) else "RETRY"
                note = stream.clean(e, 280)
                if e.overrun:
                    clear = "superó un límite de tiempo"
            except OSError as e:
                result, note = "RETRY", e.strerror or "No se pudo preparar la comprobación"
            except (Fault, subprocess.SubprocessError) as e:
                result, note = "RETRY", stream.clean(e, 280)
            release_copy(tmp, gate.name, lambda note: out.setdefault("copy_notes", []).append(note))
            if qa:
                self.verify_qa_base(work, p["head"])
            if stop.is_set():
                result, note = "STOP", "Comprobación interrumpida"
            check = (t["id"], attempt, check_log.name if check_log.is_file() else "", result, note, attachment)
            failures += tests
            if qa and attempt == 1 and result == "GATE" and not clear:
                with self.mu:
                    current = next(item for item in self.items if item["id"] == p["id"])
                    active = next(item for item in current["tasks"] if item["id"] == t["id"])
                    self.check_event(current, *check)
                    if stop.is_set():
                        out.update(result="STOP", note="Revisión interrumpida tras la primera comprobación", session=None)
                        return
                    identity = self.qa_identity(p, t)
                    if self.qa_identity(current, active) != identity:
                        raise Halt("La entrega cambió antes de repetir la comprobación.")
                    active["qa_gate"] = dict(identity=identity, receipt=out["result"])
                    self.persist()
                first = note
                continue
            out["check"] = check
            if result == "OK":
                if not qa and p.get("mode") in ("plan", "spec"):
                    out["checked"] = dict(command=command, display=bool(p.get("display")), version=VERSION,
                                          at=now(), ms=elapsed, log=check_log.name)
                if attempt == 2:
                    out["check"] = (*check[:4], "Pruebas superadas en la repetición. El fallo inicial no se repitió.", attachment)
                return
            if qa and attempt == 2:
                out["session"] = None
                if result == "GATE":
                    result = "QA_GATE"
                    note = f"Comprobación inicial · {first}\nRepetición · {note}"
            elif qa and result == "GATE":
                # El resultado es claro y repetir una comprobación larga solo retrasa la corrección.
                result, note = "QA_GATE", f"Comprobación · {note}"
                out.update(session=None, clear=clear)
            listed = stream.failure_list(list(dict.fromkeys(failures)), note) if result in ("GATE", "QA_GATE") else ""
            out.update(result=result, note=f"{note}\n{listed}" if listed else note)
            return

    def memory(self, p, t, work):
        """Contexto para una sesión nueva: recuperación, notas propias y resumen de la anterior."""
        rows = [RECOVERY] if t.get("recovery") else []
        if t["phase"] != "QA":
            handoff = t.get("handoff", {})
            previous = t.get("last_log", "") if not handoff else ""
            log = handoff.get("log", previous)
            valid_log = re.fullmatch(r"\d+-" + re.escape(t["id"] + "-" + t["phase"]) + r"\.jsonl", log)
            if valid_log and handoff.get("delivery") == self.delivery_identity(p, t):
                summary = stream.digest(self.data / "runs" / p["id"] / log)
                report = [
                    f"Último checkpoint disponible · {p['head']}",
                    f"Motivo del relevo · {handoff['note']}",
                    "Próximo paso · Retoma el criterio pendiente. Comprueba los fallos o resultados desconocidos "
                    "sobre este checkpoint antes de emitir el recibo.",
                ]
                if summary:
                    report.append(summary)
                rows.append("\n".join(report))
            elif valid_log and previous:
                summary = stream.digest(self.data / "runs" / p["id"] / log)
                if summary:
                    rows.append("Historial anterior sin vínculo al checkpoint actual. Verifica los resultados de nuevo.\n"
                                + summary)
            own = notes(work, t["id"])
            if own:
                rows.append(f"Tus notas de sesiones anteriores ({NOTES}/{t['id']}.md):\n{own}")
        return "\n\n".join(rows)

    def stopper(self, p):
        return Either(self.stop, self.cancel.setdefault(p["id"], threading.Event()))

    def execute(self, p):
        work = self.path(p)
        conf = self.busy[p["id"]]["conf"]
        t = next(x for x in p["tasks"] if x["id"] == p["active"])
        if not work.is_dir() or (work / ".git").is_symlink() or not (work / ".git").is_dir():
            raise Halt("No se encuentra el repositorio gestionado.")
        if git(work, "rev-parse", "HEAD") != p["head"]:
            raise Halt("El HEAD cambió fuera de Custodia. Revisa el repositorio y pulsa Reintentar.")
        exclude(work)
        path = self.data / "runs" / p["id"] / p["log"]
        path.parent.mkdir(parents=True, exist_ok=True)
        phase = t["phase"]
        session = t.get("session") if t.get("resume") else None
        output = t.get("qa_output") if phase == "QA" else None
        guidance = output and output["head"] == p["head"] and output.get("pending")
        if output and (output["head"] != p["head"] or (guidance and output["count"] == 2)):
            session = None
        evidence = t.get("receipt_repair", {})
        repair = None
        if (session and not guidance and session == evidence.get("session")
                and evidence.get("delivery") == self.delivery_identity(p, t)
                and not git(work, "status", "--porcelain")):
            repair = evidence["outcome"]
        online = conf.get("internet", True)
        context = (spec.context(work, t, limit=spec.budget(conf["window"]), dedupe=ordinary_review(p, t))
                   if p["mode"] == "spec" and not session else "")
        prompt = (
            nudge(p, t, "QA_LIMIT" if guidance else t.get("reason", "SILENT"),
                  QA_LIMIT_GUIDANCE if guidance else t.get("note", ""), online, conf.get("vision"))
            if session
            else brief(p, dict(t, note="") if guidance else t, online, self.memory(p, t, work),
                       context, p.get("display"), conf.get("vision"))
        )
        if guidance and not session:
            review_summary = output.get("evidence", "Custodia no conservó evidencia del turno anterior.")
            prompt = f"{prompt}\n{review_summary}\n{QA_LIMIT_GUIDANCE}"
        if repair:
            prompt = receipt_prompt(t, repair)
        skip = shutil.ignore_patterns(".custodia")
        copy_notes = []
        running = self.busy[p["id"]]
        activity = running["activity"]
        turn = activity.turn
        delivered = None
        with tempfile.TemporaryDirectory(prefix="cus-review-") as tmp:
            target = work
            if phase == "QA":
                if git(work, "status", "--porcelain"):
                    raise Halt("Hay cambios externos antes de QA. Revisa el repositorio.")
                target = Path(tmp) / "review"
                with turn.measure("copy"):
                    copy_repository(work, target, skip, tmp, copy_notes.append)
            role = "qa" if phase == "QA" else "dev"
            if running["decision"]["reason"] == "refocus":
                with self.mu:
                    if self.stopper(p).is_set():
                        return dict(result="STOP")
                    current = next(item for item in self.items if item["id"] == p["id"])
                    active = next(x for x in current["tasks"] if x["id"] == t["id"])
                    if active.get("adaptive", {}).pop("guide", False):
                        self.persist()
                        prompt = reasoning.GUIDANCE + "\n\n" + prompt
            trace = activity.reasoning
            if trace.limit and phase in ("DEV", "FIX"):
                trace.reserve = lambda: self._reserve_refocus(p["id"], p["log"])
            if phase == "QA":
                trace.reserve_output = lambda: self._reserve_qa_output(p)
            try:
                with activity.measure_agent():
                    out = sandbox.invoke(
                        target, path, conf, prompt, t["id"], self.stopper(p),
                        self.agent(p, role), self.agent(p, "cache"), session, p.get("display", False),
                        self.meter, activity, outcomes(p),
                        **({"receipt_repair": repair} if repair else {}),
                    )
            finally:
                trace.reserve = None
                trace.reserve_output = None
            if copy_notes:
                out.setdefault("copy_notes", []).extend(copy_notes)
            if phase == "QA":
                self.verify_qa_base(work, p["head"])
                changes = changed_review_files(work, target, tolerate=bool(t.get("check") or p.get("check")))
                release_copy(tmp, "review", lambda note: out.setdefault("copy_notes", []).append(note))
                if any(c.kind == "producto" for c in changes):
                    out.update(
                        result="STOP" if self.stopper(p).is_set() else "QA_DIRTY",
                        note=dirty_hint(changes), session=None, qa_dirty=True,
                        qa_changes=changes, qa_verdict=out["result"],
                    )
                elif changes:
                    out["qa_tracking"] = changes.total
            if out.get("repaired") and not out.get("qa_dirty"):
                if git(work, "status", "--porcelain") or git(work, "rev-parse", "HEAD") != p["head"]:
                    raise Halt("La entrega cambió durante la corrección del recibo.")
            if out["result"] in ("OK", "DONE"):
                activity.state = "comprobando"
                command = t.get("check") or p.get("check")
                if phase != "QA" and not git(work, "status", "--porcelain") and not t.get("wip") and out["result"] == "OK":
                    out.update(result="NOCHANGE", note="No hay cambios de producto para verificar.")
                elif command:
                    if phase != "QA":
                        # La copia comprobada parte del commit de la entrega, igual que en QA.
                        delivered = self.save_turn(p, t, work, out["result"])
                    reused, expected = reusable_check(p, t), review_first(p, t)
                    if reused:
                        out["reused"] = reused
                    elif expected:
                        out["deferred"] = expected
                    else:
                        self.check_delivery(p, t, work, tmp, path, command, skip, out)
                if phase == "QA":
                    self.verify_qa_base(work, p["head"])
                    out["qa_verified"] = True
        activity.state = "guardando"
        if activity.reasoning.interrupted.is_set():
            try:
                if git(work, "rev-parse", "HEAD") != p["head"]:
                    raise Halt("El repositorio cambió durante el relevo. Revisa los cambios.")
                with turn.measure("git"):
                    out["head"] = checkpoint(work, f"Custodia · {t['id']} · {phase} · REFOCUS")
            except Halt:
                raise
            except (OSError, Fault, subprocess.SubprocessError) as exc:
                raise Halt("No se pudo guardar el relevo. Revisa el repositorio.") from exc
            return out
        if phase == "QA":
            out["head"] = p["head"]
            return out
        out["head"] = self.save_turn(p, t, work, out["result"])
        if out["result"] == "YIELD" and out["head"] != p["head"] and (t.get("check") or p.get("check")):
            out["tracking"] = only_tracking(work, p["head"], out["head"])
        saved = running["saved"]
        out.update((k, saved[k]) for k in ("growth", "image_note") if k in saved)
        checked = out.pop("checked", None)
        if checked and out["result"] == "OK" and delivered == out["head"]:
            out["checked"] = dict(checked, head=delivered)
        return out

    def finish(self, snapshot, out):
        """Aplica el resultado de una sesión de implementación o revisión."""
        end = time.monotonic_ns()
        offline = False
        if out["result"] == "RETRY":
            with self.mu:
                running = self.busy.get(snapshot["id"])
                if not running or running["log"] != snapshot["log"]:
                    return
                conf = running["conf"]
            offline = not health(conf)["ok"]
        with self._finishing(snapshot) as p:
            if p is None:
                return
            t = next(x for x in p["tasks"] if x["id"] == snapshot["active"])
            qa_before = t.get("qa", 0)
            t.pop("receipt_repair", None)
            saved = self.busy[p["id"]].get("saved", {})
            for k in ("head", "growth", "image_note"):
                # Un fallo posterior al checkpoint no pierde el commit ni sus avisos.
                if k in saved:
                    out.setdefault(k, saved[k])
            if t["phase"] != "QA":
                t.pop("checked", None)
            result, note = out["result"], out.get("note", "")
            dirty = result == "QA_DIRTY"
            head = out.get("head") or p["head"]
            changed = head != p["head"]
            gate = t.pop("qa_gate", None)
            if t["phase"] == "QA" and result in ("OK", "DONE", "QA_GATE"):
                if self.stopper(p).is_set():
                    result, note = "STOP", "Revisión interrumpida"
                elif out.get("qa_verified"):
                    try:
                        if gate and gate["identity"] != self.qa_identity(p, t):
                            raise Halt("La entrega cambió durante la repetición.")
                        self.verify_qa_base(self.path(p), snapshot["head"])
                    except (Fault, OSError, subprocess.SubprocessError) as e:
                        result, note = "HALT", stream.clean(e)
            if out.get("check"):
                self.check_event(p, *out["check"])
            if out.get("reused") and result in ("OK", "DONE"):
                reused = out["reused"]
                record(p, "qa", f"{t['id']} · Comprobación reutilizada · {reused['log']} · "
                                f"{reused['ms'] // 60000} min · mismo commit")
            if changed:
                t.pop("qa_output", None)
            for k in ("failures", "stalls", "retries", "rounds", "qa", "compactions", "same"):
                t.setdefault(k, 0)
            busy = self.busy.get(p["id"]) or {}
            st = p["stats"]
            trace = busy["activity"].reasoning
            p["reasoning_stats"] = trace.summary()
            if trace.interrupted.is_set() and result != "HALT":
                result, note = "REFOCUS", "Relevo por generación prolongada"
            self._remember_rejection(p, busy)
            if busy["epoch"] == self.reasoning_epoch:
                if result == "SILENT" and not out.get("compactions") and trace.late():
                    if (t["phase"] in ("DEV", "FIX") and not t.get("adaptive", {}).get("used")
                            and not p.get("pause") and not self.stop.is_set()):
                        reasoning.intervene(t)
                    effort_event(p, t["id"], "Umbral observado al finalizar el paso")
                elif trace.observed and not trace.interrupted.is_set() and not any(
                    e.get("task") == t["id"] and e.get("message") == "Umbral observado sin interrupción"
                    for e in p["events"]
                ):
                    effort_event(p, t["id"], "Umbral observado sin interrupción")
                reasoning.quality(t, busy["decision"], result)
                if "adaptive" in t:
                    t["adaptive"]["profile"] = reasoning.profile(busy["conf"])
            activity = busy["activity"]
            busy["measurement"] = activity.measurement(end)
            activity.add_totals(st)
            elapsed = max(0, now() - busy["since"])
            # Mismo intervalo para coste y peso. Excluye la documentación y el trabajo anterior a la medición.
            costs = st.setdefault("evaluation", dict(active_ms=0, generated=0, requests=0, measured=0, approved=0,
                                                      refocus=0, rejections=0))
            costs["active_ms"] += elapsed
            costs["generated"] += activity.tokens_out
            costs["requests"] += activity.requests
            costs["measured"] += activity.measured
            costs["refocus"] += int(trace.interrupted.is_set())
            costs["rejections"] += int(result == "FAIL" and t["phase"] == "QA")
            # Mismos intervalos, imputados al nivel reservado aunque la política cambie durante la sesión.
            level = reasoning.effort_level(busy["decision"])
            if level:
                reasoning.record_effort(st, level, active_ms=elapsed, generated=activity.tokens_out,
                                        requests=activity.requests, measured=activity.measured,
                                        rejected=result == "FAIL" and t["phase"] == "QA")
            st["sessions"] += 1
            st["active_ms"] += elapsed
            st["build_ms"] = st.get("build_ms", 0) + elapsed
            st["tokens_in"] += out.get("tokens_in") or 0
            st["tokens_out"] += out.get("tokens_out") or 0
            identity = self.delivery_identity(p, t)
            if result == "QA_DIRTY" and out.get("qa_changes"):
                count = dirty_count(t, identity) + 1
                t["dirty"] = dict(count=count, identity=identity)
                if count >= DIRTY_LIMIT:
                    record(p, "error", f"{t['id']} · Dictamen descartado · {dirty_event(out.get('qa_verdict'), out['qa_changes'])}")
                    result, note = "HALT", dirty_halt(out["qa_changes"], count)
            elif result in ("OK", "DONE", "FAIL", "GATE", "QA_GATE"):
                t.pop("dirty", None)
            p.update(head=head, status="queued", active=None)
            before = t.get("note")
            t.update(status="pending", note=note, wip=changed or t.get("wip", False))
            if t["phase"] != "QA":
                t["handoff"] = dict(log=snapshot["log"], note=stream.clean(stream.split_failures(note)[0] or result, 260),
                                    delivery=self.delivery_identity(p, t))
            if changed:
                p["progressed"] = now()
                record(p, "git", "Checkpoint · " + head[:8])
                if out.get("image_note"):
                    record(p, "git", out["image_note"])
            if out.get("compactions"):
                t["compactions"] += out["compactions"]
                record(p, "rotate", f"{t['id']} · {out['compactions']} compactaciones de contexto")
            growth = out.get("growth") or {}
            kinds = [k for k, over in (("delta", growth.get("delta", 0) > GROWTH_LIMIT),
                                       ("total", growth.get("total", 0) > GROWTH_TOTAL)) if over]
            warned, last = t.get("growth_warned"), p.get("growth_total")
            if type(last) is int and 0 <= growth.get("total", last) < last:
                # El almacén se compactó. Con la referencia anterior no se avisaría hasta volver a superarla.
                p["growth_total"] = growth["total"]
            fresh_delta = "delta" in kinds and not (isinstance(warned, list) and "delta" in warned)
            fresh_total = "total" in kinds and not (
                type(last) is int and last >= 0 and growth["total"] <= last + GROWTH_STEP)
            if fresh_delta:
                t["growth_warned"] = ["delta"]
            if fresh_total:
                p["growth_total"] = growth["total"]
            if fresh_delta or fresh_total:
                record(p, "git", f"{t['id']} · {growth_note(growth, kinds)}")
            for copy_note in out.get("copy_notes", [])[:1]:
                record(p, "git", f"{t['id']} · {copy_note}")
            if out.get("qa_tracking") and result in ("OK", "DONE", "FAIL", "GATE", "QA_GATE"):
                n = out["qa_tracking"]
                record(p, "qa", f"{t['id']} · La revisión modificó {n} {'archivo' if n == 1 else 'archivos'} "
                                "de seguimiento en su copia. Los cambios se descartan y el dictamen se conserva.")
            session = out.get("session")
            output = t.get("qa_output", {})
            reserved_output = output.get("reserved") == snapshot["log"]
            if out.get("qa_dirty"):
                output.pop("pending", None)
            elif reserved_output and out.get("evidence"):
                output["evidence"] = out["evidence"]
            elif result != "STOP" and not reserved_output:
                output.pop("pending", None)

            def fresh(reason=""):
                t.update(session=None, resume=False, nudges=0, reason=reason)

            def follow(reason):
                # Continuar la misma sesión conserva lo que el agente ya sabe. Si el error se repite, se cambia.
                if session and t.get("nudges", 0) < 3 and t["same"] < 3:
                    t.update(session=session, resume=True, reason=reason, nudges=t.get("nudges", 0) + 1)
                else:
                    fresh(reason)

            if result not in ("OK", "DONE", "STOP", "YIELD", "ROTATE", "REFOCUS", "QA_LIMIT"):
                sig = signature(note)
                t["same"] = t["same"] + 1 if sig == t.get("errsig") else 1
                t["errsig"] = sig
                st["errors"] += 1
            elif result not in ("STOP", "REFOCUS"):
                t["same"] = 0
                t["errsig"] = ""

            if result in ("OK", "DONE"):
                # Una corrección que vuelve a QA todavía no ha superado la tarea.
                t.update(stalls=0, failures=0, retries=0, wip=False, recovery=False)
                fresh()
                if p["mode"] == "watch" and t["phase"] == "DEV" and result == "OK":
                    reasoning.reset(t)
                    t["rounds"] = 0
                    record(p, "done", "Unidad de trabajo verificada · " + stream.clean(note, 200))
                elif t["phase"] == "QA":
                    reasoning.reset(t)
                    t.pop("qa_output", None)
                    t.update(status="done", commit=head, finished=now(), rounds=0)
                    t.pop("growth_warned", None)
                    t.pop("checked", None)
                    t.pop("check_first", None)
                    st["done_weight"] += t.get("weight", 1)
                    costs["approved"] += t.get("weight", 1)
                    if level:
                        reasoning.approve_effort(st, level, t.get("weight", 1))
                    st["done_count"] = st.get("done_count", 0) + 1
                    record(p, "done", t["id"] + (" · Auditoría final superada" if t.get("audit") else " · Aprobada en QA independiente"))
                else:
                    t["phase"] = "QA"
                    if valid_checked(out.get("checked")):
                        t["checked"] = out["checked"]
                    if result == "DONE":
                        t["audit"] = True
                    record(p, "qa", t["id"] + (
                        f" · Entrega guardada. La comprobación completa, de unos {out['deferred'] // 60000} min, "
                        "se ejecutará tras la revisión." if out.get("deferred")
                        else " · Pruebas superadas. Pendiente de revisión."))
            elif result == "REFOCUS":
                t.update(session=None, resume=False, reason="")
            elif result == "QA_LIMIT":
                fresh("QA_LIMIT")
                if output.get("count") == 1 and session:
                    t.update(session=session, resume=True)
            elif result == "HALT":
                t["status"] = "blocked"
                fresh()
                record(p, "error", "Requiere revisión · " + note)
            elif result == "STOP":
                if gate or out.get("qa_dirty") or (reserved_output and output["count"] == 2):
                    fresh()
                elif session:
                    t.update(session=session, resume=True, reason="STOP")
                record(p, "rotate", "Sesión interrumpida." + (" Se retomará la misma sesión." if t.get("resume") else ""))
            elif result in ("YIELD", "ROTATE"):
                advanced = changed and not out.get("tracking")
                t["stalls"] = 0 if advanced else t["stalls"] + 1
                if result == "YIELD" and not advanced and t["phase"] != "QA":
                    t["note"] = stalled_note(note, t["wip"])
                fresh()
                record(p, "rotate", f"{t['id']} · Sesión nueva con notas · {note}")
            elif result in ("FAIL", "QA_GATE") and t["phase"] == "QA":
                t.update(qa=t["qa"] + 1, phase="FIX", wip=False)
                fresh()
                if result == "FAIL":
                    record(p, "error", t["id"] + " · QA rechazó la entrega · " + note)
                else:
                    reason = (f"No se repite la comprobación porque {out['clear']}." if out.get("clear")
                              else "Fallaron las dos comprobaciones.")
                    record(p, "error", f"{t['id']} · QA dio un dictamen favorable. {reason} Pasa a corrección.")
            else:
                # SILENT, RETRY, GATE, NOCHANGE o FAIL de desarrollo: se insiste en la misma sesión.
                if result in ("SILENT", "RETRY", "QA_DIRTY"):
                    if offline:
                        # Corte del servidor de inferencia: no es culpa de la tarea.
                        self.next_health = 0
                        t["same"] = 0
                    else:
                        t["retries"] += 1
                    if result == "RETRY":
                        t["retry"] = now() + min(300, 10 * 2 ** min(5, t["retries"])) * 1000
                else:
                    t["failures"] += 1
                follow(result)
                if result == "SILENT" and out.get("repair_kind") and t.get("resume"):
                    t["receipt_repair"] = dict(session=session, outcome=out["repair_kind"],
                                               delivery=self.delivery_identity(p, t))
                label = dict(
                    SILENT="Sin recibo, se pide continuar",
                    RETRY="Fallo técnico, se reintenta",
                    QA_DIRTY="Dictamen descartado. Se abrirá una revisión limpia",
                    GATE="Comprobación fallida, se pide corregir",
                    NOCHANGE="OK sin cambios, se pide implementar",
                    FAIL="El agente declaró FAIL, se pide otra vía",
                ).get(result, result)
                if result == "QA_DIRTY" and out.get("qa_changes"):
                    note = dirty_event(out.get("qa_verdict"), out["qa_changes"])
                record(p, "error", f"{t['id']} · {label} · {stream.split_failures(note)[0]}")
            if t["phase"] != "QA" and result not in ("OK", "DONE", "GATE", "QA_GATE"):
                # Un relevo o un corte no pierde las pruebas que aún hay que corregir.
                t["note"] = stream.keep_failures(before, t["note"])
            if busy["measurement"] is not None:
                record_productivity(p, t, busy["phase"], qa_before, dirty and busy["phase"] == "QA",
                                    busy["measurement"])
            if result != "REFOCUS" and t["status"] != "blocked" and any(t.get(k, 0) >= v for k, v in LIMITS.items()):
                self.escalate(p, t)
            self.settle(p)

    def escalate(self, p, t):
        """Escalera de recuperación: espera y estrategia nueva, supervisor opcional y, al final, bloqueo."""
        t.update(stalls=0, failures=0, retries=0, qa=0, same=0, session=None, resume=False, nudges=0)
        t.pop("receipt_repair", None)
        if t["rounds"] >= len(ROUNDS):
            t.update(status="blocked", recovery=False, reason="", retry=0)
            record(p, "error", f"{t['id']} · Bloqueada tras {len(ROUNDS)} rondas de recuperación. Requiere revisión; se continúa con las tareas independientes.")
            return
        t.update(rounds=t["rounds"] + 1, recovery=True, reason="RECOVERY")
        helper = self.conf.get("escalate")
        if helper and not t.get("escalated") and self.clouds.get(helper):
            t["escalated"] = True
            t["retry"] = now() + 24 * 3600 * 1000
            p["assist"] = dict(task=t["id"], agent=helper, status="queued", note=t.get("note", ""))
            record(p, "error", f"{t['id']} · Sin avance. Se consulta a {agents.LABEL[helper]} como supervisor.")
            return
        wait = ROUNDS[t["rounds"] - 1]
        t["retry"] = now() + wait * 1000
        at = datetime.datetime.fromtimestamp(t["retry"] / 1000).strftime("%H:%M")
        record(p, "error", f"{t['id']} · Sin avance. Ronda de recuperación {t['rounds']} a las {at}.")

    def stop_queue(self, p):
        """Con la política «stop», un proyecto bloqueado pausa los demás."""
        if self.conf.get("after_block") != "stop":
            return
        for q in self.items:
            if q is not p and q["status"] in ("queued", "running") and not q.get("pause"):
                self.suspend(q, f"Cola detenida porque {p['name']} se bloqueó")

    def settle(self, p):
        """Estado del proyecto tras un cambio: terminado, bloqueado o en cola."""
        tasks = p["tasks"]
        if tasks and all(t["status"] == "done" for t in tasks):
            p["status"] = "done"
            p["stats"]["finished"] = now()
            record(p, "done", "Proyecto terminado: todas las tareas verificadas")
        elif not self.eligible(p):
            p["status"] = "blocked"
            record(p, "error", "Sin tareas ejecutables: las restantes están bloqueadas o dependen de una bloqueada.")
            self.stop_queue(p)
        if p.pop("pause", False) and p["status"] == "queued":
            p["status"] = "paused"
            record(p, "pause", "Proyecto en pausa")

    def document(self, p):
        """Una sesión del agente de documentación y la validación del contrato."""
        work = self.path(p)
        doc = p["doc"]
        path = self.data / "runs" / p["id"] / p["log"]
        path.parent.mkdir(parents=True, exist_ok=True)
        if not (work / ".git").is_dir():
            raise Halt("No se encuentra el repositorio gestionado.")
        exclude(work)
        errors = doc.get("errors") or []
        review = not errors and doc.get("review") in ("pending", "passed")
        agent = doc["agent"]
        with self.mu:
            conf = self.conf.copy()
        session = doc.get("session") if errors or review else None
        if session:
            prompt = authoring.fix_prompt(errors) if errors else authoring.review_prompt(conf, doc)
            if doc.get("pending_extra"):
                prompt += "\n\nInstrucciones adicionales del usuario:\n" + doc["pending_extra"]
        else:
            prompt = authoring.authoring_prompt(
                p, conf, agents.LABEL[agent], survey=authoring.survey(work) if doc.get("kind") == "feature" else None,
                errors=errors, images=agent == "codex", review=review,
            )
        try:
            prompt = authoring.deliver(work, prompt)
        except (Fault, OSError) as e:
            raise Halt("No se puede entregar el encargo · " + str(e))
        if agent in agents.CLOUD:
            out = agents.run(agent, work, path, prompt, self.stopper(p), self.agent(p, agent), session, images=agent == "codex")
        else:
            running = self.busy[p["id"]]
            network = NETWORK if running["conf"].get("internet", True) else OFFLINE
            out = sandbox.invoke(
                work, path, running["conf"], prompt + "\n\n" + network + "\n" + receipt("DOCS"), "DOCS", self.stopper(p),
                self.agent(p, "docs"), self.agent(p, "cache"), session, False,
                self.meter, running["activity"],
            )
        if out["result"] != "STOP":
            errs, warns, m = authoring.problems(work, doc, conf)
            passed = (review and out["result"] == "OK") or (not review and doc.get("review") == "passed")
            out.update(errors=errs, warnings=warns, reviewed=review, passed=passed)
            if passed and not errs:
                out["head"] = checkpoint(work, DOCS_COMMIT + agents.LABEL[agent])
        return out

    def finish_docs(self, snapshot, out):
        with self._finishing(snapshot) as p:
            if p is None:
                return
            doc = p["doc"]
            busy = self.busy.get(p["id"]) or {}
            if busy.get("activity"):
                self._remember_rejection(p, busy)
                busy["activity"].add_totals(p["stats"])
            p["stats"]["active_ms"] += now() - busy.get("since", now())
            doc["tokens_in"] = doc.get("tokens_in", 0) + (out.get("tokens_in") or 0)
            doc["tokens_out"] = doc.get("tokens_out", 0) + (out.get("tokens_out") or 0)
            doc["session"] = out.get("session") or doc.get("session")
            doc["note"] = out.get("note", "")
            result = out["result"]
            if result == "OK":
                doc.pop("pending_extra", None)
            if out.get("passed"):
                doc["review"] = "passed"
            if "errors" in out:
                doc["errors"] = out["errors"][:60]
            first = "errors" in out and not out["errors"] and not out.get("reviewed") and not out.get("passed")
            if first:
                doc["review"] = "pending"
            if doc["status"] == "stopping":
                doc["status"] = "draft"
                if out.get("head"):
                    p["head"] = out["head"]
                record(p, "pause", "Documentación detenida")
            elif result == "STOP":
                if doc["status"] == "running":
                    doc["status"] = "queued"
                record(p, "rotate", "Documentación interrumpida. Se retomará la misma sesión.")
            elif result == "HALT":
                doc["status"] = "failed"
                record(p, "error", "Documentación detenida · " + out.get("note", ""))
            elif "errors" in out and not out["errors"] and out.get("passed"):
                p["head"] = out["head"]
                try:
                    self.import_docs(p)
                    doc.update(status="valid", errors=[], warnings=out["warnings"][:20], finished=now())
                except Fault as e:
                    doc.update(status="invalid", errors=[str(e)])
            elif first and result not in ("LIMIT", "RETRY"):
                doc.update(status="queued", retry=0)
                record(p, "queue", "Documentación completa. Falta el repaso de los huecos de decisión.")
            else:
                doc["attempts"] = doc.get("attempts", 0) + int(not first)
                reason = (doc["errors"] or [out.get("note") or "Sin resultado"])[0]
                if result == "LIMIT":
                    doc["attempts"] -= int(not first)
                    wait = quota_retry(out.get("reset"))
                    doc.update(status="queued", retry=wait)
                    record(p, "error", "Límite de uso de " + agents.LABEL.get(doc["agent"], "") + ". Se retomará a las "
                           + time.strftime("%H:%M", time.localtime(wait / 1000)) + " o antes si cambias de agente.")
                elif doc["attempts"] >= DOC_ATTEMPTS:
                    doc["status"] = "failed"
                    record(p, "error", f"La documentación no superó la validación tras {DOC_ATTEMPTS} intentos.")
                else:
                    doc["status"] = "invalid"
                    if result == "RETRY":
                        doc["retry"] = now() + min(600, 30 * 2 ** doc["attempts"]) * 1000
                    record(p, "error", (f"Validación: {len(doc['errors'])} problemas. Se pide corregirlos · " if doc["errors"]
                                        else "La sesión no terminó y se repetirá · ") + reason)

    def assist(self, p):
        a = p["assist"]
        t = next(x for x in p["tasks"] if x["id"] == a["task"])
        work = self.path(p)
        if git(work, "rev-parse", "HEAD") != p["head"] or git(work, "status", "--porcelain"):
            raise Halt("El repositorio cambió antes del escalado. Revisa los cambios.")
        path = self.data / "runs" / p["id"] / p["log"]
        path.parent.mkdir(parents=True, exist_ok=True)
        before = notes(work, t["id"], 6000)
        prompt = agents.escalation_prompt(p, t, before, a.get("note", ""))
        out = agents.run(a["agent"], work, path, prompt, self.stopper(p), self.agent(p, a["agent"]))
        if out["result"] == "OK":
            guide = supervisor_guide(notes(work, t["id"], 6000))
            out["guide"] = bool(guide) and guide != supervisor_guide(before)
            if p["mode"] == "spec":
                errors = spec.validate(work)[0]
                if errors:
                    raise Halt("El supervisor dejó una especificación no válida · " + errors[0])
            out["head"] = checkpoint(work, f"Custodia · {t['id']} · supervisor · {agents.LABEL[a['agent']]}")
        elif git(work, "status", "--porcelain"):
            raise Halt("El escalado se interrumpió con cambios pendientes. Revisa el repositorio.")
        return out

    def finish_assist(self, snapshot, out):
        with self._finishing(snapshot) as p:
            if p is None:
                return
            a = p["assist"]
            tid = a["task"]
            result = out["result"]
            note = stream.clean(out.get("note", ""), 200)
            if result == "OK" and out.get("head") and out["head"] != p["head"]:
                p["head"] = out["head"]
                if p["mode"] == "spec":
                    try:
                        self.import_spec(p, self.path(p))
                    except Fault as e:
                        result, note = "HALT", str(e)
            t = next((x for x in p["tasks"] if x["id"] == tid), None)
            if t:
                t.update(retry=0, escalated=True)
            if result == "STOP":
                a["status"] = "stopped"
                record(p, "rotate", f"{tid} · Escalado interrumpido. Se continuará con el agente local.")
            elif result == "HALT":
                a["status"] = "blocked"
                if t:
                    t["status"] = "blocked"
                record(p, "error", f"{tid} · Escalado detenido. Requiere revisión · {note}")
            elif result == "OK" and out.get("guide"):
                a["status"] = "done"
                record(p, "rotate", f"{tid} · Guía del supervisor lista · {note}")
            else:
                if result == "LIMIT":
                    a["status"] = "limit"
                    retry = quota_retry(out.get("reset"))
                    reason = "Cuota del supervisor agotada"
                else:
                    a["status"] = "failed"
                    retry = now() + ROUNDS[0] * 1000
                    reason = "Sin guía nueva" if result == "OK" else "Fallo técnico del supervisor"
                if t:
                    t["retry"] = retry
                at = datetime.datetime.fromtimestamp(retry / 1000).strftime("%d/%m %H:%M")
                record(p, "error", f"{tid} · {reason}. Reintento local a partir del {at} · {note}")
            self.settle(p)

    # Bucles
    def monitor(self):
        last = time.monotonic()
        while not self.stop.is_set():
            try:
                self.watch_settings()
                if time.monotonic() >= self.next_health:
                    conf = self.conf
                    status = health(conf)
                    with self.mu:
                        if self.conf == conf:
                            self.engine = status
                            self.offline = 0 if status["ok"] else min(self.offline + 1, 6)
                            self.next_health = time.monotonic() + (12 if status["ok"] else min(120, 3 * 2**self.offline))
                            if status["ok"]:
                                self.wake.set()
                self.meter.sample()
                with self.mu:
                    dt = round((time.monotonic() - last) * 1000)
                    last = time.monotonic()
                    for p in self.items:
                        if p["status"] == "queued" and p["id"] not in self.busy:
                            p["stats"]["wait_ms"] += dt
                    if time.monotonic() - self.saved > 60:
                        self.persist()
                    external = any(legacy.running(x) for x in legacy.find(self.root))
                    self.wait = (
                        "El supervisor externo tiene prioridad"
                        if external
                        else ""
                        if self.engine["ok"]
                        else self.engine["detail"]
                    )
            except Exception as e:
                self.wait = "Supervisión en espera · " + stream.clean(e, 150)
                traceback.print_exc()
            self.stop.wait(1 if self.busy else 3)

    def watch_settings(self):
        if self.fixed or not self.watcher.changed():
            return
        prior = self.conf
        fresh = settings()
        with self.mu:
            if self.conf is prior and fresh != prior and not any(b["lane"] == "local" for b in self.busy.values()):
                self._apply_model(fresh)
                self.discovery += 1
                self.meter.target(fresh["endpoint"], fresh["model"])
                self.next_health = 0

    def cycle(self, lane="local", index=0):
        if lane == "local" and index >= self.conf.get("parallel", 1):
            return False
        external = legacy.find(self.root) if lane == "local" else []
        if any(legacy.running(x) for x in external):
            return False
        with ExitStack() as locks:
            for path in external:
                locks.enter_context(lock(path / ".watch/lock", False))
            job = self.claim(lane)
            if not job:
                return False
            kind, p = job
            run = dict(build=self.execute, docs=self.document, assist=self.assist)[kind]
            done = dict(build=self.finish, docs=self.finish_docs, assist=self.finish_assist)[kind]
            try:
                out = run(p)
            except sandbox.Stop:
                out = dict(result="STOP")
            except Halt as e:
                out = dict(result="HALT", note=str(e))
            except Exception as e:
                traceback.print_exc()
                out = dict(result="RETRY", note=stream.clean(e))
            # Si Custodia se está deteniendo, el agente pudo recibir la señal antes: es una interrupción, no un fallo.
            if out.get("result") in ("RETRY", "SILENT") and self.stopper(p).wait(2):
                out.update(result="STOP", note="Sesión interrumpida")
            done(p, out)
            self.wake.set()
            return True

    def loop(self, lane="local", index=0):
        while not self.stop.is_set():
            try:
                worked = self.cycle(lane, index)
            except Exception as e:
                self.wait = "Ejecución en espera · " + stream.clean(e, 150)
                traceback.print_exc()
                worked = False
            if not worked:
                self.wake.wait(2)
                self.wake.clear()
