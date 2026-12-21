"""Recorrido opcional de Chromium. Requiere Playwright para Node. Sin agentes ni motor real."""

import json
import subprocess
import tempfile
import threading
from pathlib import Path

from test_core import sample

from core.common import DEFAULT
from core.httpd import LocalServer
from core.office import PRODUCTIVITY_PHASES, PRODUCTIVITY_ROW, PRODUCTIVITY_TOTALS, Office
from core.reasoning import EFFORT_FIELDS

EFFORT_ROW = dict.fromkeys(EFFORT_FIELDS, 0)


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


def productivity_projects(office):
    def row(**values):
        return dict(dict.fromkeys(PRODUCTIVITY_ROW, 0), **values)

    def project(name, **values):
        totals = dict(dict.fromkeys(PRODUCTIVITY_TOTALS, 0), since_ms=1_798_000_000_000)
        p = office.blank({}, name, office.root / name, "plan")
        p["head"] = ""
        p["stats"]["productivity"] = dict(totals, **{phase: row() for phase in PRODUCTIVITY_PHASES})
        p["stats"]["productivity"].update(values)
        office.items.append(p)
        return p["id"]

    timings = project("Tiempos", QA=row(turns=1, active_ms=100000, copy_ms=10000, agent_ms=60000, check_ms=15000,
                                       retry_ms=5000, other_ms=10000, attempts=2, tools=3, requests=1,
                                       known_in=1, known_out=1, input=50, output=25,
                                       split_turns=1, wait_first_ms=12000, generation_ms=33000, outside_ms=15000))
    costs = project("Costes", approved=2, weight=6, eligible_first=2, first=1, fixes=2, dirty_out=30,
                    DEV=row(turns=2, active_ms=3000000, other_ms=3000000, requests=2,
                            known_in=2, known_out=2, input=1500, output=300),
                    FIX=row(turns=2, active_ms=1200000, other_ms=1200000, requests=2,
                            known_in=2, known_out=2, input=700, output=200),
                    QA=row(turns=4, active_ms=1200000, other_ms=1200000, requests=4,
                           known_in=4, known_out=4, input=800, output=100))
    coverage = [
        project("Cobertura-" + str(int(dev_known)),
                DEV=row(turns=1, active_ms=1000, other_ms=1000, requests=1,
                        known_in=1, known_out=int(dev_known), output=20 if dev_known else 0),
                QA=row(turns=1, active_ms=1000, other_ms=1000, requests=1,
                       known_in=0, known_out=int(not dev_known), output=0 if dev_known else 20))
        for dev_known in (True, False)
    ]
    # Un mapa corrupto se omite y el detalle muestra la ausencia de mediciones.
    next(p for p in office.items if p["id"] == costs)["stats"]["adaptive_effort"] = dict(low=dict(EFFORT_ROW))
    return [timings, costs, *coverage]


def effort_project(office):
    """Medición completa, parcial, sin peticiones con tiempo cero y sin tokens medidos."""
    p = office.blank({}, "Niveles", office.root / "Niveles", "watch")
    p["head"] = ""
    p["stats"]["adaptive_effort"] = dict(
        low=dict(EFFORT_ROW, turns=2, active_ms=1800000, generated=1500, requests=3, measured=3, approved=1),
        high=dict(EFFORT_ROW, turns=1, active_ms=600000, generated=40, requests=4, measured=1, rejections=1),
        xhigh=dict(EFFORT_ROW, turns=1),
        auto=dict(EFFORT_ROW, turns=1, active_ms=1000, requests=2),
    )
    office.items.append(p)
    return p["id"]


def check(width, language):
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        conf = dict(DEFAULT, internet=False, reasoning_effort="off", reasoning_levels=["off", "low", "high", "xhigh"])
        office = PanelOffice(root, root / ".state", conf)
        office.models = [
            dict(model="local/" + level, endpoint=conf["endpoint"], reasoning_levels=[level], source="Demo")
            for level in ("low", "high")
        ]
        demo = sample("Demo")
        weight = {320: 1, 360: 3, 390: 5, 1280: 8}[width]
        demo["tasks"][0]["weight"] = weight
        pid = office.change(demo)
        office.change(dict(action="resume", id=pid))
        projects = productivity_projects(office) if width in (360, 1280) else []
        projects.append(effort_project(office))
        trace = office.busy[pid]["activity"].reasoning
        for count in (20, 0, None, 100, 6280):
            trace.event(dict(type="step_finish", reason="stop", reasoning=count))
        trace.close_request(123, False, False)
        with LocalServer(office, 0) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                subprocess.run([
                    "node", str(Path(__file__).with_suffix(".cjs")), f"http://127.0.0.1:{server.server_port}",
                    str(width), language, pid, json.dumps(projects),
                ], check=True, timeout=60)
                assert office.conf["reasoning_policy"] == "configured"
                assert office.conf["reasoning_effort"] == "high"
                assert office.busy[pid]["decision"]["effort"] == ("low" if weight < 3 else "high" if weight < 5 else "xhigh")
            finally:
                server.shutdown()
                if pid in office.busy:
                    office.finish(office.running, dict(result="STOP"))


if __name__ == "__main__":
    for language in ("es", "en"):
        for width in (320, 360, 390, 1280):
            check(width, language)
            print(language, width, "OK", flush=True)
