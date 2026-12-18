"""Prueba optativa con Qwen real. No abre ni altera ningún proyecto del usuario."""

import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from live_engine import Unavailable, available, reservation
from live_evidence import Failure, count_cases, require_cases

from core.common import DATA, git, save, settings
from core.office import Office


def conclude(root, item, sessions, count=count_cases):
    """Comprobaciones finales. Devuelve los datos agregados del informe o lanza Failure."""
    assert item["status"] == "done", item["events"][-3:]
    assert sessions[-1]["phase"] == "QA"
    dev = {s["session"] for s in sessions if s["phase"] != "QA"}
    assert dev and dev.isdisjoint(s["session"] for s in sessions if s["phase"] == "QA")
    assert all(r["session"] for r in sessions) and sessions[0]["tools"] and sessions[-1]["tools"]
    assert git(root / "demo", "status", "--porcelain") == ""
    cases = require_cases(count(root / "demo"))
    assert git(root / "demo", "status", "--porcelain") == ""
    return dict(sessions=sessions, cases=cases)


def run(count=count_cases, guard=reservation, check=available, store=save):
    config = dict(settings(), internet=False, parallel=1, escalate="")
    with guard(), tempfile.TemporaryDirectory(prefix="custodia-live-") as name:
        check(config)
        root = Path(name)
        print("Prueba real", config["model"], flush=True)
        proof = """python3 -m unittest discover -v
python3 - <<'CHECK'
from resumen import contar
assert contar("Luz, luz. Mar! MAR; Sol") == [('luz',2),('mar',2),('sol',1)]
assert contar("¡ÁRBOL! azul Azul árbol") == [('azul',2),('árbol',2)]
assert contar("123  !") == []
assert contar("hola²MUNDO Ⅳ") == [('hola',1),('mundo',1)]
assert contar("Z z.café CAFÉ") == [('café',2),('z',2)]
CHECK
test -s test_resumen.py
test -s resumen.py"""
        office = Office(root, root / ".data", config)
        pid = office.change(
            dict(
                action="create",
                name="Palabras",
                folder="demo",
                goal="Pequeña biblioteca Python sin dependencias externas con pruebas unitarias.",
                tasks=[
                    dict(
                        title="Implementar contar en resumen.py y pruebas en test_resumen.py",
                        accept="En resumen.py, contar(texto) normaliza NFC, pasa a minúsculas, extrae grupos contiguos de letras Unicode sin cifras y devuelve pares (palabra, frecuencia) por frecuencia descendente, desempate por palabra ascendente. Añade al menos cuatro casos unittest. Ejecuta las pruebas. No añadas otras funcionalidades.",
                    )
                ],
                check=proof,
            )
        )
        office.change(dict(action="resume", id=pid))
        sessions = []
        for _ in range(5):
            office.engine = check(config)
            job = office.claim("local")
            if not job:
                break
            kind, p = job
            assert kind == "build"
            t = p["tasks"][0]
            print("Inicio", t["phase"], p["log"], flush=True)
            out = office.execute(p)
            feed = office.feed(pid)
            sessions.append(
                dict(
                    phase=t["phase"],
                    result=out["result"],
                    session=feed["session"],
                    head=out["head"],
                    tools=sum(i["type"] == "tool_use" for i in feed["lines"]),
                    note=out["note"],
                )
            )
            print(sessions[-1], flush=True)
            office.finish(p, out)
            if out["result"] != "OK":
                log = root / ".data/runs" / pid / p["log"]
                if log.exists():
                    print("Extracto", log.read_text()[-640:], flush=True)
            if office.items[0]["status"] == "done":
                break
            if office.items[0]["status"] == "blocked":
                break
            time.sleep(max(0, office.items[0]["tasks"][0]["retry"] / 1000 - time.time()))
            office = Office(root, root / ".data", config)
        summary = conclude(root, office.items[0], sessions, count)
        report = dict(at=int(time.time() * 1000), model=config["model"], **summary)
        store(DATA / "live.json", report)
        print("OK · control externo y QA independiente ·", len(sessions), "sesiones ·", summary["cases"], "casos", flush=True)


if __name__ == "__main__":
    try:
        run()
    except (Unavailable, Failure) as exc:
        sys.exit(str(exc))
