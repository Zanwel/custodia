"""Recorrido opcional del asistente de alta y la ficha en Chromium. Requiere Playwright para Node. Agentes simulados."""

import json
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import patch

from test_core import repo, sample, section, write_authored, write_spec

from core import spec
from core.common import DEFAULT, git
from core.httpd import LocalServer
from core.office import Office

HOSTILE = "\n- <img src=x onerror=\"document.title='mal'\"> El tope es 99.\n"


def feature(work):
    """Añade un hito, un requisito y una tarea al plan que ya existe."""
    m = json.loads((work / spec.MANIFEST).read_text())
    m["requirements"].append(dict(id="RF-004", title="Tope", priority="must"))
    m["milestones"].append(dict(id="M2", title="Tope <b>"))
    m["tasks"].append(dict(id="T004", title="Tope", requirements=["RF-004"], decisions=["DEC-001"], milestone="M2", weight=2,
                           files=["tope.py"], accept=["Se detiene en 99."], check="test -s tope.py", depends=["T001"]))
    for name, text in ((spec.DOCS["requirements"], "\n### RF-004 · Tope\nSe detiene en 99.\n"),
                       (spec.DOCS["tasks"], "\n" + section("T004", "Tope")), (spec.DOCS["overview"], HOSTILE)):
        path = work / name
        path.write_text(path.read_text() + text)
    (work / spec.MANIFEST).write_text(json.dumps(m))


class Agents:
    """Primera sesión: escribe la documentación. Las demás esperan a que el navegador cree su archivo de paso."""

    def __init__(self, gate):
        self.gate = gate

    def wait(self, gate, stop):
        deadline = time.monotonic() + 90
        while not gate.exists() and not stop.is_set() and time.monotonic() < deadline:
            time.sleep(0.02)
        gate.unlink(missing_ok=True)

    def run(self, name, work, log, prompt, stop, home, session=None, images=False, **_):
        if "encontró estos problemas" in prompt:
            self.wait(self.gate.with_name("paso-manual"), stop)
            write_authored(work, tasks=[dict(id="T003", title="Resta", requirements=["RF-001", "RF-002"], accept=["Resta."])])
        elif session:
            self.wait(self.gate, stop)
        elif "AMPLIAR un producto" in prompt and (work / spec.MANIFEST).exists():
            feature(work)
        else:
            write_authored(work)
        return dict(result="STOP" if stop.is_set() else "OK", note="Listo", session="s-" + name, tokens_in=1000, tokens_out=200)


def folders(root):
    repo(root / "limpio", {"main.py": "print()\n", "test_main.py": "pass\n"})
    repo(root / "sucio", {"juego.gd": "extends Node\n"})
    (root / "sucio/nuevo.gd").write_text("extends Node\n")
    (root / "sin-git").mkdir()
    (root / "vacia").mkdir()
    (root / "sin-git/index.html").write_text("<p>\n")
    repo(root / "con-plan", {"main.py": "print()\n"})
    m = write_spec(root / "con-plan")
    m["tasks"][0]["milestone"] = "M1"
    (root / "con-plan" / spec.MANIFEST).write_text(json.dumps(m))
    repo(root / "notas", {"idea.md": "Un juego de cartas\n"})
    git(root / "con-plan", "add", "-A")
    git(root / "con-plan", "commit", "-qm", "plan")


def check(width, language):
    with tempfile.TemporaryDirectory() as name:
        root = Path(name) / "proyectos"
        root.mkdir()
        gate = Path(name) / "paso"
        folders(root)
        office = Office(root, root / ".state", dict(DEFAULT))
        office.clouds = dict(claude=True, codex=False)
        office.deps["opencode"] = True
        office.change(sample("Activo"))
        office.change(dict(action="resume", id=office.items[0]["id"]))
        manual = sample("Manual")
        manual["tasks"] = [dict(title="Suma <i>", accept="Suma dos números"), dict(title="Resta", accept="Resta dos números")]
        pid = office.change(manual)
        office.items[-1]["tasks"][0]["status"] = "done"
        done = threading.Event()

        def work():
            while not done.wait(0.05):
                office.cycle("cloud")

        with patch("core.office.agents.run", side_effect=Agents(gate).run), LocalServer(office, 0) as server:
            threads = [threading.Thread(target=f, daemon=True) for f in (server.serve_forever, work)]
            for t in threads:
                t.start()
            try:
                subprocess.run(["node", str(Path(__file__).with_suffix(".cjs")), f"http://127.0.0.1:{server.server_port}",
                                str(width), language, str(root), str(gate), pid], check=True, timeout=120)
            finally:
                done.set()
                threads[1].join(5)
                server.shutdown()
        by_name = {p["name"]: p for p in office.items}
        assert by_name["Contador"]["path"] == str(root / "contador")
        assert by_name["Contador"]["doc"]["kind"] == "feature" and "previous" not in by_name["Contador"]["doc"]
        assert [t["id"] for t in by_name["Contador"]["tasks"]] == ["T001", "T002", "T003", "T004", "AUDIT"]
        assert by_name["Manual"]["mode"] == "spec" and by_name["Manual"]["history"] == [dict(id="T001", title="Suma <i>")]
        assert by_name["sucio"]["doc"]["kind"] == "feature" and by_name["sucio"]["doc"]["status"] == "draft"
        assert git(root / "sucio", "status", "--porcelain") == ""
        assert (root / "sin-git/.git").is_dir()
        assert by_name["con-plan"]["mode"] == "spec" and not by_name["con-plan"].get("doc", {}).get("agent")
        assert by_name["Vigilado"]["mode"] == "watch" and by_name["Tareas"]["mode"] == "plan"


if __name__ == "__main__":
    for language in ("es", "en"):
        for width in (320, 360, 390, 1280):
            check(width, language)
            print(language, width, "OK", flush=True)
