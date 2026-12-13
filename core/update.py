"""Actualización local de Custodia desde main. Solo se invoca desde la terminal."""

import http.client
import json
import os
import re
import subprocess
import time
from pathlib import Path

from .common import BASE, DATA, Fault, Occupied, lock

REMOTE = re.compile(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)Zanwel/custodia(?:\.git)?/?", re.I)
MAIN = "refs/remotes/origin/main"


def _git(*args):
    # La orden puede llegar por el enlace de ~/.local/bin desde otro repositorio.
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY"):
        env.pop(key, None)
    try:
        result = subprocess.run(
            ["git", "-c", "core.hooksPath=/dev/null", *args], cwd=BASE, env=env,
            capture_output=True, timeout=120, text=True, errors="replace",
        )
    except subprocess.TimeoutExpired as exc:
        raise Fault("Git superó el tiempo de espera. Comprueba el estado de la instalación.") from exc
    if result.returncode:
        # Los errores del transporte pueden incluir credenciales o URL privadas.
        if args[0] == "fetch":
            raise Fault("No se pudo descargar main de GitHub. Comprueba la conexión y el acceso de Git a origin.")
        if args[0] == "merge":
            raise Fault("Git no pudo aplicar el avance directo. Revisa git status en la carpeta de Custodia.")
        raise Fault(f"No se pudo ejecutar git {args[0]} en la instalación de Custodia.")
    return result.stdout.strip()


def _head():
    if not (BASE / ".git").exists() or Path(_git("rev-parse", "--show-toplevel")) != BASE:
        raise Fault("Para actualizar necesitas un clon Git de Custodia.")
    if _git("rev-parse", "--abbrev-ref", "HEAD") != "main":
        raise Fault("La instalación debe estar en la rama main para actualizar.")
    return _git("rev-parse", "--verify", "HEAD")


def ping(port):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
    try:
        conn.request("GET", "/api/ping")
        data = json.loads(conn.getresponse().read(2048))
        if isinstance(data, dict) and data.get("app") == "custodia":
            return data
    except (OSError, ValueError, http.client.HTTPException):
        pass
    finally:
        conn.close()
    return None


def _service(port, unit):
    """Solo reiniciar el proceso del panel que pertenece a esta instalación."""
    panel = ping(port)
    if not panel:
        path = DATA / "server.lock"
        if path.is_file():
            try:
                with lock(path, False):
                    pass
            except Occupied as exc:
                raise Fault("Custodia está en uso. Comprueba --port o detén el panel antes de actualizar.") from exc
        return False
    if not panel.get("update_lock"):
        raise Fault("Detén el panel de la versión anterior antes de actualizar.")
    try:
        result = subprocess.run(
            ["systemctl", "--user", "show", unit, "--property=MainPID,WorkingDirectory"],
            capture_output=True, text=True, timeout=5,
        )
        props = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
        if (result.returncode == 0 and props.get("WorkingDirectory") == str(BASE)
                and props.get("MainPID") == str(panel.get("pid")) and panel.get("pid")):
            return True
    except (OSError, subprocess.TimeoutExpired):
        pass
    raise Fault("El panel no corresponde al servicio de esta instalación. Si usas custodia serve, ciérralo con Ctrl+C.")


def _restart(port, unit):
    try:
        subprocess.run(["systemctl", "--user", "try-restart", unit], check=True, timeout=70)
    except (OSError, subprocess.SubprocessError) as exc:
        raise Fault("Código actualizado, pero falló el reinicio. Consulta systemctl --user status " + unit) from exc
    for _ in range(40):
        if ping(port):
            print(f"Panel actualizado en http://127.0.0.1:{port}")
            return
        time.sleep(0.2)
    raise Fault("Código actualizado, pero el panel no responde. Consulta journalctl --user -u " + unit)


def _apply(before, target, port, unit):
    if _head() != before or _git("status", "--porcelain", "--untracked-files=normal"):
        raise Fault("Hay cambios locales en Custodia. Revisa git status y guárdalos antes de actualizar.")
    git_dir = Path(_git("rev-parse", "--absolute-git-dir"))
    pending = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply", "sequencer")
    if any((git_dir / name).exists() for name in pending):
        raise Fault("Hay una operación de Git en curso. Termínala antes de actualizar.")
    protected = [".local", ".private"]
    if DATA.is_relative_to(BASE):
        protected.append(DATA.relative_to(BASE).as_posix())
    if _git("ls-tree", "-z", target, "--", *protected):
        raise Fault("La actualización afecta a datos privados de la instalación. Revisa el cambio manualmente.")
    restart = _service(port, unit)
    _git("merge", "--ff-only", "--no-autostash", "--no-overwrite-ignore", target)
    print(f"Custodia actualizada en main · {before[:10]} → {target[:10]}")
    if restart:
        _restart(port, unit)


def update(port, unit, *, check_only=False):
    before = _head()
    if not REMOTE.fullmatch(_git("remote", "get-url", "origin")):
        raise Fault("El remoto origin debe apuntar a github.com/Zanwel/custodia. Revisa git remote -v.")
    _git("fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head", "--refmap=",
         "origin", f"refs/heads/main:{MAIN}")
    target = _git("rev-parse", "--verify", MAIN)
    if before == target:
        print(f"Custodia ya está al día · main {before[:10]}")
        return
    ahead, behind = map(int, _git("rev-list", "--left-right", "--count", before + "..." + target).split())
    if ahead and behind:
        raise Fault(f"main y origin/main han divergido ({ahead} locales, {behind} remotos). Revisa el historial de Git.")
    if ahead:
        label = "commit local" if ahead == 1 else "commits locales"
        print(f"Custodia incluye la última versión de GitHub · main tiene {ahead} {label} sin publicar.")
        return
    if check_only:
        label = "commit" if behind == 1 else "commits"
        print(f"Actualización disponible · {before[:10]} → {target[:10]} · {behind} {label}. Ejecuta custodia update.")
        return
    # La descarga ya terminó. El bloqueo impide iniciar turnos hasta que el servicio esté listo.
    try:
        with lock(BASE / "core", False):
            _apply(before, target, port, unit)
    except Occupied as exc:
        raise Fault("Hay una sesión u otra actualización activa. Espera al cierre y vuelve a intentarlo.") from exc
