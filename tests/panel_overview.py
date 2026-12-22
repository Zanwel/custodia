"""Recorrido opcional de las vistas del panel en Chromium. Requiere Playwright para Node. Sin agentes ni motor real."""

import subprocess
import tempfile
import threading
from pathlib import Path

from test_core import sample

from core.common import DEFAULT
from core.httpd import LocalServer
from core.office import Office


class Stage(Office):
    """El navegador prepara cada situación con la acción «simular», que solo existe en esta prueba."""

    def change(self, data):
        if data["action"] != "simular":
            return super().change(data)
        with self.mu:
            return getattr(self, "set_" + data.pop("caso"))(**{k: v for k, v in data.items() if k != "action"})

    def set_agent(self, name, installed, session):
        self.deps[name] = installed
        self.clouds[name] = installed and session


def check(width, language):
    with tempfile.TemporaryDirectory() as name:
        root = Path(name) / "proyectos"
        root.mkdir()
        office = Stage(root, root / ".state", dict(DEFAULT))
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
