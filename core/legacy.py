"""Compatibilidad con la generación anterior del supervisor en .watch.

Custodia solo lee su estado. Puede lanzar el supervisor propio del repositorio
mediante su arranque documentado y detenerlo con SIGTERM, que conserva su estado.
"""

import datetime
import functools
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from .common import Fault, git, lock, read
from .stream import clean, tail

RUNNER = "supervision/runner.py"


def find(root):
    if not root.is_dir():
        return []
    return sorted(
        p
        for p in root.iterdir()
        if not p.is_symlink()
        and (p / ".watch").is_dir()
        and not (p / ".watch").is_symlink()
        and (p / ".watch/state.json").is_file()
        and (p / ".watch/lock").is_file()
        and (p / "supervision/runner.py").is_file()
    )


def running(root):
    try:
        with lock(root / ".watch/lock", False):
            return False
    except (Fault, OSError):
        return True


def owns(root, pid):
    """El proceso ejecuta el supervisor de este repositorio y no otro programa."""
    proc = Path("/proc", str(pid))
    try:
        args = (proc / "cmdline").read_bytes().split(b"\0")
        cwd = Path(os.readlink(proc / "cwd"))
    except OSError:
        return False
    target = (root / RUNNER).resolve()
    for raw in args[1:4]:
        try:
            arg = Path(os.fsdecode(raw))
        except ValueError:
            continue
        if raw and (arg if arg.is_absolute() else cwd / arg).resolve() == target:
            return True
    return False


def holder(root):
    """PID del supervisor que mantiene .watch/lock, leído sin tomar el bloqueo."""
    try:
        st = (root / ".watch/lock").stat()
        rows = Path("/proc/locks").read_text().splitlines()
    except OSError:
        return None
    key = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}"
    for row in rows:
        f = row.split()
        # Las esperas aparecen con «->» y desplazan los campos: se ignoran.
        if len(f) >= 6 and f[1] == "FLOCK" and f[5] == key and f[4].isdecimal():
            pid = int(f[4])
            if pid != os.getpid() and owns(root, pid):
                return pid
    return None


def service(pid):
    """Unidad de systemd del usuario cuyo proceso principal es pid, si existe."""
    try:
        rows = Path("/proc", str(pid), "cgroup").read_text().splitlines()
    except OSError:
        return None
    name = next((r[3:] for r in rows if r.startswith("0::")), "").rsplit("/", 1)[-1]
    if not re.fullmatch(r"[\w@.:-]+\.service", name) or not shutil.which("systemctl"):
        return None
    cp = subprocess.run(
        ["systemctl", "--user", "show", "-p", "MainPID", "--value", name],
        capture_output=True,
        text=True,
        timeout=10,
    )
    return name if cp.returncode == 0 and cp.stdout.strip() == str(pid) else None


def launch(root, wait=12):
    if running(root):
        raise Fault("El supervisor ya está en marcha o el bloqueo está reservado.")
    if git(root, "status", "--porcelain", "--untracked-files=all", "--", "supervision"):
        raise Fault("supervision/ tiene cambios sin confirmar. Revísalos antes de lanzar.")
    missing = [x for x in ("systemd-run", "opencode", "node") if not shutil.which(x)]
    if missing:
        raise Fault("No se encuentra " + ", ".join(missing) + " en PATH.")
    keep = ("PATH", "HOME", "LANG", "USER", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS")
    cp = subprocess.run(
        # Arranque documentado del repositorio: crea su propia unidad transitoria.
        [sys.executable, "-I", str(root / RUNNER), "--background"],
        cwd=root,
        env={k: os.environ[k] for k in keep if k in os.environ},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if cp.returncode:
        raise Fault("No se pudo lanzar el supervisor · " + clean(cp.stderr or cp.stdout, 240))
    end = time.monotonic() + wait
    while time.monotonic() < end:
        pid = holder(root)
        if pid:
            return pid
        time.sleep(0.2)
    raise Fault("El supervisor terminó al arrancar. Consulta Actividad y journalctl --user -n 40.")


def halt(root, wait=20):
    pid = holder(root)
    if not pid:
        raise Fault(
            "El bloqueo pertenece a otro proceso. Custodia solo detiene " + RUNNER + "."
            if running(root)
            else "El supervisor no está en marcha."
        )
    unit = service(pid)
    if unit:
        subprocess.run(
            ["systemctl", "--user", "stop", "--no-block", unit], check=True, capture_output=True, timeout=15
        )
    else:
        os.kill(pid, signal.SIGTERM)
    end = time.monotonic() + wait
    while time.monotonic() < end:
        if holder(root) != pid:
            return "stopped"
        time.sleep(0.25)
    return "stopping"


@functools.lru_cache(maxsize=20)
def catalog(root, signature):
    jobs = []
    for f in sorted(root.glob("specs/*/tasks.md")):
        if f.is_symlink() or f.parent.is_symlink():
            continue
        for line in f.read_text().splitlines():
            if not line.startswith("| T"):
                continue
            bits = [v.strip() for v in line.strip("|").split("|")]
            if len(bits) < 4:
                continue
            jobs.append((bits[0], bits[3].split(" · ")[-1], bits[-1]))
        jobs.append(
            (
                "Q" + f.parent.name[:3],
                "Revisión independiente · " + f.parent.name[4:].replace("-", " "),
                "QA",
            )
        )
    return jobs


def logs(root):
    events = []
    folder = None
    for raw in tail(root / ".watch/events.log", 32000):
        try:
            stamp, text = raw.decode().split(" ", 1)
            t = int(datetime.datetime.fromisoformat(stamp).timestamp() * 1000)
        except (ValueError, UnicodeError):
            continue
        match = re.fullmatch(r"(\d+)-(T[0-9.]+|Q\d+)-(DEV|FIX|QA)", text)
        if match:
            folder = text
            label = {"DEV": "Implementación", "FIX": "Corrección", "QA": "Revisión"}[match[3]]
            events.append(dict(at=t, kind="run", text=label + " · " + match[2]))
        elif "relevo" in text or "Rotación" in text:
            events.append(dict(at=t, kind="rotate", text="Cambio de sesión · " + text.split(" ")[0]))
        elif not re.match(r"^\d+ unidades", text):
            events.append(dict(at=t, kind="info", text=clean(text, 200)))
    return events[-60:], folder


def current(root):
    items, folder = logs(root)
    if not folder:
        return None
    d = root / ".watch" / folder
    return None if d.is_symlink() else d / "cli.jsonl"


def snapshot(root, reserved=False):
    file = root / ".watch/state.json"
    if file.is_symlink():
        raise Fault("Estado no válido")
    data = read(file)
    active = data.get("active")
    done = data.get("done", {})
    issues = data.get("blocked", {})
    signature = tuple((f.name, f.stat().st_mtime_ns) for f in sorted(root.glob("specs/*/tasks.md")))
    work = catalog(root, signature)
    busy = not reserved and running(root)
    jobs = [
        dict(
            id=k,
            title=t,
            accept=proof,
            phase="QA" if k.startswith("Q") else "DEV",
            status="done"
            if k in done
            else "blocked"
            if k in issues
            else "running"
            if k == active and busy
            else "pending",
            note=clean(done.get(k) or issues.get(k) or "", 500),
        )
        for k, t, proof in work
    ]
    trace, _ = logs(root)
    name = root.name
    agents = root / "AGENTS.md"
    if agents.is_file() and not agents.is_symlink():
        with agents.open() as f:
            first = f.readline(130).strip("# \n").split(" · ")[0]
        if first:
            name = first.title()
    status = (
        "running" if busy else "done" if len(done) == len(jobs) > 0 else "blocked" if issues else "paused"
    )
    return dict(
        id="ext-" + root.name,
        name=name,
        path=root.name,
        external=True,
        status=status,
        tasks=jobs,
        head=data.get("head", ""),
        active=active,
        events=trace,
        goal="Supervisor independiente · seguimiento de solo lectura",
        created=trace[0]["at"] if trace else 0,
        updated=trace[-1]["at"] if trace else 0,
    )
