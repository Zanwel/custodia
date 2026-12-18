"""Escenario de aceptación con dos proyectos temporales, el planificador real y QA en rojo."""

import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from live_engine import Unavailable, available, reservation

from core.common import DATA, git, now, save, settings
from core.office import Office, checkpoint
from core.stream import last


class LiveOffice(Office):
    """Comunica al bucle principal el cierre preventivo del único carril local."""

    unavailable = None

    def claim(self, lane):
        if lane == "local":
            with self.mu:
                if self.stop.is_set() or not any(p["status"] == "queued" for p in self.items):
                    return None
            try:
                status = available(self.conf)
            except Unavailable as exc:
                self.unavailable = exc
                self.stop.set()
                return None
            with self.mu:
                self.engine = status
        return super().claim(lane)


def main():
    conf = dict(settings(), internet=False, parallel=1, escalate="")
    with reservation(), tempfile.TemporaryDirectory(prefix="custodia-queue-") as name:
        available(conf)
        folder = Path(name)
        o = LiveOffice(folder, folder / ".state", conf)
        first = o.change(
            dict(
                action="create",
                name="Intervalos",
                folder="uno",
                goal="Una función Python con unittest, sin dependencias.",
                tasks=[
                    dict(
                        title="Revisar y corregir limitar(x, bajo, alto) en limites.py",
                        accept="Limitar un entero al intervalo cerrado [bajo,alto]. Lanzar ValueError si bajo > alto. Incluir tests unittest en test_limites.py. Si eres revisor, devuelve FAIL si el producto tiene defectos sin editarlo, no intentes repararlo en QA.",
                    )
                ],
                check="""python3 -m unittest discover -v
python3 - <<'PYTEST'
from limites import limitar
for i in range(-10,10): assert limitar(i,-2,4)==min(4,max(-2,i))
try: limitar(2,7,0)
except ValueError: pass
else: raise AssertionError('intervalo invertido aceptado')
PYTEST
test -s test_limites.py""",
            )
        )
        # Se siembra un defecto en un proyecto de prueba ya entregado a QA.
        (folder / "uno/limites.py").write_text("def limitar(x,bajo,alto):\n    return min(x,alto)\n")
        p = o.items[0]
        p["head"] = checkpoint(folder / "uno", "Caso negativo para revisión")
        p["tasks"][0]["phase"] = "QA"
        second = o.change(
            dict(
                action="create",
                name="Serie",
                folder="dos",
                goal="Módulo Node sin paquetes externos.",
                tasks=[
                    dict(
                        title="Implementar suma en serie.cjs y prueba en test.cjs",
                        accept="Exportar suma mediante module.exports = {suma}. Aceptar arrays de enteros positivos o negativos. Devolver cero para array vacío. Prueba local con node:assert.",
                    )
                ],
                check="""node test.cjs
node -e 'const {suma}=require("./serie.cjs"); const a=require("node:assert/strict"); a.equal(suma([]),0); a.equal(suma([-10,2,7]),-1)'""",
            )
        )
        for pid in (first, second):
            o.change(dict(action="resume", id=pid))
        o.start()
        report = []
        try:
            end = time.monotonic() + 720
            seen = 0
            while time.monotonic() < end:
                if o.unavailable:
                    raise o.unavailable
                projects = o.snapshot()["projects"]
                events = sorted(
                    [dict(e, project=p["name"]) for p in projects for e in p["events"]],
                    key=lambda e: e["at"],
                )
                for e in events[seen:]:
                    print(e["project"], e["kind"], e["text"][:108], flush=True)
                seen = len(events)
                if all(p["status"] == "done" for p in projects) or any(
                    p["status"] == "blocked" for p in projects
                ):
                    break
                time.sleep(0.5)
        finally:
            o.close()
        for path in sorted((folder / ".state/runs").glob("*/*.jsonl"), key=lambda p: p.name):
            feed = last(path)
            report.append(
                dict(
                    phase=path.stem.split("-")[-1],
                    id=feed["session"],
                    project="uno" if path.parent.name == first else "dos",
                )
            )
        assert {p["status"] for p in o.items} == {"done"}
        assert report[0]["project"] == "uno" and report[0]["phase"] == "QA"
        # Los reintentos de una fase pueden continuar su sesión. QA y desarrollo nunca la comparten.
        owners = {}
        for item in report:
            owner = (item["project"], item["phase"])
            assert item["id"] and owners.setdefault(item["id"], owner) == owner
        for project, expected in (("uno", ["QA", "FIX", "QA"]), ("dos", ["DEV", "QA"])):
            phases = []
            for item in report:
                if item["project"] == project and phases[-1:] != [item["phase"]]:
                    phases.append(item["phase"])
            assert phases[:len(expected)] == expected and phases[-1] == "QA", phases
        assert all(git(folder / d, "status", "--porcelain") == "" for d in ["uno", "dos"])
        print("OK · cola real", report, flush=True)
        save(DATA / "live-queue.json", dict(at=now(), model=conf["model"], sessions=report))


if __name__ == "__main__":
    try:
        main()
    except Unavailable as exc:
        sys.exit(str(exc))
