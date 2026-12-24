import http.client
import json
import os
import shlex
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from core import agents, authoring, legacy, providers, sandbox, spec, telemetry
from core.common import BASE, DEFAULT, VERSION, Fault, git, lock, now, settings, validate
from core.httpd import LocalServer
from core.office import Office, brief, checkpoint, notes, safe_folder


def sample(slug, **extra):
    return dict(
        action="create",
        name=slug,
        folder=slug,
        mode="plan",
        goal="Objetivo de prueba",
        check="test -s archivo",
        tasks=[dict(title="Hacer algo", accept="Comprobar el resultado")],
        **extra,
    )


def job(p):
    return next((t for t in p["tasks"] if t["status"] != "done"), None)


DETAIL = {
    "Objetivo": "Crear la pieza indicada en el título.", "Leer antes": "- `spec/architecture.md`, sección DEC-001.",
    "Pasos": "1. Crea el archivo indicado.\n2. Añade su prueba.", "Interfaces": "`def pieza() -> int`",
    "Casos límite": "Sin entradas: devuelve `0`.", "Pruebas": "`test_pieza`: comprueba el valor `0`.",
    "Fuera de la tarea": "La interfaz.",
}


def section(tid, title, **changes):
    """Sección de spec/tasks.md con todos los apartados que exige la documentación generada."""
    parts = DETAIL | changes
    return f"### {tid} · {title}\n\n" + "\n\n".join(f"#### {k}\n{v}" for k, v in parts.items() if v is not None) + "\n"


def write_authored(work, tasks=None, **changes):
    """Como write_spec, con el detalle que Custodia exige a la documentación que genera un agente."""
    m = write_spec(work, tasks, **changes)
    for t in m["tasks"]:
        t.setdefault("files", ["archivo"])
        t.setdefault("check", "test -s archivo")
        t.setdefault("milestone", "M1")
        t["weight"] = min(5, t.get("weight", 1))
    path = work / "spec/overview.md"
    path.write_text(path.read_text() + "\n## Supuestos\n- Se usa Python porque ya está instalado.\n")
    (work / "spec/tasks.md").write_text("# Tareas\n\n" + "\n".join(section(t["id"], t["title"]) for t in m["tasks"]))
    (work / "spec/custodia.json").write_text(json.dumps(m))
    return m


def write_spec(work, tasks=None, **changes):
    """Especificación mínima que cumple el contrato custodia-sdd/1."""
    (work / "spec").mkdir(parents=True, exist_ok=True)
    filler = "\n\nTexto suficiente para que el documento no se considere vacío por el validador de Custodia.\n"
    (work / "AGENTS.md").write_text("# Instrucciones" + filler)
    (work / "spec/overview.md").write_text("# Visión" + filler)
    (work / "spec/requirements.md").write_text(
        "# Requisitos\n\n### RF-001 · Contar\nCuenta.\n\n### RF-002 · Mostrar\nMuestra.\n\n### RNF-001 · Rápido\nRápido." + filler
    )
    (work / "spec/architecture.md").write_text("# Arquitectura\n\n### DEC-001 · Python\nPython puro." + filler)
    (work / "spec/testing.md").write_text("# Pruebas" + filler)
    (work / "spec/tasks.md").write_text("# Tareas\n\n### T001 · Base\nHacer.\n\n### T002 · Vista\nHacer.\n\n### T003 · Extra\nHacer." + filler)
    m = dict(
        contract="custodia-sdd/1",
        project=dict(name="Contador", goal="Un contador", check="test -s archivo"),
        requirements=[
            dict(id="RF-001", title="Contar", priority="must"),
            dict(id="RF-002", title="Mostrar", priority="must"),
            dict(id="RNF-001", title="Rápido", priority="should"),
        ],
        decisions=[dict(id="DEC-001", title="Python")],
        milestones=[dict(id="M1", title="Base")],
        tasks=tasks
        or [
            dict(id="T001", title="Base", requirements=["RF-001"], depends=[], weight=2, accept=["a"], decisions=["DEC-001"]),
            dict(id="T002", title="Vista", requirements=["RF-002"], depends=["T001"], weight=3, accept=["b"]),
            dict(id="T003", title="Extra", requirements=["RNF-001"], depends=[], weight=1, accept=["c"]),
        ],
        done=dict(definition="Todo verificado", check="test -s archivo"),
    )
    m.update(changes)
    (work / "spec/custodia.json").write_text(json.dumps(m))
    return m


def repo(path, files=None):
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q", "-b", "main")
    for name, body in (files or {"a.txt": "hola"}).items():
        (path / name).write_text(body)
    git(path, "add", "-A")
    git(path, "commit", "-qm", "base")
    return git(path, "rev-parse", "HEAD")


FAKE_RUNNER = """import fcntl, signal, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if "--background" in sys.argv:
    subprocess.Popen([sys.executable, __file__], cwd=ROOT, start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sys.exit()
signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
with (ROOT / ".watch/lock").open("a") as f:
    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    with (ROOT / ".watch/events.log").open("a") as log:
        print("2026-01-01T00:00:00+00:00 arranque", file=log)
    time.sleep(60)
"""


class ExternalControl(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "demo-externa"
        (self.repo / "supervision").mkdir(parents=True)
        (self.repo / ".watch").mkdir()
        (self.repo / ".watch/lock").touch()
        (self.repo / ".watch/state.json").write_text("{}")
        (self.repo / "supervision/runner.py").write_text(FAKE_RUNNER)
        (self.repo / ".gitignore").write_text(".watch/\n__pycache__/\n")
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.o = Office(self.root, self.root / ".state", DEFAULT)
        self.addCleanup(self.cleanup)
        self.enterContext(patch("core.legacy.shutil.which", lambda name: "/usr/bin/" + name))

    def cleanup(self):
        pid = legacy.holder(self.repo)
        if pid:
            os.kill(pid, 9)

    def status(self):
        return next(p for p in self.o.snapshot()["projects"] if p["id"] == "ext-demo-externa")["status"]

    def test_launch_and_halt(self):
        self.assertEqual(self.status(), "paused")
        self.assertEqual(self.o.change(dict(action="launch", id="ext-demo-externa")), "ext-demo-externa")
        pid = legacy.holder(self.repo)
        self.assertTrue(pid and legacy.owns(self.repo, pid))
        self.assertIsNone(legacy.service(pid))
        self.assertEqual(self.status(), "running")
        with self.assertRaises(Fault):
            self.o.change(dict(action="launch", id="ext-demo-externa"))
        self.assertEqual(self.o.change(dict(action="halt", id="ext-demo-externa")), "stopped")
        self.assertIsNone(legacy.holder(self.repo))
        self.assertEqual(self.status(), "paused")

    def test_refusals(self):
        for d in (dict(action="launch", id="ext-otro"), dict(action="halt", id="demo-externa")):
            with self.subTest(d=d), self.assertRaises(Fault):
                self.o.change(d)
        self.o.busy = {"pid": {}}
        with self.assertRaises(Fault):
            self.o.change(dict(action="launch", id="ext-demo-externa"))
        self.o.busy = {}
        (self.repo / "supervision/runner.py").write_text(FAKE_RUNNER + "# cambio ajeno\n")
        with self.assertRaises(Fault):
            self.o.change(dict(action="launch", id="ext-demo-externa"))
        self.assertIsNone(legacy.holder(self.repo))


class ModelLimits(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.profile = self.root / "opencode.json"
        self.enterContext(patch("core.common.DATA", self.root))
        self.enterContext(patch("core.providers.OPENCODE", self.profile))
        self.enterContext(patch("core.providers.CODEX", self.root / "config.toml"))
        # Sin servidores reales: el límite sale del perfil.
        self.enterContext(patch("core.providers.models", return_value=None))

    def test_profile_limits(self):
        limit = dict(context=131072, output=24576)
        provider = dict(
            settings=dict(baseURL="http://localhost:8080/v1", apiKey="privado"),
            models=dict(otro={}, elegido=dict(limit=limit)),
        )
        original = json.dumps(dict(model="local/elegido", providers=dict(local=provider)))
        self.profile.write_text(original)
        conf = settings()
        self.assertEqual((conf["rotate"], conf["endpoint"], conf["auto"]), (117964, "http://127.0.0.1:8080/v1", True))
        generated = sandbox.profile(conf)
        self.assertEqual(generated["providers"]["local"]["models"]["elegido"]["limit"], limit)
        self.assertNotIn("privado", json.dumps(generated))
        self.assertEqual(self.profile.read_text(), original)
        self.assertFalse((self.root / "motor.json").exists())

    def test_server_window_wins(self):
        provider = dict(settings=dict(baseURL=DEFAULT["endpoint"]), models=dict(m=dict(limit=dict(context=65536))))
        self.profile.write_text(json.dumps(dict(model="local/m", providers=dict(local=provider))))
        with patch("core.providers.models", return_value=[dict(id="m", context=32768, vision=True)]):
            conf = settings()
        self.assertEqual((conf["window"], conf["vision"], conf["source"]), (32768, True, "servidor"))

    def test_qwen_defaults(self):
        conf = settings()
        self.assertEqual((conf["window"], conf["output"], conf["rotate"]), (262144, 32768, 235929))

    def test_saved_settings(self):
        old = dict(model="local/otro", endpoint=DEFAULT["endpoint"], window=32768)
        (self.root / "motor.json").write_text(json.dumps(old))
        self.assertEqual(settings()["output"], 8192)
        self.assertFalse(settings()["auto"])
        office = Office(self.root, self.root)
        office.change(dict(old, action="configure", window="65536", output="12288", parallel="2", after_block="stop"))
        conf = settings()
        self.assertEqual((conf["output"], conf["parallel"], conf["after_block"]), (12288, 2, "stop"))
        office.change(dict(action="configure", auto="1", parallel="3", **{k: DEFAULT[k] for k in ("model", "endpoint", "window")}))
        self.assertEqual((settings()["auto"], settings()["parallel"]), (True, 3))

    def test_internet_cannot_be_disabled(self):
        """SPEC-027: ni un ajuste guardado ni la API quitan la red al modelo local."""
        saved = self.root / "motor.json"
        manual = dict(model="local/otro", endpoint=DEFAULT["endpoint"], window=32768)
        for old in (dict(manual, internet=False), dict(auto=True, internet=False), dict(internet="0", parallel=2)):
            with self.subTest(old=old):
                saved.write_text(json.dumps(old))
                conf = settings()
                self.assertNotIn("internet", conf)
                actions = {(r["action"], r["effect"]) for r in sandbox.profile(conf)["permissions"]}
                self.assertLessEqual({("webfetch", "allow"), ("context7_*", "allow")}, actions)
        office = Office(self.root, self.root)
        for value in ("0", False, "1", None):
            office.change(dict(action="configure", auto="1", parallel="2", internet=value))
            self.assertNotIn("internet", office.conf)
            self.assertNotIn("internet", json.loads(saved.read_text()))
        self.assertNotIn("internet", office.snapshot()["config"])

    def test_auto_reasoning_from_disabled_model_fields(self):
        variants = [dict(id="suave", body=dict(reasoning_effort="low", secret="privado")),
                    dict(id="off", body=dict(reasoning_effort="off")),
                    dict(body=dict(reasoning_effort="inventado")), None]
        provider = dict(settings=dict(baseURL=DEFAULT["endpoint"]), models=dict(m=dict(variants=variants), n={}))
        profile = dict(model="local/m", providers=dict(local=provider))
        self.profile.write_text(json.dumps(profile))
        office = Office(self.root, self.root)
        self.assertEqual(office.conf["reasoning_levels"], ["off", "low"])
        self.assertEqual(office.conf["reasoning_effort"], "auto")
        # FormData omite todos los campos del fieldset deshabilitado.
        office.change(dict(action="configure", auto="1", reasoning_effort="off"))
        self.assertEqual(settings()["reasoning_effort"], "off")
        self.assertNotIn("privado", (self.root / "motor.json").read_text())
        self.assertNotIn("privado", json.dumps(providers.discover(False)))
        for value in ("high", "inventado", {}, True, None):
            with self.subTest(value=value), self.assertRaises(Fault):
                office.change(dict(action="configure", auto="1", reasoning_effort=value))
        self.assertEqual(settings()["reasoning_effort"], "off")
        self.profile.write_text(json.dumps(dict(profile, model="local/n")))
        self.assertEqual(settings()["reasoning_effort"], "auto")
        office.change(dict(action="configure", auto="0", model="local/n", reasoning_effort="high"))
        self.assertEqual(settings()["reasoning_effort"], "high")

    def test_invalid(self):
        for value in (0, -1, True, 1.5, "abc", DEFAULT["window"], DEFAULT["window"] + 1):
            with self.subTest(value=value), self.assertRaises(Fault):
                validate(dict(DEFAULT, output=value))
        for bad in (dict(parallel=9), dict(after_block="x"), dict(escalate="gpt")):
            with self.subTest(bad=bad), self.assertRaises(Fault):
                validate(dict(DEFAULT, **bad))

    def test_discover_reads_only(self):
        self.profile.write_text(json.dumps(dict(model="a/b", providers=dict(a=dict(options=dict(baseURL="http://localhost:11434/v1"), models=dict(b={}))))))
        (self.root / "config.toml").write_text('[model_providers.lm]\nbase_url = "http://127.0.0.1:1234/v1"\n')
        before = (self.profile.read_text(), (self.root / "config.toml").read_text())
        found = providers.discover(probe=False)
        self.assertEqual(found[0]["endpoint"], "http://127.0.0.1:11434/v1")
        self.assertEqual(before, (self.profile.read_text(), (self.root / "config.toml").read_text()))
        self.assertIsNone(providers.local_url("http://10.0.0.2:8080/v1"))


class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.state = self.root / ".state"
        self.o = Office(self.root, self.state, DEFAULT)
        self.o.engine = dict(ok=True, detail="ok")

    def create(self, name="uno", queued=True, **extra):
        pid = self.o.change(sample(name, **extra))
        if queued:
            self.o.change(dict(action="resume", id=pid))
        return pid

    def load(self):
        self.o = Office(self.root, self.state, DEFAULT)
        self.o.engine = dict(ok=True, detail="ok")

    def claim(self):
        job = self.o.claim("local")
        return job[1] if job else None

    def done(self, p, result, note="listo", **extra):
        self.o.finish(p, dict(result=result, note=note, head=p["head"], **extra))

    def item(self, pid):
        return next(p for p in self.o.items if p["id"] == pid)


class Cases(Base):
    def test_isolated_copy(self):
        self.create()
        folder = self.root / "uno"
        initial = git(folder, "rev-parse", "HEAD")
        (folder / "uncommitted").write_text("ejemplo")
        self.o.change(dict(action="pause", id=self.o.items[0]["id"]))
        self.o.change(dict(action="forget", id=self.o.items[0]["id"]))
        self.o.change(dict(sample("dos"), **{"from": "uno"}))
        self.assertFalse((self.root / "dos/uncommitted").exists())
        self.assertEqual(git(self.root / "dos", "remote"), "")
        self.assertEqual(initial, git(folder, "rev-parse", "HEAD"))
        self.assertTrue((folder / "uncommitted").exists())

    def test_bad_path(self):
        (self.root / "link").symlink_to(self.state)
        for name in ["../o", "link", "a/b", ".local", "-x", "/tmp"]:
            with self.subTest(name=name), self.assertRaises(Fault):
                self.create(name)

    def test_safe_folder(self):
        home = Path.home()
        for bad in ("relativa", str(home), str(home / ".ssh"), str(home / ".config/x"), "/etc", "/usr/lib",
                    str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[2])):
            with self.subTest(bad=bad), self.assertRaises(Fault):
                safe_folder(bad)
        ok = safe_folder(str(home / "proyectos-ficticios/juego"))
        self.assertEqual(ok, home / "proyectos-ficticios/juego")
        with self.assertRaises(Fault):
            safe_folder(str(home / "p/juego/sub"), managed=[str(home / "p/juego")])
        (self.root / "real").mkdir()
        (self.root / "enlace").symlink_to(self.root / "real")
        with self.assertRaises(Fault):
            safe_folder(str(self.root / "enlace"), roots=(self.root,))

    def test_existing_anywhere(self):
        where = self.root / "otra/ubicacion/juego"
        head = repo(where)
        info = self.o.change(dict(action="inspect", path=str(where)))
        self.assertTrue(info["git"] and not info["dirty"])
        pid = self.o.change(sample("Juego", location="existing", path=str(where)))
        p = self.item(pid)
        self.assertEqual((p["path"], p["head"], p["status"]), (str(where), head, "paused"))
        self.assertIn(".custodia/", (where / ".git/info/exclude").read_text())
        with self.assertRaises(Fault):
            self.o.change(sample("Otro", location="existing", path=str(where)))

    def test_dirty_and_plain_folders(self):
        dirty = self.root / "sucio"
        head = repo(dirty)
        (dirty / "b.txt").write_text("trabajo del usuario")
        with self.assertRaises(Fault):
            self.o.change(sample("Sucio", location="existing", path=str(dirty)))
        self.assertEqual(git(dirty, "rev-parse", "HEAD"), head)
        pid = self.o.change(sample("Sucio", location="existing", path=str(dirty), baseline="1"))
        self.assertEqual((dirty / "b.txt").read_text(), "trabajo del usuario")
        self.assertNotEqual(self.item(pid)["head"], head)
        plain = self.root / "plano"
        plain.mkdir()
        (plain / "x.py").write_text("print(1)")
        with self.assertRaises(Fault):
            self.o.change(sample("Plano", location="existing", path=str(plain)))
        self.o.change(sample("Plano", location="existing", path=str(plain), init="1"))
        self.assertTrue((plain / ".git").is_dir())
        secret = self.root / "secreto"
        secret.mkdir()
        (secret / ".env").write_text("TOKEN=1")
        self.o.change(sample("Ignorado", location="existing", path=str(secret), init="1"))
        self.assertNotIn(".env", git(secret, "ls-files"))
        risky = self.root / "clave"
        risky.mkdir()
        (risky / "id_rsa").write_text("privada")
        with self.assertRaises(Fault):
            self.o.change(sample("Clave", location="existing", path=str(risky), init="1"))
        self.assertEqual(sorted(x.name for x in risky.iterdir()), ["id_rsa"])

    def test_merge_and_pause(self):
        pid = self.create()
        p = self.claim()
        self.o.change(dict(action="pause", id=pid))
        self.assertTrue(self.o.stopper(p).is_set())
        self.o.change(dict(action="append", id=pid, tasks=[dict(title="Siguiente", accept="OK", check="python3 test.py")]))
        self.done(p, "OK")
        self.load()
        saved = self.o.items[0]
        self.assertEqual(saved["status"], "paused")
        self.assertEqual(len(saved["tasks"]), 2)
        self.assertEqual(job(saved)["phase"], "QA")
        self.assertEqual(saved["tasks"][1]["check"], "python3 test.py")

    def test_sequential_queue(self):
        # Un proyecto se termina antes de empezar el siguiente; la cola respeta el orden.
        one, two = self.create(), self.create("dos")
        for pid in (one, one, two, two):
            p = self.claim()
            self.assertEqual(p["id"], pid)
            self.done(p, "OK")
        self.assertTrue(all(p["status"] == "done" for p in self.o.items))
        self.assertGreater(self.o.items[0]["stats"]["sessions"], 0)

    def test_reorder(self):
        one, two, three = self.create(), self.create("dos"), self.create("tres")
        self.o.change(dict(action="down", id=one))
        self.assertEqual([p["id"] for p in self.o.items], [two, one, three])
        self.o.change(dict(action="first", id=three))
        self.assertEqual(self.claim()["id"], three)

    def test_paused_never_runs(self):
        self.create(queued=False)
        self.assertIsNone(self.claim())

    def test_parallel_lanes(self):
        self.create(), self.create("dos")
        self.assertFalse(self.o.cycle("local", 1))
        self.o.conf = dict(self.o.conf, parallel=2)
        a, b = self.claim(), self.claim()
        self.assertNotEqual(a["id"], b["id"])
        self.assertIsNone(self.o.claim("cloud"))

    def test_speed_is_scoped_to_the_active_project(self):
        first, second = self.create(), self.create("dos")
        self.o.conf = dict(self.o.conf, parallel=2)
        p, q = self.claim(), self.claim()
        a = self.o.busy[first]["activity"]
        b = self.o.busy[second]["activity"]
        stream = telemetry.Stream(self.o.meter, a.observe)
        a.request()
        b.request()
        stream.feed(b'data: {"timings":{"prompt_per_second":8450,"predicted_per_second":490,')
        stream.feed(b'"predicted_n":35,"prompt_n":20,"cache_n":5}}\n')
        b.observe(dict(predicted_per_second=42, predicted_n=18))
        live = {item["project"]: item for item in self.o.telemetry()["live"]}
        speeds = {pid: {k: live[pid]["speed"][k] for k in ("prefill", "decode", "streaming")} for pid in live}
        # Veinte tokens de entrada no bastan para medir Prefill.
        self.assertEqual(speeds[first], dict(prefill=None, decode=490, streaming=True))
        self.assertEqual(live[first]["tokens_in"], 20)
        self.assertEqual(live[first]["tokens_out"], 35)
        self.assertEqual(speeds[second], dict(prefill=None, decode=42, streaming=True))
        self.assertEqual(live[second]["tokens_out"], 18)
        a.done()
        a.count(stream.stats())
        self.assertEqual((a.tokens_in, a.telemetry()["tokens_out"]), (20, 35))
        self.assertFalse(a.telemetry()["speed"]["streaming"])
        with patch("core.telemetry.time.monotonic", return_value=time.monotonic() + 40):
            speed = a.telemetry()["speed"]
        self.assertEqual((speed["decode"], speed["fresh"]["decode"], round(speed["age"]["decode"])), (490, False, 40))
        self.done(p, "STOP")
        self.done(q, "STOP")
        self.assertEqual(self.o.telemetry()["live"], [])
        self.claim()
        self.assertIsNone(self.o.telemetry()["live"][0]["speed"])

    def test_project_speed_counts_each_request_once(self):
        pid = self.create()
        p = self.claim()
        a = self.o.busy[pid]["activity"]
        a.request()
        for n in range(10):
            a.observe(dict(predicted_n=n, predicted_per_second=600))
        a.done()
        a.count(dict(prompt=70, cached=40, completion=10, prefill=4000, decode=350))
        a.count(dict(completion=4, decode=225))
        for _ in range(2):
            totals = self.o.snapshot()["projects"][0]["stats"]["inference"]
            self.assertEqual(totals["requests"], 2)
            self.assertEqual(totals["cached"], 40)
            self.assertEqual(totals["prefill"], dict(count=1, total=4000, peak=4000))
            self.assertEqual(totals["decode"], dict(count=2, total=575, peak=350))
        self.assertNotIn("inference", self.item(pid)["stats"])
        self.done(p, "OK")
        self.assertEqual(self.item(pid)["stats"]["inference"], totals)
        p = self.claim()
        self.o.busy[pid]["activity"].count(dict(prefill=3000, decode=425))
        self.done(p, "OK")
        totals = self.item(pid)["stats"]["inference"]
        self.assertEqual(totals["requests"], 3)
        self.assertEqual(totals["prefill"], dict(count=2, total=7000, peak=4000))
        self.assertEqual(totals["decode"], dict(count=3, total=1000, peak=425))

    def test_weighted_progress_requires_qa(self):
        data = sample("avance")
        data["tasks"] = [
            dict(title="Principal", accept="Funciona", weight=2),
            dict(title="Cierre", accept="Funciona", weight=1),
        ]
        pid = self.o.change(data)
        self.o.change(dict(action="resume", id=pid))
        for result, percent in [("OK", 0), ("FAIL", 0), ("OK", 0), ("OK", 66.67), ("OK", 66.67), ("OK", 100)]:
            self.done(self.claim(), result)
            self.assertEqual(self.o.snapshot()["projects"][0]["progress"]["percent"], percent)

    def test_recover_restart(self):
        self.create()
        self.claim()
        self.load()
        self.assertEqual(self.o.items[0]["status"], "queued")
        self.assertEqual(job(self.claim())["phase"], "DEV")

    def test_recover_commit_boundary(self):
        self.create()
        self.claim()
        (self.root / "uno/archivo").write_text("trabajo")
        head = checkpoint(self.root / "uno", "Custodia · T001 · DEV · OK")
        self.load()
        p = self.claim()
        self.assertEqual(p["head"], head)
        self.assertTrue(job(p)["wip"])

    def test_offline(self):
        self.create()
        self.o.engine = dict(ok=False, detail="Sin servidor")
        self.assertFalse(self.o.cycle())
        self.assertEqual(self.o.items[0]["status"], "queued")
        self.assertFalse(self.o.busy)

    def test_retry_backoff_and_offline_not_counted(self):
        self.create()
        p = self.claim()
        self.done(p, "OK")
        with patch("core.office.health", return_value=dict(ok=True)):
            p = self.claim()
            self.done(p, "RETRY", "OpenCode salió con un error")
        t = job(self.o.items[0])
        self.assertEqual((t["phase"], t["retries"]), ("QA", 1))
        self.assertGreater(t["retry"], now())
        t["retry"] = 0
        with patch("core.office.health", return_value=dict(ok=False)):
            p = self.claim()
            self.done(p, "RETRY", "Sin conexión con el servidor")
        self.assertEqual(job(self.o.items[0])["retries"], 1)

    def test_qa_rejection(self):
        self.create()
        for result in ("OK", "FAIL"):
            p = self.claim()
            self.done(p, result, "defecto")
        self.assertEqual(job(self.o.items[0])["phase"], "FIX")

    def test_recovery_ladder_then_block(self):
        a, b = self.create(), self.create("dos")
        for round_ in (1, 2, 3, 4):
            for _ in range(3):
                t = job(self.item(a))
                t["retry"] = 0
                self.o.change(dict(action="first", id=a))
                p = self.claim()
                self.assertEqual(p["id"], a)
                self.done(p, "ROTATE", "Relevo de contexto")
            t = job(self.item(a)) or self.item(a)["tasks"][0]
            if round_ <= 3:
                self.assertEqual((t["rounds"], t["status"], t["recovery"]), (round_, "pending", True))
                self.assertGreater(t["retry"], now() + 500000)
                self.assertEqual(self.claim()["id"], b)
                self.o.busy.clear()
                self.o.items[1]["status"] = "queued"
                self.assertIn("RECUPERACIÓN", self.o.memory(self.item(a), t, self.root / "uno"))
        self.assertEqual((t["status"], t["rounds"], t["retry"]), ("blocked", 3, 0))
        self.assertEqual(self.item(a)["status"], "blocked")
        self.o.change(dict(action="unblock", id=a, task="T001"))
        self.assertEqual((t["status"], t["rounds"], t["recovery"]), ("pending", 0, False))

    def test_repeated_qa_rejection_exhausts_recovery(self):
        pid = self.create()
        self.done(self.claim(), "OK")
        for round_ in range(4):
            for attempt in range(4):
                if round_ or attempt:
                    fix = self.claim()
                    self.assertEqual(job(fix)["phase"], "FIX")
                    self.done(fix, "OK")
                review = self.claim()
                self.assertEqual(job(review)["phase"], "QA")
                self.done(review, "FAIL", "El defecto sigue presente")
            self.load()
            task = job(self.item(pid))
            self.assertIsNone(self.claim())
            if round_ < 3:
                self.assertEqual((task["status"], task["rounds"]), ("pending", round_ + 1))
                self.o.change(dict(action="now", id=pid))
        self.assertEqual((self.item(pid)["status"], task["status"], task["rounds"]), ("blocked", "blocked", 3))

    def test_after_block_stop(self):
        self.o.conf = dict(self.o.conf, after_block="stop")
        a, b = self.create(), self.create("dos")
        p = self.claim()
        self.done(p, "HALT", "HEAD externo")
        self.assertEqual((self.item(a)["status"], self.item(b)["status"]), ("blocked", "paused"))

    def test_same_error_changes_strategy(self):
        self.create()
        for i in range(4):
            job(self.o.items[0])["retry"] = 0
            p = self.claim()
            self.done(p, "GATE", f"assert 1 == 2 en la línea {i}", session="ses_1")
        t = job(self.o.items[0])
        # La tercera repetición abre sesión nueva; la cuarta entra en recuperación.
        self.assertEqual((t["rounds"], t["resume"]), (1, False))

    def test_follow_session(self):
        self.create()
        for kind in ("SILENT", "GATE", "RETRY"):
            job(self.o.items[0])["retry"] = 0
            p = self.claim()
            with patch("core.office.health", return_value=dict(ok=True)):
                self.done(p, kind, "motivo " + kind, session="ses_1")
            t = job(self.o.items[0])
            self.assertEqual((t["session"], t["resume"], t["reason"]), ("ses_1", True, kind))
        job(self.o.items[0])["retry"] = 0
        p = self.claim()
        self.done(p, "SILENT", "otra vez", session="ses_1")
        self.assertFalse(job(self.o.items[0])["resume"])

    def test_abort(self):
        pid = self.create()
        p = self.claim()
        self.o.change(dict(action="abort", id=pid))
        self.assertTrue(self.o.stopper(p).is_set())
        self.o.finish(p, dict(result="STOP", session="ses_9", head=p["head"]))
        saved = self.item(pid)
        self.assertEqual((saved["status"], job(saved)["session"]), ("paused", "ses_9"))
        self.assertFalse(self.o.stopper(p).is_set())

    def test_pause_check_retains_session_without_accepting(self):
        pid = self.create()
        other = self.create("dos")
        def verify(*args):
            self.o.change(dict(action="pause", id=pid))
            self.assertTrue(args[3].is_set())
            self.assertFalse(self.o.stopper(self.item(other)).is_set())
            raise sandbox.Stop()

        (self.root / "uno/archivo").write_text("trabajo")
        out = dict(result="OK", session="ses_1", tokens_out=42)
        with patch("core.office.sandbox.invoke", return_value=out), patch("core.office.sandbox.check", verify):
            self.assertTrue(self.o.cycle())
        self.load()
        p = self.item(pid)
        t = job(p)
        self.assertEqual((p["status"], t["phase"], t["session"], t["resume"]), ("paused", "DEV", "ses_1", True))
        self.assertEqual((p["stats"]["errors"], p["stats"]["tokens_out"]), (0, 42))
        self.assertTrue(t["wip"])
        self.o.change(dict(action="resume", id=pid))
        self.assertFalse(self.o.stopper(self.claim()).is_set())

    def test_pause_stops_queued_escalation(self):
        pid = self.create()
        self.o.conf = dict(self.o.conf, escalate="claude")
        self.item(pid)["assist"] = dict(task="T001", status="queued", agent="claude")
        self.o.change(dict(action="pause", id=pid))
        self.assertIsNone(self.o.claim("cloud"))
        self.o.change(dict(action="resume", id=pid))
        _, p = self.o.claim("cloud")
        self.o.change(dict(action="pause", id=pid))
        self.assertTrue(self.o.stopper(p).is_set())
        self.o.finish_assist(p, dict(result="STOP"))
        self.assertEqual(self.item(pid)["status"], "paused")
        self.assertIsNone(self.o.claim("cloud"))

    def test_task_ids(self):
        rows = [dict(id="T001.01", title="Hecha", accept="ok", done=True), dict(id="Q001", title="b", accept="c")]
        pid = self.o.change(dict(sample("ids"), tasks=rows))
        p = self.o.items[0]
        self.assertEqual([t["status"] for t in p["tasks"]], ["done", "pending"])
        for bad in ([dict(id="t1", title="a", accept="b")], [dict(id="Q001", title="a", accept="b")]):
            with self.assertRaises(Fault):
                self.o.change(dict(action="append", id=pid, tasks=bad))

    def test_adopt_sibling(self):
        head = repo(self.root / "previo")
        pid = self.o.change(dict(sample("Previo"), **{"from": "adopt:previo"}))
        p = self.item(pid)
        self.assertEqual((p["path"], p["head"]), (str(self.root / "previo"), head))
        self.assertNotIn("previo", self.o.allowed_sources())
        for bad in ("adopt:../previo", "adopt:inexistente", "adopt:.state"):
            with self.assertRaises(Fault):
                self.o.change(dict(sample("Otro"), **{"from": bad}))

    def test_notes_no_links(self):
        work = self.root / "w"
        (work / ".custodia/notas").mkdir(parents=True)
        (work / ".custodia/notas/T001.md").write_text("pista")
        self.assertEqual(notes(work, "T001"), "pista")
        secret = self.root / "secreto"
        secret.write_text("clave")
        (work / ".custodia/notas/T001.md").unlink()
        (work / ".custodia/notas/T001.md").symlink_to(secret)
        self.assertEqual(notes(work, "T001"), "")

    def test_lock(self):
        with lock(self.root / "x.lock"):
            with self.assertRaises(Fault):
                with lock(self.root / "x.lock"):
                    pass

    def test_sandbox(self):
        self.create()
        cmd = 'test "$(ls -A /home)" = local && test ! -e /run/user && test ! -e /relay && test ! -w .git && test -w .'
        cmd += " && python3 -c 'import socket;assert [i[1] for i in socket.if_nameindex()]==[\"lo\"]'"
        sandbox.check(self.root / "uno", self.state / "sandbox.log", cmd, threading.Event())
        with self.assertRaises(Fault):
            sandbox.check(self.root / "uno", self.state / "bad.log", "false | cat", threading.Event())

    def test_symlink_escape(self):
        # Un enlace del proyecto hacia el HOME no da acceso: dentro solo existe lo montado.
        self.create()
        (self.root / "uno/fuga").symlink_to(Path.home())
        sandbox.check(self.root / "uno", self.state / "link.log", "test ! -e fuga/.ssh && test ! -e fuga/.bashrc", threading.Event())

    @unittest.skipUnless(sandbox.display_ready(), "Pantalla virtual sin preparar")
    def test_display(self):
        self.create()
        cmd = 'test -S /tmp/.X11-unix/X112 && test "$DISPLAY" = :112 && test -x /usr/bin/xkbcomp && test -x /usr/bin/git'
        cmd += " && ! (exec 3<>/dev/tcp/127.0.0.1/6112) 2>/dev/null"
        sandbox.check(self.root / "uno", self.state / "display.log", cmd, threading.Event(), display=True)

    def test_timeout(self):
        with self.assertRaises(Fault):
            sandbox.run(["sleep", "8"], self.state / "timeout.log", threading.Event(), idle=0.1)

    def test_watchdog_tool_is_alive(self):
        # Una herramienta que consume CPU no cuenta como inactividad.
        a = sandbox.Activity()
        sandbox.run(
            ["python3", "-c", "import time\nt=time.time()\nwhile time.time()-t<1.5: pass"],
            self.state / "busy.log", threading.Event(), idle=1, activity=a,
        )
        a.last_request = time.monotonic() - 99999
        with self.assertRaises(Fault) as err:
            sandbox.run(
                ["python3", "-c", "import time\nt=time.time()\nwhile time.time()-t<20: pass"],
                self.state / "cap.log", threading.Event(), idle=600, activity=a,
            )
        self.assertIn("60 min", str(err.exception))

    def test_interrupt(self):
        flag = threading.Event()
        flag.set()
        with self.assertRaises(sandbox.Stop):
            sandbox.run(["sleep", "8"], self.state / "stop.log", flag)


class ToolsOrder(unittest.TestCase):
    def test_every_local_brief_explains_the_tools(self):
        """SPEC-025 T006."""
        for mode, phase, audit in (("plan", "DEV", False), ("spec", "FIX", False), ("plan", "QA", False),
                                   ("spec", "QA", True), ("watch", "DEV", False)):
            with self.subTest(mode=mode, phase=phase, audit=audit):
                p = dict(mode=mode, name="Plan", goal="Objetivo", head="1" * 40, check="true")
                t = dict(id="T001", phase=phase, audit=audit, title="Uno", accept="Criterio")
                prompt = brief(p, t, False)
                for phrase in ("(read, write, edit, grep y glob) solo alcanzan /work", "o escribir en /tmp usa shell",
                               "por su nombre exacto, tal como la sesión la anuncia"):
                    self.assertIn(phrase, prompt)
                self.assertEqual("Escribe las sondas en /tmp con shell." in prompt, phase == "QA")
                self.assertNotIn("Escribe sondas en /tmp.", prompt)


class LongWaits(unittest.TestCase):
    """Esperas largas de una sesión (SPEC-025 T001). El reloj es simulado salvo en las pruebas con procesos."""

    JOB = dict(type="background_wait", jobs=[dict(id="sh_1", kind="shell")])

    def setUp(self):
        self.clock = 100_000.0
        self.busy = True
        self.ticks = 0
        self.enterContext(patch("core.sandbox.time.monotonic", lambda: self.clock))
        self.enterContext(patch("core.sandbox.cpu_ticks", self.cpu))
        self.activity = sandbox.Activity()
        self.reply = sandbox.Reply(10 ** 9)
        self.dog = sandbox.Watchdog(1, self.activity, 900)
        self.last = self.clock

    def cpu(self, pid):
        self.ticks += 500 if self.busy else 0
        return self.ticks

    def feed(self, **event):
        self.reply.feed(json.dumps(event).encode())
        self.dog.follow(self.reply)
        self.last = self.clock

    def wait(self, minutes):
        """Avanza el reloj y cuenta los segundos que el vigilante atribuye a una herramienta."""
        worked = 0
        for _ in range(int(minutes * 6)):
            self.clock += 10
            worked += 10 if self.dog.check(self.last) else 0
        return worked

    def receipt(self):
        self.feed(type="step_start", part={})
        self.feed(type="text", part=dict(text="Resumen.\nCUS|T001|OK|Verificado"))
        self.feed(type="step_finish", part=dict(reason="stop"))

    def test_a_working_tool_does_not_spend_the_margin_without_actions(self):
        self.assertEqual(self.wait(50), 3000)
        self.assertEqual(self.activity.state, "herramienta")
        self.activity.last_byte = self.clock + 10 ** 6
        self.assertEqual(self.wait(5), 0)
        self.assertEqual(self.activity.state, "generando")

    def test_a_background_wait_lasts_four_hours(self):
        self.feed(**self.JOB)
        self.assertEqual(self.wait(200), 12000)
        # Al acabar la espera, el límite normal cuenta desde ese momento y no desde la última petición.
        self.feed(type="step_start", part={})
        self.wait(59)
        with self.assertRaisesRegex(Fault, "60 min"):
            self.wait(3)
        self.activity.last_request = self.clock
        self.feed(**self.JOB)
        with self.assertRaisesRegex(Fault, "más de 4 h"):
            self.wait(241)

    def test_other_events_keep_the_limit_of_a_tool(self):
        for event in (dict(type="background_wait", jobs=[]), dict(type="background_wait"),
                      dict(type="background_wait", jobs="sh_1")):
            with self.subTest(event=event):
                self.activity.last_request = self.clock
                self.feed(**event)
                self.assertIsNone(self.reply.waiting)
                with self.assertRaisesRegex(Fault, "60 min"):
                    self.wait(61)

    def test_a_receipt_keeps_the_current_limits(self):
        self.receipt()
        self.feed(**self.JOB)
        self.assertIsNone(self.reply.waiting)
        self.assertEqual(self.wait(39), 0)
        # El trabajo termina y el modelo abre otro paso: el recibo deja de ser lo último.
        self.feed(type="step_start", part={})
        self.assertEqual(self.wait(1), 60)
        self.feed(**self.JOB)
        self.assertIsNotNone(self.reply.waiting)

    def test_the_wait_does_not_count_for_the_session_relay(self):
        step = dict(type="step_finish", part=dict(reason="tool-calls"))
        self.clock += 30 * 60
        self.feed(**self.JOB)
        self.wait(120)
        self.feed(**step)
        self.clock += 89 * 60
        self.feed(**step)
        self.clock += 2 * 60
        with self.assertRaises(sandbox.Rotate):
            self.feed(**step)

    def test_a_sleeping_job_is_cut_after_fifteen_minutes(self):
        self.feed(**self.JOB)
        self.wait(1)
        self.busy = False
        self.wait(14)
        with self.assertRaisesRegex(Fault, "Sin actividad"):
            self.wait(2)

    def test_a_recent_boot_does_not_hide_a_stuck_tool(self):
        # El reloj monótono empieza en 0 al arrancar el equipo (SPEC-026 T001).
        self.clock = 300.0
        dog = sandbox.Watchdog(1, self.activity, 900)
        self.activity.last_byte = self.activity.last_request = self.clock - 99_999
        with self.assertRaisesRegex(Fault, "60 min"):
            dog.check(self.clock)


class ToolWork(unittest.TestCase):
    """Medida de CPU y margen sin acciones con procesos reales (SPEC-025 T001)."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def spend(self, name, script):
        """Tics medidos en un proceso con ese nombre tras ejecutar el guion."""
        shell = self.root / name
        shell.symlink_to("/bin/bash")
        with subprocess.Popen([shell, "-c", script + "; echo listo; read -r _"], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as process:
            self.assertEqual(process.stdout.readline(), b"listo\n")
            ticks = sandbox.cpu_ticks(process.pid)
            process.stdin.close()
        return ticks

    def test_only_the_tools_count(self):
        loop = "for ((i = 0; i < 300000; i++)); do :; done"
        self.assertGreater(self.spend("herramienta", loop), 5)
        self.assertEqual(self.spend("opencode", loop), 0)
        self.assertGreater(self.spend("breves", "for i in {1..20}; do python3 -c pass; done"), 5)

    def test_run_discounts_the_work_of_a_tool(self):
        command = ["sleep", "2"]
        activity = sandbox.Activity()
        self.assertEqual(sandbox.run(command, self.root / "a.log", threading.Event(), sandbox.Reply(10 ** 9),
                                     stagnant=0.5, activity=activity), 0)
        activity.last_byte = time.monotonic() + 100
        with self.assertRaisesRegex(Fault, "ninguna acción nueva"):
            sandbox.run(command, self.root / "b.log", threading.Event(), sandbox.Reply(10 ** 9),
                        stagnant=0.5, activity=activity)


class CheckLimits(Base):
    """Límites de una comprobación (SPEC-025 T002), reducidos a segundos."""

    def check(self, command, silence, cap):
        self.create()
        with patch("core.sandbox.CHECK_SILENCE", silence), patch("core.sandbox.CHECK_CAP", cap):
            sandbox.check(self.root / "uno", self.state / "limite.log", command, threading.Event())

    def test_periodic_output_may_exceed_the_silence_limit(self):
        self.check("for i in 1 2 3 4 5 6; do echo $i; sleep 0.5; done", 1.5, 60)
        with self.assertRaises(sandbox.CheckFailed):
            sandbox.check(self.root / "uno", self.state / "codigo.log", "echo salida; exit 3", threading.Event())

    def test_work_without_output_is_cut(self):
        with self.assertRaisesRegex(Fault, "sin salida nueva"):
            self.check("while :; do :; done", 1.5, 60)

    def test_endless_output_is_cut(self):
        with self.assertRaisesRegex(Fault, "supera el límite de"):
            self.check("while :; do echo x; sleep 0.2; done", 60, 1.5)

    def test_the_real_limits_and_their_reasons(self):
        self.create()
        with patch("core.sandbox.run", wraps=sandbox.run) as run:
            sandbox.check(self.root / "uno", self.state / "real.log", "true", threading.Event())
        self.assertEqual({k: run.call_args.kwargs[k] for k in ("idle", "stagnant", "total")},
                         dict(idle=900, stagnant=3600, total=8 * 3600))
        # Sin salida ni CPU se conserva el límite de inactividad, que llega antes que los otros dos.
        with self.assertRaisesRegex(Fault, "Sin actividad"):
            sandbox.run(["sleep", "8"], self.state / "idle.log", threading.Event(), idle=0.1, stagnant=5, total=5)
        clock = [1000.0]

        def jump(*args):
            clock[0] += self.step

        for self.step, silence, reason in ((3601, 3600, "lleva 60 min sin salida nueva"),
                                           (8 * 3600 + 1, 10 ** 6, "supera el límite de 8 h")):
            with (self.subTest(reason), patch("core.sandbox.time.monotonic", lambda: clock[0]),
                  patch.object(sandbox.Watchdog, "check", jump), self.assertRaisesRegex(Fault, reason)):
                sandbox.run(["sleep", "8"], self.state / "texto.log", threading.Event(),
                            stagnant=silence, total=sandbox.CHECK_CAP)


class SpecContract(Base):
    def test_documented_manifest_matches_agent_and_imports(self):
        guide = (BASE / "docs/reference/managed-sdd-contract.md").read_text()
        example = guide.split("```json\n", 1)[1].split("\n```", 1)[0]
        self.assertEqual(json.loads(example), json.loads(spec.SCHEMA))
        prompt = authoring.authoring_prompt(dict(name="Ejemplo", doc=dict(prompt="Crear un cronómetro")), DEFAULT, "OpenCode")
        self.assertIn(spec.SCHEMA, prompt)

        work = self.root / "ejemplo"
        repo(work)
        write_spec(work)  # Solo se aprovechan los documentos Markdown con sus secciones.
        (work / spec.MANIFEST).write_text(example)
        errors, warnings, _ = spec.validate(work)
        self.assertEqual((errors, warnings), ([], []))
        pid = self.o.change(
            dict(action="create", name="Ejemplo", mode="spec", location="existing", path=str(work), baseline=True)
        )
        p = self.item(pid)
        self.assertEqual(p["status"], "paused")
        self.assertEqual([t["id"] for t in p["tasks"]], ["T001", "AUDIT"])
        self.assertEqual(p["tasks"][-1]["deps"], ["T001"])

    def test_readme_manual_plan_examples(self):
        for name in ("README.md", "README.en.md"):
            with self.subTest(readme=name):
                snippets = (BASE / name).read_text().split("`")[1::2]
                examples = [s for s in snippets if s.startswith("custodia add ") and "--plan " in s]
                self.assertEqual(len(examples), 1)
                args = shlex.split(examples[0])
                data = sample(name)
                for key in ("mode", "goal", "check"):
                    data[key] = args[args.index("--" + key) + 1]
                plan = BASE / args[args.index("--plan") + 1]
                data["tasks"] = json.loads(plan.read_text())
                p = self.item(self.o.change(data))
                self.assertEqual(p["status"], "paused")
                self.assertEqual(len(p["tasks"]), 2)

    def test_valid_and_context(self):
        work = self.root / "s"
        repo(work)
        write_spec(work)
        errors, warnings, m = spec.validate(work)
        self.assertEqual(errors, [])
        rows = spec.tasks(m)
        self.assertEqual([r["id"] for r in rows], ["T001", "T002", "T003", "AUDIT"])
        self.assertEqual(rows[-1]["deps"], ["T001", "T002", "T003"])
        ctx = spec.context(work, rows[0])
        self.assertIn("RF-001 · Contar", ctx)
        self.assertNotIn("RF-002", ctx)
        self.assertIn("DEC-001", ctx)

    def test_errors(self):
        work = self.root / "s"
        repo(work)
        cases = [
            (dict(contract="otro"), "contract"),
            (dict(tasks=[dict(id="T001", title="a", requirements=["RF-009"], accept=["x"])]), "inexistente"),
            (dict(tasks=[dict(id="T001", title="a", requirements=["RF-001", "RF-002"], depends=["T002"], accept=["x"]),
                         dict(id="T002", title="b", requirements=[], depends=["T001"], accept=["x"])]), "Ciclo"),
            (dict(tasks=[dict(id="T001", title="a", requirements=["RF-001"], accept=["x"])]), "RF-002 no está cubierto"),
            (dict(tasks=[dict(id="T001", title="a", requirements=["RF-001", "RF-002"], accept=[])]), "accept"),
            (dict(tasks=[dict(id="T001", title="a", requirements=["RF-001", "RF-002"], accept=["x"], weight=12)]), "weight"),
            (dict(assets=[dict(path="../fuera.png", source="generated")]), "no válida"),
            (dict(assets=[dict(path="assets/x.png", source="generated")]), "no existe"),
            (dict(done={}), "done.definition"),
        ]
        for change, expected in cases:
            with self.subTest(expected=expected):
                write_spec(work, **change)
                errors, _, _ = spec.validate(work)
                self.assertTrue(any(expected in e for e in errors), errors)
        (work / "spec/custodia.json").write_text("{no json")
        self.assertTrue(spec.validate(work)[0])

    def test_dependency_scheduling_and_independent_work(self):
        work = self.root / "juego"
        repo(work)
        write_spec(work)
        git(work, "add", "-A")
        git(work, "commit", "-qm", "spec")
        pid = self.o.change(dict(action="create", name="Juego", mode="spec", location="existing", path=str(work)))
        p = self.item(pid)
        self.assertEqual((p["stage"], p["status"], len(p["tasks"])), ("build", "paused", 4))
        self.assertEqual(self.o.progress(p)["weight_total"], 2 + 3 + 1 + p["tasks"][-1]["weight"])
        self.o.change(dict(action="resume", id=pid))
        # Solo T001 y T003 pueden avanzar. T002 y la auditoría no ocultan la espera en el panel.
        due = now() + 600000
        p["tasks"][0]["retry"] = due
        self.assertEqual(self.o.snapshot()["projects"][0]["retry"], 0)
        p["tasks"][2]["retry"] = due + 1000
        self.assertEqual(self.o.snapshot()["projects"][0]["retry"], due)
        self.o.change(dict(action="now", id=pid))
        # T001 se bloquea: T002 depende de ella, T003 no.
        p = self.claim()
        self.assertEqual(p["active"], "T001")
        self.done(p, "HALT", "imposible")
        self.assertEqual(self.item(pid)["status"], "queued")
        p = self.claim()
        self.assertEqual(p["active"], "T003")
        self.done(p, "OK")
        p = self.claim()
        self.done(p, "OK")
        self.assertEqual(self.o.progress(self.item(pid))["weight_done"], 1)
        # Solo quedan T002 (depende de la bloqueada) y la auditoría: el proyecto se bloquea.
        self.assertEqual(self.item(pid)["status"], "blocked")
        self.o.change(dict(action="unblock", id=pid, task="T001"))
        self.o.change(dict(action="resume", id=pid))
        self.assertEqual(self.claim()["active"], "T001")

    def test_long_plan_progress_and_audit(self):
        work = self.root / "largo"
        repo(work)
        tasks = [dict(id=f"T{i:03}", title="Unidad", requirements=["RF-001", "RF-002"], weight=8,
                      accept=["listo"], done=True) for i in range(1, spec.LIMIT + 1)]
        tasks[-1].update(weight=1, done=False)
        write_spec(work, tasks=tasks)
        git(work, "add", "-A")
        git(work, "commit", "-qm", "spec")
        pid = self.o.change(dict(action="create", name="Largo", mode="spec", location="existing", path=str(work)))
        p = self.item(pid)
        audit = p["tasks"][-1]
        self.assertEqual(len(audit["deps"]), spec.LIMIT)
        self.assertEqual(audit["weight"], round((8 * (spec.LIMIT - 1) + 1) * 0.05))
        self.assertEqual([t["id"] for t in self.o.eligible(p)], [tasks[-1]["id"]])
        # Un plan manual muy largo tampoco debe alcanzar el 100 % por redondeo.
        plan = dict(p, mode="plan", tasks=p["tasks"][:-1])
        self.assertEqual(self.o.progress(plan)["percent"], 99.97)

    def test_audit_closes_project(self):
        work = self.root / "mini"
        repo(work)
        write_spec(work, tasks=[dict(id="T001", title="Base", requirements=["RF-001", "RF-002", "RNF-001"], accept=["a"])])
        git(work, "add", "-A")
        git(work, "commit", "-qm", "spec")
        pid = self.o.change(dict(action="create", name="Mini", mode="spec", location="existing", path=str(work)))
        self.o.change(dict(action="resume", id=pid))
        for expected in (("T001", "DEV"), ("T001", "QA"), ("AUDIT", "QA")):
            p = self.claim()
            self.assertEqual((p["active"], next(t for t in p["tasks"] if t["id"] == p["active"])["phase"]), expected)
            self.done(p, "OK")
        self.assertEqual(self.item(pid)["status"], "done")
        self.assertEqual(self.o.progress(self.item(pid))["percent"], 100)

    def test_docs_phase_with_fake_agent(self):
        work = self.root / "nuevo"
        calls = []

        def fake(agent, w, log, prompt, stop, home, session=None, images=False, **_):
            calls.append((agent, session, prompt, images))
            log.write_text("")
            if len(calls) == 1:
                write_spec(w, contract="mal")
            else:
                write_authored(w)
            return dict(result="OK", note="hecho", session="s-1", tokens_in=10, tokens_out=5)

        with patch("core.office.agents.run", side_effect=fake):
            self.o.clouds = dict(claude=True, codex=True)
            pid = self.o.change(dict(action="create", name="Nuevo", mode="spec", folder="nuevo", agent="codex", prompt="Un juego de cartas", start="1"))
            p = self.item(pid)
            self.assertEqual((p["stage"], p["doc"]["status"]), ("docs", "queued"))
            self.assertIsNone(self.o.claim("local"))
            self.assertTrue(self.o.cycle("cloud"))
            self.assertEqual(self.item(pid)["doc"]["status"], "invalid")
            self.assertTrue(self.o.cycle("cloud"))
            self.assertEqual(self.item(pid)["doc"]["review"], "pending")
            self.assertTrue(self.o.cycle("cloud"))
        p = self.item(pid)
        self.assertEqual((p["doc"]["status"], p["stage"], p["status"]), ("valid", "build", "paused"))
        self.assertIn("Un juego de cartas", calls[0][2])
        self.assertTrue(calls[0][3])
        self.assertEqual(calls[1][1], "s-1")
        self.assertIn("contract", calls[1][2])
        self.assertEqual(git(work, "status", "--porcelain"), "")
        self.assertIn("documentación SDD", git(work, "log", "-1", "--format=%s"))
        self.assertEqual(len(p["tasks"]), 4)

    def test_escalation_to_frontier(self):
        self.o.conf = dict(self.o.conf, escalate="claude")
        self.o.clouds = dict(claude=True, codex=False)
        pid = self.create()
        for _ in range(3):
            job(self.item(pid))["retry"] = 0
            p = self.claim()
            self.done(p, "ROTATE", "Relevo")
        self.assertEqual(self.item(pid)["assist"]["status"], "queued")
        self.assertIsNone(self.claim())

        def fake(agent, w, log, prompt, stop, home, session=None, **_):
            log.write_text("")
            (w / ".custodia/notas").mkdir(parents=True, exist_ok=True)
            (w / ".custodia/notas/T001.md").write_text("## Guía del supervisor\nHaz X")
            return dict(result="OK", note="guía", session="g")

        with patch("core.office.agents.run", side_effect=fake):
            self.assertTrue(self.o.cycle("cloud"))
        self.assertEqual(job(self.item(pid))["retry"], 0)
        self.assertIn("Guía del supervisor", notes(self.root / "uno", "T001"))
        self.assertEqual(self.claim()["id"], pid)


class WatchMode(Base):
    def test_watch_cycle(self):
        work = self.root / "propio"
        repo(work, {"AGENTS.md": "# Plan\n- [x] uno\n- [ ] dos\n"})
        pid = self.o.change(dict(action="create", name="Propio", mode="watch", location="existing", path=str(work),
                                 goal="Sigue AGENTS.md", progress="AGENTS.md"))
        self.o.change(dict(action="resume", id=pid))
        self.assertEqual(self.o.progress(self.item(pid))["percent"], 50)
        self.assertEqual(self.o.snapshot()["projects"][0]["progress"]["file"], dict(done=1, total=2))
        p = self.claim()
        self.assertIn("DONE", sandbox_receipt(p, self.o))
        self.done(p, "OK")
        self.assertEqual(job(self.item(pid))["phase"], "DEV")
        p = self.claim()
        self.done(p, "DONE", "todo")
        t = job(self.item(pid))
        self.assertEqual((t["phase"], t["audit"]), ("QA", True))
        p = self.claim()
        self.done(p, "OK")
        self.assertEqual(self.item(pid)["status"], "done")
        self.assertEqual(self.o.progress(self.item(pid))["percent"], 100)


def sandbox_receipt(p, office):
    from core.office import brief

    return brief(p, p["tasks"][0], True)


class Telemetry(unittest.TestCase):
    def test_rates_from_counters(self):
        m = telemetry.Meter()
        m.port = 1
        rows = [(0, 0, 0, 0), (1000, 1.0, 50, 1.0), (5000, 2.0, 80, 2.0)]
        with patch("core.telemetry.scrape", side_effect=[dict(prompt=a, prompt_s=b, decode=c, decode_s=d, busy=None) for a, b, c, d in rows]):
            for _ in rows:
                m.sample()
                time.sleep(0.01)
        snap = m.snapshot()
        self.assertEqual(snap["source"], "metrics")
        self.assertAlmostEqual(snap["now"]["prefill"], 2500.0)
        self.assertAlmostEqual(snap["now"]["decode"], 40.0)
        self.assertEqual(snap["tokens"], dict(input=5000, output=80))
        self.assertEqual(snap["busy_s"], dict(prefill=2, decode=2))
        self.assertGreaterEqual(snap["elapsed_s"], 0)
        self.assertGreaterEqual(snap["peak"]["prefill"], 2500)

    def test_stream_stats(self):
        s = telemetry.Stream(None)
        s.feed(b'data: {"choices":[{"delta":{"content":"h"}}]}\n')
        s.feed(b'data: {"usage":{"prompt_tokens":100,"completion_tokens":10},"timings":{"prompt_per_second":900.5,"predicted_per_second":55.2}}\n')
        st = s.stats()
        self.assertEqual((st["prompt"], st["completion"], st["prefill"], st["decode"]), (100, 10, 900.5, 55.2))

    def test_no_metrics_no_numbers(self):
        m = telemetry.Meter()
        m.port = 1
        with patch("core.telemetry.scrape", return_value=None):
            m.end(dict(prompt=500, completion=2))
            m.sample()
        self.assertIsNone(m.snapshot()["source"])
        self.assertNotIn("now", m.snapshot())
        self.assertEqual(m.snapshot()["tokens"], dict(input=500, output=2))

    def test_partial_and_old_request_measurements(self):
        m = telemetry.Meter()
        with patch("core.telemetry.time.monotonic", return_value=100):
            m.end(dict(decode=741.5, prefill=None))
            snap = m.snapshot()
        self.assertEqual(snap["source"], "requests")
        self.assertEqual(snap["request_count"], 1)
        self.assertTrue(snap["recent"])
        for k in ("now", "avg", "peak"):
            self.assertEqual(snap[k], dict(prefill=None, decode=741.5))
        with patch("core.telemetry.time.monotonic", return_value=106):
            self.assertFalse(m.snapshot()["recent"])
            m.end(dict(prefill=12600, decode=0))
        snap = m.snapshot()
        self.assertEqual(snap["now"], dict(prefill=12600, decode=0))
        self.assertEqual(snap["peak"]["decode"], 741.5)

    def test_engine_change_clears_previous_speed(self):
        m = telemetry.Meter()
        m.target("http://127.0.0.1:18080/v1")
        m.end(dict(prefill=9500, decode=580))
        row = dict(prompt=1000, prompt_s=1, decode=60, decode_s=1)
        with patch("core.telemetry.scrape", return_value=row):
            m.sample()
        self.assertTrue(m.snapshot()["history"])
        m.target("http://127.0.0.1:8080/v1")
        snap = m.snapshot()
        self.assertIsNone(snap["source"])
        self.assertNotIn("now", snap)
        self.assertEqual(snap["history"], [])


class SessionCap(unittest.TestCase):
    def test_long_session_rotates(self):
        r = sandbox.Reply(10**9)
        step = json.dumps(dict(type="step_finish", sessionID="s", part=dict(reason="tool-calls", tokens=dict(input=10, cache=dict(read=5000)))))
        r.feed(step)
        r.started -= sandbox.SESSION_CAP + 1
        with self.assertRaises(sandbox.Rotate):
            r.feed(step)


class CloudParsing(unittest.TestCase):
    def test_usage_limit_reset(self):
        r = agents.CloudReply("codex")
        r.feed(json.dumps(dict(type="turn.failed", error=dict(message="You've hit your usage limit. Try later or try again at Dec 13th, 2026 1:24 AM."))))
        self.assertTrue(r.limit)
        self.assertEqual(time.localtime(r.reset / 1000)[:5], (2026, 12, 13, 1, 24))
        self.assertEqual(agents.reset_time("sin hora"), 0)

    def test_agent_folders_hide_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, own = Path(tmp) / "home", Path(tmp) / "agent"
            home.mkdir(), own.mkdir()
            (home / ".claude/projects/-otro").mkdir(parents=True)
            for name in (".credentials.json", "settings.json", "history.jsonl"):
                (home / ".claude" / name).write_text("{}")
            (home / ".claude/plugins").mkdir()
            (home / ".claude.json").write_text(json.dumps(dict(projects={"/home/x/secreto": {}}, theme="dark")))
            (home / ".codex/sessions").mkdir(parents=True)
            for name in ("auth.json", "config.toml", "state_5.sqlite", "history.jsonl"):
                (home / ".codex" / name).write_text("x")
            binary = Path(tmp) / "bin/claude"
            binary.parent.mkdir()
            binary.write_text("")
            with patch.object(sandbox, "HOME", home), patch("shutil.which", return_value=str(binary)):
                cmd, env = sandbox.agent_mounts("claude", own)
                pairs = {(cmd[i], cmd[i + 2]): cmd[i + 1] for i in range(len(cmd) - 2) if cmd[i].startswith("--")}
                t = "/home/local/.claude/"
                self.assertEqual(pairs[("--bind", t + "projects")], str(own / ".claude-private/projects"))
                self.assertEqual(pairs[("--bind", t + "history.jsonl")], str(own / ".claude-private/history.jsonl"))
                self.assertEqual(pairs[("--ro-bind", t + "settings.json")], str(home / ".claude/settings.json"))
                self.assertEqual(pairs[("--ro-bind", t + "plugins")], str(home / ".claude/plugins"))
                self.assertNotIn(("--bind", t + ".credentials.json"), pairs)
                self.assertNotIn("secreto", (own / ".claude.json").read_text())
            codex = Path(tmp) / "lib/node_modules/@openai/codex/bin/codex.js"
            codex.parent.mkdir(parents=True)
            codex.write_text("")
            with patch.object(sandbox, "HOME", home), patch("shutil.which", side_effect=lambda x: str(codex) if x == "codex" else "/usr/bin/node"):
                cmd, env = sandbox.agent_mounts("codex", own)
                joined = " ".join(cmd)
                self.assertEqual(env["CODEX_HOME"], "/home/local/.codex")
                self.assertIn(f"--bind {own}/.codex-private /home/local/.codex", joined)
                self.assertIn(f"--bind {home}/.codex/auth.json /home/local/.codex/auth.json", joined)
                self.assertIn(f"--ro-bind {home}/.codex/config.toml", joined)
                self.assertNotIn("state_5.sqlite", joined)
                self.assertNotIn("sessions", joined)

    def test_claude(self):
        r = agents.CloudReply("claude")
        r.feed(json.dumps(dict(type="system", session_id="abc")))
        r.feed(json.dumps(dict(type="assistant", message=dict(content=[dict(type="tool_use", input={"command": "ls"})]))))
        r.feed(json.dumps(dict(type="result", subtype="success", is_error=False, result="Hecho", usage=dict(input_tokens=5, output_tokens=7))))
        self.assertEqual((r.session, r.ok, r.text, r.actions, r.tokens_out), ("abc", True, "Hecho", 1, 7))

    def test_codex(self):
        r = agents.CloudReply("codex")
        r.feed('{"type":"thread.started","thread_id":"t-1"}')
        r.feed('{"type":"item.started","item":{"type":"command_execution","command":"ls"}}')
        r.feed('{"type":"item.completed","item":{"type":"agent_message","text":"Listo"}}')
        r.feed('{"type":"turn.completed","usage":{"input_tokens":100,"cached_input_tokens":40,"output_tokens":9}}')
        self.assertEqual((r.session, r.ok, r.text, r.tokens_in), ("t-1", True, "Listo", 60))
        r.feed('{"type":"turn.failed","error":{"message":"You have hit your usage limit"}}')
        self.assertTrue(r.limit)

    def test_commands(self):
        self.assertIn("--dangerously-skip-permissions", agents.command("claude", "x"))
        self.assertEqual(agents.command("claude", "x", "s")[-3:], ["--resume", "s", "x"])
        codex = agents.command("codex", "x", "t", images=True)
        self.assertIn("workspace-write", codex)
        self.assertEqual(codex[-3:], ["resume", "t", "x"])


class Protocol(unittest.TestCase):
    def test_long_receipt_and_malformed_endings(self):
        r = sandbox.Reply(7000)
        r.finished = True
        r.text = "CUS|T001|OK|" + "a" * 1400
        self.assertEqual(r.result("T001"), ("OK", "a" * 1400))
        for final in ("Texto. CUS|T001|OK|listo", "CUS|T001|OK|" + "a" * 2100,
                      "CUS|T001|OK|listo CUS|T001|FAIL|duda", "CUS|T001|OK|listo\ndespués"):
            r.text = final
            with self.subTest(final=final[:20]), self.assertRaises(sandbox.Incomplete):
                r.result("T001")

    def test_long_response(self):
        reply = sandbox.Reply(7000)
        reply.feed(json.dumps(dict(type="text", part=dict(text="r" * 22000 + "\nCUS|T001|OK|revisión válida"))))
        reply.feed(json.dumps(dict(type="step_finish", part={"reason": "stop"})))
        self.assertEqual(reply.result("T001"), ("OK", "revisión válida"))

    def test_done_only_in_watch(self):
        r = sandbox.Reply(7000)
        r.feed(json.dumps(dict(type="text", text="CUS|W|DONE|todo terminado")))
        r.feed(json.dumps(dict(type="step_finish", reason="stop")))
        with self.assertRaises(sandbox.Incomplete):
            r.result("W")
        r.outcomes = ("OK", "DONE", "FAIL", "YIELD")
        self.assertEqual(r.result("W")[0], "DONE")

    def test_incomplete(self):
        r = sandbox.Reply(7000)
        r.feed(json.dumps(dict(type="text", text="CUS|T001|OK|listo")))
        with self.assertRaises(sandbox.Incomplete):
            r.result("T001")
        r.feed(json.dumps(dict(type="step_finish", reason="stop")))
        with self.assertRaises(sandbox.Incomplete):
            r.result("T002")

    def test_rotation(self):
        r = sandbox.Reply(7000)
        with self.assertRaises(sandbox.Rotate):
            r.feed(json.dumps(dict(type="step_finish", reason="tool-calls", tokens=dict(input=4000, cache=dict(read=3200)))))

    def test_repeat(self):
        r = sandbox.Reply(7000)
        with self.assertRaises(Fault):
            for _ in range(10):
                r.feed(json.dumps(dict(type="tool_use", part=dict(state=dict(input={"command": "echo"})))))

    def test_compaction(self):
        r = sandbox.Reply(200000)

        def step(n):
            part = dict(reason="tool-calls", tokens=dict(input=n))
            r.feed(json.dumps(dict(type="step_finish", sessionID="ses_x", part=part)))

        with self.assertRaises(sandbox.Rotate):
            for _ in range(sandbox.COMPACTIONS):
                step(150000)
                step(20000)
        self.assertEqual((r.compactions, r.session), (sandbox.COMPACTIONS, "ses_x"))
        with self.assertRaises(sandbox.Rotate):
            sandbox.Reply(7000).feed('{"type":"error","error":{"type":"compaction.failed"}}')

    def test_inference_error(self):
        with self.assertRaises(Fault):
            sandbox.Reply(7000).feed('{"type":"session.error"}')


class BrowserAPI(unittest.TestCase):
    def test_api_version(self):
        self.assertRegex(VERSION, r"^[0-9]+\.[0-9]+\.[0-9]+$")
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)
            office = Office(path, path / ".state", DEFAULT)
            with (
                patch.object(office, "snapshot", return_value={"projects": []}),
                LocalServer(office, 0) as server,
            ):
                thread = threading.Thread(target=server.serve_forever)
                thread.start()

                def responses(expected):
                    bodies = {}
                    for route in ("/api/state", "/api/ping"):
                        with self.subTest(route=route, version=expected):
                            conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
                            try:
                                conn.request("GET", route)
                                reply = conn.getresponse()
                                self.assertEqual(reply.status, 200)
                                body = json.loads(reply.read())
                            finally:
                                conn.close()
                            self.assertEqual(body.pop("version"), expected)
                            bodies[route] = body
                    return bodies

                try:
                    with patch("core.httpd.VERSION", "2.0.0"):
                        before = responses("2.0.0")
                    self.assertEqual(responses(VERSION), before)
                finally:
                    server.shutdown()
                    thread.join()

    def test_boundary(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name)
            with LocalServer(Office(path, path / ".state", DEFAULT), 0) as server:
                threading.Thread(target=server.serve_forever, daemon=True).start()

                def call(verb, url, h={}, body=None):
                    c = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
                    c.request(verb, url, json.dumps(body or sample("demo")) if verb == "POST" else None, h)
                    reply = c.getresponse()
                    data = reply.read()
                    c.close()
                    return reply.status if not body else (reply.status, json.loads(data))

                try:
                    self.assertEqual(call("GET", "/api/state"), 200)
                    self.assertEqual(call("GET", "/api/telemetry"), 200)
                    self.assertEqual(call("GET", "/api/state", {"Host": "otro"}), 403)
                    self.assertEqual(call("GET", "/../core/common.py"), 404)
                    self.assertEqual(call("GET", "/api/session?id=../../tmp"), 400)
                    h = {"Content-Type": "application/json"}
                    self.assertEqual(call("POST", "/api/action", h), 403)
                    h["X-Custodia"] = server.token
                    self.assertEqual(call("POST", "/api/action", dict(h, Origin="https://example.org")), 403)
                    self.assertEqual(call("POST", "/api/action", h), 200)
                    self.assertEqual(call("POST", "/api/action", h), 400)
                    status, body = call("POST", "/api/action", h, dict(action="inspect", path=str(Path.home() / ".ssh")))
                    self.assertEqual(status, 400)
                finally:
                    server.shutdown()


if __name__ == "__main__":
    unittest.main()
