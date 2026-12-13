"""Recorrido opcional de Chromium. Requiere Playwright para Node. Sin agentes ni motor real."""

import subprocess
import tempfile
import threading
from pathlib import Path

from test_core import sample

from core.common import DEFAULT
from core.httpd import LocalServer
from core.office import Office


class PanelOffice(Office):
    """Simula el relevo del trabajador local tras cada acción del navegador."""

    def change(self, data):
        result = super().change(data)
        if data["action"] == "resume":
            self.engine = dict(ok=True)
            _, self.running = self.claim("local")
        elif data["action"] == "pause":
            assert self.stopper(self.running).is_set()
            self.finish(self.running, dict(result="STOP"))
        return result


def check(width, language):
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        conf = dict(DEFAULT, internet=False, reasoning_effort="off", reasoning_levels=["off", "low", "high", "xhigh"])
        office = PanelOffice(root, root / ".state", conf)
        office.models = [
            dict(model="local/" + level, endpoint=conf["endpoint"], reasoning_levels=[level], source="Demo")
            for level in ("low", "high")
        ]
        pid = office.change(sample("Demo"))
        office.change(dict(action="resume", id=pid))
        trace = office.busy[pid]["activity"].reasoning
        for count in (20, 0, None, 100, 6280):
            trace.event(dict(type="step_finish", reason="stop", reasoning=count))
        trace.close_request(123, False, False)
        with LocalServer(office, 0) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                subprocess.run([
                    "node", str(Path(__file__).with_suffix(".cjs")), f"http://127.0.0.1:{server.server_port}",
                    str(width), language, pid,
                ], check=True, timeout=60)
                assert office.conf["reasoning_policy"] == "configured"
                assert office.conf["reasoning_effort"] == "high"
                assert office.busy[pid]["decision"]["effort"] == "low"
            finally:
                server.shutdown()
                if pid in office.busy:
                    office.finish(office.running, dict(result="STOP"))


if __name__ == "__main__":
    for language in ("es", "en"):
        for width in (320, 390, 1280):
            check(width, language)
            print(language, width, "OK", flush=True)
