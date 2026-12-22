"""Regresiones de la auditoría. Sin servicios reales ni perfiles personales."""

import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from test_core import Base, repo, sample, write_authored, write_spec

from core import agents, sandbox, spec
from core.common import BASE, DEFAULT, Fault, Occupied, git, lock, now
from core.office import Office, checkpoint, nudge, receipt_prompt


class CloudLimits(Base):
    def test_events_without_actions_are_cut_with_their_own_limit(self):
        """SPEC-025 T002: la nube conserva 60 min sin acciones aunque el agente emita eventos."""
        self.create()
        run = sandbox.run
        limits = []

        def short(*args, **kwargs):
            limits.append((kwargs["idle"], kwargs["stagnant"], kwargs.get("total")))
            return run(*args, **dict(kwargs, stagnant=1))

        noise = ["/bin/bash", "-c", "while :; do echo '{\"type\":\"system\"}'; sleep 0.1; done"]
        for agent in ("claude", "codex"):
            with (self.subTest(agent), patch("core.agents.sandbox.isolated", return_value=noise),
                  patch("core.agents.sandbox.run", side_effect=short)):
                out = agents.run(agent, self.root / "uno", self.state / f"{agent}.jsonl", "Encargo",
                                 threading.Event(), self.root / "home")
                self.assertEqual(out["result"], "RETRY")
                self.assertIn("ninguna acción nueva", out["note"])
        self.assertEqual(limits, [(1500, 3600, None)] * 2)


class Network(Base):
    """SPEC-027 FR-001: cada encargo del modelo local indica que tiene Internet."""

    def prompts(self, results):
        seen = []
        results = iter(results)

        def invoke(work, log, conf, prompt, key, *args, **kwargs):
            seen.append(prompt)
            step = next(results)
            return step(work) if callable(step) else step

        return seen, patch("core.office.sandbox.invoke", side_effect=invoke)

    def test_development_and_saved_session(self):
        pid = self.create()
        silent = dict(result="SILENT", session="ses_prueba", note="Sin recibo")
        seen, fake = self.prompts([silent, silent])
        with fake:
            self.assertTrue(self.o.cycle())
            task = self.item(pid)["tasks"][0]
            self.assertEqual((task["session"], bool(task["resume"])), ("ses_prueba", True))
            task["retry"] = 0
            self.assertTrue(self.o.cycle())
        self.assertIn("Desarrollador.", seen[0])
        self.assertNotIn("Desarrollador.", seen[1])
        for prompt in seen:
            self.assertIn("Tienes Internet", prompt)
            self.assertNotIn("No hay acceso a Internet", prompt)

    def test_local_documentation(self):
        self.o.change(dict(action="create", name="Plan", folder="plan", mode="spec",
                           agent="opencode", prompt="crear", start=True))

        def broken(work):
            return dict(result="OK", session="ses_doc")

        seen, fake = self.prompts([broken, broken])
        with fake:
            self.assertTrue(self.o.cycle())
            self.assertTrue(self.o.cycle())
        self.assertIn("PETICIÓN DEL USUARIO", seen[0])
        self.assertNotIn("PETICIÓN DEL USUARIO", seen[1])
        for prompt in seen:
            self.assertIn("Tienes Internet", prompt)
            self.assertNotIn("deja en /work las dependencias", prompt)

    def test_continuation_and_receipt(self):
        project = dict(name="Uno", mode="plan", goal="g", check="true", head="abc")
        for phase in ("DEV", "FIX", "QA"):
            task = dict(id="T001", title="t", accept="a", phase=phase, note="", check="true")
            with self.subTest(phase=phase):
                self.assertIn("Tienes Internet", nudge(project, task, "SILENT", ""))
                self.assertNotIn("Tienes Internet", nudge(project, task, "SILENT", "", False))
                self.assertNotIn("Internet", receipt_prompt(task, "OK"))


class Review(Base):
    def plan(self):
        self.work = self.root / "plan"
        repo(self.work)
        self.m = write_spec(self.work)
        self.pid = self.o.change(dict(action="create", name="Plan", mode="spec",
                                      location="existing", path=str(self.work), baseline=True))
        self.o.change(dict(action="resume", id=self.pid))
        for _ in range(7):
            self.done(self.claim(), "OK")
        self.assertEqual(self.item(self.pid)["status"], "done")

    def reread(self):
        (self.work / spec.MANIFEST).write_text(json.dumps(self.m))
        git(self.work, "add", "-A")
        git(self.work, "commit", "-qm", "cambio", "--allow-empty")
        self.o.change(dict(action="reload", id=self.pid))
        return self.item(self.pid)

    def test_agent_cannot_adopt(self):
        pid = self.o.change(dict(action="create", name="Plan", folder="plan", mode="spec",
                                 agent="opencode", prompt="crear", start=True))

        def author(work, *args):
            task = dict(id="T001", title="Base", requirements=["RF-001", "RF-002"], accept=["a"])
            doc = self.item(pid)["doc"]
            rejected = doc.get("errors") or doc.get("review")
            write_authored(work, tasks=[task if rejected else dict(task, done=True)])
            return dict(result="OK")

        with patch("core.office.sandbox.invoke", side_effect=author):
            self.assertTrue(self.o.cycle())
            p = self.item(pid)
            self.assertEqual((p["stage"], p["tasks"], len(p["doc"]["errors"])), ("docs", [], 1))
            self.assertIn('T001: retira "done": true', p["doc"]["errors"][0])
            self.assertTrue(self.o.cycle())
            self.assertTrue(self.o.cycle())
        p = self.item(pid)
        self.assertEqual((p["status"], self.o.progress(p)["percent"]), ("paused", 0))
        self.o.change(dict(action="resume", id=pid))
        q = self.claim()
        self.assertEqual((q["active"], q["tasks"][0]["phase"]), ("T001", "DEV"))
        self.done(q, "STOP")
        self.o.change(dict(action="pause", id=pid))
        self.o.change(dict(action="reload", id=pid))
        self.assertEqual(self.o.progress(p)["percent"], 0)

    def test_reload_dependencies_and_reaudit(self):
        self.plan()
        self.assertEqual(self.reread()["status"], "done")
        self.m["tasks"][0]["accept"] = ["Criterio cambiado"]
        self.m["tasks"].append(dict(id="T004", title="Otra", requirements=["RF-001"],
                                    accept=["b"], depends=["T003"], done=True))
        self.m["done"]["definition"] = "Alcance ampliado"
        self.reread()
        self.load()
        p = self.item(self.pid)
        self.assertEqual(p["status"], "paused")
        self.assertEqual([t["id"] for t in p["tasks"] if t["status"] == "done"], ["T003"])
        self.assertEqual(self.o.progress(p)["weight_done"], 1)
        self.o.change(dict(action="resume", id=self.pid))
        for tid in ("T001", "T001", "T002", "T002", "T004", "T004", "AUDIT"):
            q = self.claim()
            self.assertEqual(q["active"], tid)
            self.done(q, "OK")
        self.assertEqual(self.o.progress(p)["percent"], 100)

    def test_change_only_audit_or_requirement(self):
        self.plan()
        self.m["done"]["check"] = "test -s otro"
        p = self.reread()
        self.assertEqual([t["id"] for t in p["tasks"] if t["status"] != "done"], ["AUDIT"])
        self.o.change(dict(action="resume", id=self.pid))
        self.done(self.claim(), "OK")
        self.m["requirements"][1]["title"] = "Nuevo requisito"
        p = self.reread()
        self.assertEqual([t["id"] for t in p["tasks"] if t["status"] != "done"], ["T002", "AUDIT"])
        f = self.work / "spec/requirements.md"
        f.write_text(f.read_text().replace("Cuenta.", "Cuenta el doble."))
        self.assertEqual(self.reread()["tasks"][0]["status"], "pending")
        self.m["project"]["check"] = "test -s nuevo"
        self.assertEqual(self.o.progress(self.reread())["done"], 0)

    def test_legacy_review_survives_restart_until_reload(self):
        self.plan()
        for task in self.item(self.pid)["tasks"]:
            task.pop("fingerprint", None)
        self.o.persist()
        self.load()
        self.assertEqual(self.o.progress(self.item(self.pid))["percent"], 100)
        self.assertEqual(self.o.progress(self.reread())["percent"], 0)

    def test_adopt_then_assist_cannot_accept(self):
        work = self.root / "plan"
        repo(work)
        m = write_spec(work)
        m["tasks"][0]["done"] = True
        manifest = work / spec.MANIFEST
        manifest.write_text(json.dumps(m))
        pid = self.o.change(dict(action="create", name="Plan", mode="spec",
                                 location="existing", path=str(work), baseline=True))
        p = self.item(pid)
        self.assertIn("adopción", p["tasks"][0]["note"])
        self.o.change(dict(action="resume", id=pid))
        self.o.conf = dict(DEFAULT, escalate="claude")
        self.o.clouds["claude"] = True
        for _ in range(3):
            self.done(self.claim(), "ROTATE")
        self.assertEqual(p["assist"]["task"], "T002")

        def fake(*args, **kwargs):
            with self.assertRaises(Occupied), lock(work, False):
                pass
            for t in m["tasks"]:
                t["done"] = True
            m["tasks"][1]["accept"] = ["otro criterio"]
            manifest.write_text(json.dumps(m))
            dest = work / ".custodia/notas"
            dest.mkdir(parents=True, exist_ok=True)
            (dest / "T002.md").write_text("## Guía del supervisor\nComprueba la entrada.")
            return dict(result="OK")

        with patch("core.office.agents.run", side_effect=fake):
            self.assertTrue(self.o.cycle("cloud"))
        self.assertEqual(p["assist"]["status"], "done")
        self.assertIn("Guía del supervisor lista", p["events"][-1]["text"])
        self.assertEqual([x["id"] for x in p["tasks"] if x["status"] == "done"], ["T001"])
        self.assertTrue(p["tasks"][1]["escalated"])
        for _ in range(3):
            q = self.claim()
            self.assertEqual(q["active"], "T002")
            self.done(q, "ROTATE")
        self.assertIsNone(self.o.claim("cloud"))

    def test_identical_reload_preserves_review_in_progress(self):
        self.plan()
        self.m["tasks"][0]["accept"] = ["Revisar de nuevo"]
        p = self.reread()
        self.o.change(dict(action="resume", id=self.pid))
        self.done(self.claim(), "OK")
        self.o.change(dict(action="pause", id=self.pid))
        self.assertEqual(p["tasks"][0]["phase"], "QA")
        self.assertEqual(self.reread()["tasks"][0]["phase"], "QA")

    def test_inherited_check_leaves_independent_test_approved(self):
        self.plan()
        self.m["tasks"][2]["check"] = self.m["project"]["check"]
        self.assertEqual(self.reread()["status"], "done")
        self.m["project"]["check"] = "test -s otro"
        p = self.reread()
        self.assertEqual([x["id"] for x in p["tasks"] if x["status"] == "done"], ["T003"])
        self.assertEqual(p["tasks"][2]["check"], "test -s archivo")


class Coordination(Base):
    def test_process_exit_releases_directory(self):
        pid = self.create()
        other = self.create("otro")
        code = (
            "import sys\nfrom core.common import lock\n"
            "held = lock(sys.argv[1], False)\nheld.__enter__()\n"
            "print('ready', flush=True)\nsys.stdin.readline()\n"
        )
        with subprocess.Popen([sys.executable, "-c", code, self.item(pid)["path"]], cwd=BASE,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as child:
            try:
                self.assertEqual(child.stdout.readline().strip(), "ready")
                q = self.claim()
                self.assertEqual(q["id"], other)
                self.assertIsNone(self.claim())
                self.done(q, "STOP")
            finally:
                child.communicate(timeout=5)
        q = self.claim()
        self.assertEqual(q["id"], pid)
        self.done(q, "STOP")

    def test_lock_during_independent_check_qa_and_checkpoint(self):
        pid = self.create()
        work = Path(self.item(pid)["path"])
        calls = []

        def held(label):
            with self.assertRaises(Occupied), lock(work, False):
                pass
            calls.append(label)

        def invoke(target, *args):
            held("DEV" if target == work else "QA")
            if target == work:
                (target / "archivo").write_text("producto")
            return dict(result="OK")

        def save(*args):
            held("checkpoint")
            return checkpoint(*args)

        with (patch("core.office.sandbox.invoke", side_effect=invoke),
              patch("core.office.sandbox.check", side_effect=lambda *args: held("check")),
              patch("core.office.checkpoint", side_effect=save)):
            self.assertTrue(self.o.cycle())
            self.assertTrue(self.o.cycle())
        self.assertEqual(calls, ["DEV", "checkpoint", "check", "checkpoint", "QA", "check"])
        self.assertEqual(self.item(pid)["status"], "done")
        with lock(work, False):
            pass

    def test_repository_lock(self):
        nested = self.root / "projects"
        nested.mkdir()
        other = Office(nested, self.root / ".other", DEFAULT)
        other.engine = dict(ok=True)
        pid = self.create(parent=str(nested))
        data = dict(sample("other"), location="existing", path=str(nested / "uno"))
        first = self.claim()
        with self.assertRaises(Fault):
            other.change(data)
        self.done(first, "STOP")
        second = other.change(data)
        other.change(dict(action="resume", id=second))
        held = self.claim()
        self.assertIsNone(other.claim("local"))
        self.assertFalse(other.busy)
        self.assertEqual(other.items[0]["stats"]["sessions"], 0)
        self.done(held, "OK")
        q = other.claim("local")[1]
        self.assertIsNone(self.claim())
        other.finish(q, dict(result="FAIL"))
        self.assertEqual(self.claim()["id"], pid)

    def test_docs_cancel_and_retire(self):
        pid = self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                                 agent="opencode", prompt="crear", start=True))
        q = self.claim()
        self.o.change(dict(action="stopdocs", id=pid))
        with self.assertRaises(Occupied), lock(self.item(pid)["path"], False):
            pass
        for action in ("forget", "document", "reload"):
            with self.assertRaises(Fault):
                self.o.change(dict(action=action, id=pid))
        self.o.finish_docs(q, dict(result="STOP"))
        self.assertEqual(self.item(pid)["doc"]["status"], "draft")
        self.o.change(dict(action="forget", id=pid))
        self.o.finish_docs(q, dict(result="STOP"))
        self.assertFalse(self.o.busy or self.o.cancel)
        pid = self.create()
        self.assertEqual(self.claim()["id"], pid)

    def test_late_docs_result(self):
        pid = self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                                 agent="opencode", prompt="demo", start=True))
        q = self.claim()
        self.o.change(dict(action="stopdocs", id=pid))
        self.o.items.clear()  # Simula una ficha que ya no existe al recibir el resultado.
        self.o.finish_docs(q, dict(result="STOP"))
        self.assertFalse(self.o.busy or self.o.cancel)

    def test_restart_during_requested_docs_stop(self):
        pid = self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                                 agent="opencode", prompt="demo", start=True))
        q = self.claim()
        self.o.change(dict(action="stopdocs", id=pid))
        self.o.busy[pid]["lease"].close()
        self.load()
        self.assertEqual(self.item(pid)["doc"]["status"], "draft")
        self.assertIsNone(self.claim())
        self.o.change(dict(action="document", id=pid))
        current = self.claim()
        self.o.finish_docs(q, dict(result="STOP"))
        self.assertEqual(self.o.busy[pid]["log"], current["log"])
        self.o.finish_docs(current, dict(result="STOP"))


class Profiles(unittest.TestCase):
    def test_claude_invalid_profile(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / ".claude").mkdir()
            home = root / "agent"
            home.mkdir()
            state, copy = root / ".claude.json", home / ".claude.json"
            with patch.object(sandbox, "HOME", root), patch("shutil.which", return_value="/usr/bin/true"):
                state.write_text(json.dumps(dict(projects={"one": {}}, githubRepoPaths=["two"], theme="dark")))
                sandbox.agent_mounts("claude", home)
                self.assertEqual(json.loads(copy.read_text()), dict(theme="dark"))
                for bad in ('{"projects": "PRIVATE"', '["PRIVATE"]', 'null'):
                    state.write_text(bad)
                    copy.write_text("OLD")
                    with self.assertRaises(Fault) as ctx:
                        sandbox.agent_mounts("claude", home)
                    self.assertNotIn("PRIVATE", str(ctx.exception))
                    self.assertFalse(copy.exists())
                state.write_text("{}")
                with patch.object(Path, "read_text", side_effect=PermissionError("PRIVATE")):
                    with self.assertRaises(Fault):
                        sandbox.agent_mounts("claude", home)
                copy.write_text("OLD")
                state.unlink()
                sandbox.agent_mounts("claude", home)
                self.assertFalse(copy.exists())


class Actions(Base):
    def test_pause_during_discovery(self):
        pid = self.create()
        q = self.claim()
        entered, release = threading.Event(), threading.Event()

        def slow():
            entered.set()
            release.wait(5)
            return ["stale"]

        def discover():
            self.o.change(dict(action="discover"))

        with patch("core.providers.discover", side_effect=slow):
            probe = threading.Thread(target=discover)
            probe.start()
            self.assertTrue(entered.wait(2))
            pause = threading.Thread(target=self.o.change, args=(dict(action="pause", id=pid),))
            pause.start()
            try:
                pause.join(1)
                self.assertTrue(self.o.stopper(q).is_set())
                with patch("core.providers.discover", return_value=["recent"]):
                    discover()
            finally:
                release.set()
                probe.join()
                pause.join()
        self.assertEqual(self.o.models, ["recent"])
        self.done(q, "STOP")
        self.assertEqual(self.item(pid)["status"], "paused")

    def test_atomic_edit(self):
        pid = self.create(queued=False)
        self.o.change(dict(action="append", id=pid, tasks=[dict(title="Segunda", accept="b")]))
        data = dict(action="edit", id=pid, check="test -s otro", accept="B")
        old = json.loads(self.o.file.read_text())
        for fields in (dict(task="T999"), {}, dict(task="T002"), dict(task="T001", accept="")):
            with self.assertRaises(Fault):
                self.o.change(dict(data, **fields))
            self.assertEqual(self.o.items, old)
            self.o.change(dict(action="refresh"))
            self.assertEqual(json.loads(self.o.file.read_text()), old)
        self.o.change(dict(data, task="T001"))
        with self.assertRaises(Fault):
            self.o.change(dict(data, task="T001", revision="0", accept="Obsoleto"))
        self.load()
        task = self.item(pid)["tasks"][0]
        self.assertEqual((task["accept"], task["check"]), ("B", "test -s otro"))

    def test_change_docs_agent_and_extra(self):
        self.o.clouds = dict(claude=False, codex=True)
        with self.assertRaises(Fault):
            self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                               agent="claude", prompt="petición inicial", start=True))
        self.assertFalse((self.root / "doc").exists())
        pid = self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                                 agent="opencode", prompt="petición inicial", start=True))
        doc = self.item(pid)["doc"]
        q = self.claim()
        self.o.finish_docs(q, dict(result="OK", session="prev", errors=["falta archivo"]))
        self.o.change(dict(action="stopdocs", id=pid))
        self.o.change(dict(action="document", id=pid, extra="soporte regional"))
        prompts = []

        def fake(work, log, conf, message, *args):
            prompts.append(message)
            return dict(result="OK", session="prev")

        with patch("core.office.sandbox.invoke", side_effect=fake):
            self.o.cycle()
            self.o.cycle()
        self.assertIn("falta archivo", prompts[0])
        self.assertEqual(prompts[0].count("soporte regional"), 1)
        self.assertNotIn("soporte regional", prompts[1])
        self.o.change(dict(action="stopdocs", id=pid))
        before = dict(doc)
        with self.assertRaises(Fault):
            self.o.change(dict(action="document", id=pid, agent="claude", extra="inválido"))
        self.assertEqual(doc, before)
        self.o.change(dict(action="document", id=pid, agent="codex"))
        self.assertIsNone(doc["session"])
        with patch("core.office.agents.run", return_value=dict(result="LIMIT", session="second")) as run:
            self.o.cycle("cloud")
            self.assertIn("petición inicial", run.call_args.args[3])
            self.assertEqual(run.call_args.args[3].count("soporte regional"), 1)
        self.assertGreater(doc["retry"], 0)
        self.o.change(dict(action="document", id=pid, agent="opencode"))
        self.assertEqual((doc["session"], doc["agent"], doc["retry"]), (None, "opencode", 0))

    def test_visible_queue(self):
        a = self.create()
        b = self.create("pausa", queued=False)
        c = self.create("otro")
        d = self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                               agent="opencode", prompt="demo", start=True))

        def move(pid, action, order):
            self.o.change(dict(action=action, id=pid))
            self.assertEqual([x["id"] for x in self.o.items], order)

        move(a, "down", [c, b, a, d])
        move(d, "first", [d, b, c, a])
        q = self.claim()
        self.assertEqual(q["id"], d)
        move(a, "up", [d, b, a, c])
        for pid in (b, d):
            with self.assertRaises(Fault):
                self.o.change(dict(action="first", id=pid))
        self.o.finish_docs(q, dict(result="STOP"))
        self.load()
        self.assertEqual([x["id"] for x in self.o.items], [d, b, a, c])
        self.assertEqual(self.item(b)["status"], "paused")

    def test_invalid_lists_leave_plan_unchanged(self):
        work = self.root / "plan"
        repo(work)
        write_spec(work)
        pid = self.o.change(dict(action="create", mode="spec", name="Plan", location="existing",
                                 path=str(work), baseline=True))
        before = json.loads(self.o.file.read_text())
        for key in ("assets", "milestones", "decisions", "tasks", "requirements",
                    "tasks.files", "tasks.depends", "tasks.decisions", "tasks.requirements", "tasks.milestone"):
            for bad in (1, [{}], [[]]):
                with self.subTest(key=key, bad=bad):
                    m = write_spec(work)
                    if "." in key:
                        m["tasks"][0][key.split(".")[1]] = bad
                    else:
                        m[key] = bad
                    (work / spec.MANIFEST).write_text(json.dumps(m))
                    self.assertIn(key.split(".")[-1], " ".join(spec.validate(work)[0]))
                    with self.assertRaises(Fault):
                        self.o.change(dict(action="reload", id=pid))
                    self.assertEqual(self.o.items, before)
                    self.assertEqual(json.loads(self.o.file.read_text()), before)

    def test_malformed_manifest_can_be_corrected_in_session(self):
        pid = self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec",
                                 agent="opencode", prompt="demo", start=True))
        prompts = []

        def fake(work, log, conf, message, *args):
            prompts.append(message)
            if len(prompts) == 1:
                write_spec(work, assets=1)
            else:
                write_authored(work)
            return dict(result="OK", session="one")

        with patch("core.office.sandbox.invoke", side_effect=fake):
            self.o.cycle()
            self.assertEqual(self.item(pid)["doc"]["status"], "invalid")
            self.o.cycle()
            self.o.cycle()
        self.assertIn("assets", prompts[1])
        self.assertEqual(self.item(pid)["doc"]["status"], "valid")
        self.assertEqual(self.item(pid)["status"], "paused")


class Escalation(Base):
    def escalate(self):
        self.o.conf = dict(DEFAULT, escalate="claude")
        self.o.clouds["claude"] = True
        pid = self.create()
        for _ in range(3):
            self.done(self.claim(), "ROTATE")
        return self.item(pid)

    def test_limit_no_false_success(self):
        p = self.escalate()
        q = self.o.claim("cloud")[1]
        reset = now() + 180_000
        self.o.finish_assist(q, dict(result="LIMIT", note="Sin cuota", reset=reset))
        self.assertEqual(p["tasks"][0]["retry"], reset + 60_000)
        self.assertEqual(p["assist"]["status"], "limit")
        self.assertIn("cuota", p["events"][-1]["text"].lower())
        self.assertIsNone(self.claim())
        self.assertIsNone(self.o.claim("cloud"))

    def test_empty_guide(self):
        p = self.escalate()
        with patch("core.office.agents.run", return_value=dict(result="OK", note="listo")):
            self.o.cycle("cloud")
        self.assertEqual(p["assist"]["status"], "failed")
        self.assertIsNone(self.claim())
        self.assertIsNone(self.o.claim("cloud"))
        self.assertNotIn("Guía del supervisor lista", p["events"][-1]["text"])

    def test_existing_guide_does_not_count_twice(self):
        p = self.escalate()
        path = Path(p["path"]) / ".custodia/notas/T001.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("## Guía del supervisor\nNota anterior.")

        def fake(*args, **kwargs):
            path.write_text(path.read_text() + "\n## Otro título\nCambios ajenos.")
            return dict(result="OK")

        with patch("core.office.agents.run", side_effect=fake):
            self.o.cycle("cloud")
        self.assertEqual(p["assist"]["status"], "failed")
        self.assertIsNone(self.claim())

    def test_assist_halt(self):
        p = self.escalate()
        q = self.o.claim("cloud")[1]
        self.o.finish_assist(q, dict(result="HALT", note="HEAD cambiado"))
        self.assertEqual((p["status"], p["tasks"][0]["status"]), ("blocked", "blocked"))
        self.assertIn("HEAD cambiado", p["events"][-2]["text"])

    def test_assist_stopped(self):
        p = self.escalate()
        q = self.o.claim("cloud")[1]
        self.o.change(dict(action="pause", id=p["id"]))
        self.o.finish_assist(q, dict(result="STOP"))
        self.assertEqual(p["status"], "paused")
        self.o.change(dict(action="resume", id=p["id"]))
        self.assertIsNone(self.o.claim("cloud"))
        self.assertIsNotNone(self.claim())

    def test_assist_retry(self):
        p = self.escalate()
        q = self.o.claim("cloud")[1]
        self.o.finish_assist(q, dict(result="RETRY", note="Error temporal"))
        self.assertEqual(p["assist"]["status"], "failed")
        self.assertIsNone(self.claim())
        self.assertIsNone(self.o.claim("cloud"))
        self.assertIn("Error temporal", p["events"][-1]["text"])

    def test_pause_survives_assist_results_and_restart(self):
        for result, expected in (("OK", "done"), ("RETRY", "failed"), ("LIMIT", "limit"), ("STOP", "stopped")):
            with self.subTest(result=result), tempfile.TemporaryDirectory() as name:
                root = Path(name)
                self.o = Office(root, root / ".state", DEFAULT)
                self.o.engine = dict(ok=True)
                p = self.escalate()
                q = self.o.claim("cloud")[1]
                self.o.change(dict(action="pause", id=p["id"]))
                self.o.finish_assist(q, dict(result=result, guide=result == "OK"))
                restarted = Office(root, root / ".state", DEFAULT)
                after = restarted.items[0]
                self.assertEqual((after["status"], after["assist"]["status"]), ("paused", expected))
                self.assertIsNone(restarted.claim("cloud"))
                self.assertEqual(after["tasks"][0]["retry"] > now(), result in ("LIMIT", "RETRY"))



class Measurements(Base):
    def test_model_change_before_gateway_starts(self):
        pid = self.create()
        q = self.claim()
        meter = self.o.meter
        self.o.change(dict(action="configure", model="ninfer/otro"))

        def fake(target, path, conf, *args):
            self.assertEqual(conf["model"], DEFAULT["model"])
            activity = args[-2]
            row = dict(prompt=4, completion=6, prefill=7000, decode=300)
            meter.begin(activity.period)
            meter.byte(activity.period)
            meter.end(row, activity.period)
            activity.count(row)
            return dict(result="STOP", tokens_in=activity.tokens_in, tokens_out=activity.tokens_out)

        with patch("core.office.sandbox.invoke", side_effect=fake):
            self.o.finish(q, self.o.execute(q))
        self.assertEqual(self.item(pid)["stats"]["tokens_out"], 6)
        self.assertEqual(self.item(pid)["stats"]["inference"]["decode"]["peak"], 300)
        self.assertNotIn("tokens", meter.snapshot())
        self.assertFalse(meter.snapshot()["streaming"])

    def test_inflight_engine_change(self):
        meter = self.o.meter
        a, b = DEFAULT["endpoint"], "http://127.0.0.1:23456/v1"
        old = meter.begin()
        meter.byte(old)
        meter.target(b)
        current = meter.begin()
        activity = sandbox.Activity()
        row = dict(prompt=18, completion=9, prefill=7000, decode=300)
        meter.byte(old)
        meter.end(row, old)
        activity.count(row)
        snap = meter.snapshot()
        self.assertEqual((snap["flight"], snap["streaming"], snap["source"]), (1, False, None))
        self.assertEqual(activity.tokens_out, 9)
        meter.end(dict(prompt=7, completion=3, decode=20), current)
        self.assertEqual(meter.snapshot()["peak"]["decode"], 20)
        meter.target(a)
        meter.end(row, old)
        self.assertNotIn("tokens", meter.snapshot())
        self.assertFalse(meter.snapshot()["streaming"])

    def test_stale_scrape(self):
        def switch(port):
            self.o.meter.target("http://127.0.0.1:23456/v1")
            self.o.meter.target(DEFAULT["endpoint"], DEFAULT["model"])
            return dict(prompt=10, prompt_s=1, decode=8, decode_s=1)

        with patch("core.telemetry.scrape", side_effect=switch):
            self.o.meter.sample()
        self.assertFalse(self.o.meter.snapshot()["history"])
