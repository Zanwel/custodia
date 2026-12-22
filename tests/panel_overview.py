"""Recorrido opcional de las vistas del panel en Chromium. Requiere Playwright para Node. Sin agentes ni motor real."""

import subprocess
import tempfile
import threading
from pathlib import Path

from test_core import sample

from core.common import DEFAULT, now
from core.httpd import LocalServer
from core.office import Office, blank_task


class Stage(Office):
    """El navegador prepara cada situación con la acción «simular», que solo existe en esta prueba."""

    def change(self, data):
        if data["action"] != "simular":
            return super().change(data)
        with self.mu:
            return getattr(self, "set_" + data["caso"])(**{k: v for k, v in data.items() if k not in ("action", "caso")})

    def set_agent(self, name, installed, session):
        self.deps[name] = installed
        self.clouds[name] = installed and session

    extra = ()

    def snapshot(self):
        data = super().snapshot()
        data["projects"] += self.extra
        return data

    def set_engine(self, ok):
        self.engine = dict(ok=ok, detail="Sin respuesta")

    def set_project(self, name, doc=None, tasks=None, begun=None, sessions=0, **changes):
        """Deja un proyecto en el estado indicado. Las tareas se dan como lista de estados."""
        p = next((x for x in self.items if x["name"] == name), None)
        if p is None:
            p = self.blank({}, name, self.root / f"p{len(self.items)}", "plan")
            p["head"] = ""
            self.items.append(p)
        p.pop("begun", None)
        if begun is not None:
            p["begun"] = begun
        p["stats"]["sessions"] = sessions
        if tasks is not None:
            p["tasks"] = [blank_task(f"T{i:03}", f"Tarea {i} de <b>{name}</b>", "Listo", status=s, phase="DEV")
                          for i, s in enumerate(tasks, 1)]
        if doc is not None:
            p["doc"] = dict(p.get("doc") or {}, agent="claude", errors=[], **doc)
        p.update(dict(status="paused", stage="build", updated=now()), **changes)
        return p["id"]

    def item(self, pid):
        return next(p for p in self.items if p["id"] == pid)

    def set_plan(self, name, stones, done):
        """Un plan de 225 tareas: las aprobadas, una en curso, una bloqueada, las pendientes y la auditoría."""
        pid = self.set_project(name, status="running", tasks=["done"] * done + ["running", "blocked"] + ["pending"] * (223 - done),
                               doc=dict(status="valid", kind="feature", prompt="Petición", assumptions="Un supuesto"))
        p = self.item(pid)
        p["tasks"][-1]["audit"] = True
        p["active"] = p["tasks"][done]["id"]
        p["milestones"] = [dict(id="M1", title="Base"), dict(id="M2", title="Resto")] if stones else []
        if stones:
            for i, x in enumerate(p["tasks"][:200]):
                x["milestone"] = "M1" if i < 120 else "M2"

    def set_models(self, levels):
        self.conf["reasoning_levels"] = ["low"] if levels else []
        self.models = [dict(model="local/otro", endpoint=self.conf["endpoint"], reasoning_levels=levels, source="Demo")] if levels else []

    def set_measures(self, name, inference):
        self.item(self.set_project(name, tasks=["pending"], sessions=3))["stats"].update(
            active_ms=9_400_000, tokens_in=8_400_000, tokens_out=512_000, inference=inference)

    def set_events(self, name, events, keep=False):
        old = {e["text"]: e["at"] for x in self.items if x["name"] == name and keep for e in x["events"]}
        self.item(self.set_project(name, tasks=["pending"]))["events"] = [
            dict(kind=kind, text=text, at=old.get(text) or now() - 86_400_000 * days) for kind, text, days in events]

    def set_external(self, status, task="pending"):
        self.extra = [dict(id="ext-fuera", name="Fuera", path="fuera", external=True, status=status, head="", active=None,
                           events=[], goal="", created=0, updated=0,
                           tasks=[dict(id="T1", title="Una", accept="", phase="DEV", status=task, note="")])]

    def set_remove(self, name):
        self.items = [p for p in self.items if p["name"] != name]
        self.extra = ()

    def set_speed(self, live=None, **engine):
        """Fija la respuesta de telemetría. Las velocidades se miden en tests/test_speed.py."""
        base = dict(target="8000 local/prueba", source="metrics", flight=0, streaming=False, peak={}, avg={}, tokens={}, busy_s={}, history=[])
        self.fake = {**base, **engine} if engine else None
        self.busy.clear()
        if live:
            p = next(x for x in self.items if x["name"] == live["name"])
            self.busy[p["id"]] = dict(lane="local", kind="task", task="T001", phase="DEV", since=1, activity=None, stop=threading.Event())
            self.fake["live"] = [dict(project=p["id"], name=p["name"], lane="local", kind="task", task="T001", phase="DEV", since=1,
                                       state="generando", speed=live["speed"], tokens_in=0, tokens_out=0, requests=0)]

    fake = None

    def telemetry(self):
        return {"live": [], **self.fake} if self.fake else super().telemetry()


def check(width, language):
    with tempfile.TemporaryDirectory() as name:
        root = Path(name) / "proyectos"
        root.mkdir()
        office = Stage(root, root / ".state", dict(DEFAULT))
        office.deps["opencode"] = True
        office.engine = dict(ok=True, detail="Conectado")
        office.change(sample("Manual"))
        with LocalServer(office, 0) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                subprocess.run(["node", str(Path(__file__).with_suffix(".cjs")), f"http://127.0.0.1:{server.server_port}",
                                str(width), language], check=True, timeout=120)
            finally:
                server.shutdown()


if __name__ == "__main__":
    for language in ("es", "en"):
        for width in (320, 360, 390, 1280):
            check(width, language)
            print(language, width, "OK", flush=True)
