"""Ampliaciones, repaso de la documentación, cancelación e hitos (SPEC-028)."""

import json
import unittest
from unittest.mock import patch

from test_core import Base, repo, sample, section, write_authored, write_spec

from core import spec
from core.common import Fault, git
from core.office import DOC_ATTEMPTS

STASHED = "borrador de la ampliación"


class Phase(Base):
    def setUp(self):
        super().setUp()
        self.o.clouds = dict(claude=True, codex=True)
        self.calls = []

    def author(self, pid, *steps, agent="codex"):
        """Ejecuta una sesión simulada por paso: (resultado, función que escribe en el repositorio)."""
        for result, write in steps:
            def fake(name, work, log, prompt, stop, home, session=None, images=False, **_):
                self.calls.append(dict(agent=name, prompt=prompt, session=session))
                if write:
                    write(work)
                return dict(result=result, note="nota", session="s-" + name, tokens_in=1, tokens_out=1)

            with patch("core.office.agents.run", side_effect=fake):
                self.item(pid)["doc"]["retry"] = 0
                self.assertTrue(self.o.cycle("cloud"))
        return self.item(pid)

    def new(self, **extra):
        return self.o.change(dict(action="create", name="Doc", folder="doc", mode="spec", agent="codex",
                                  prompt="Crear un contador", start=True) | extra)

    def spec_project(self, done=("T001",)):
        self.work = self.root / "plan"
        repo(self.work, {"main.py": "print()\n"})
        self.m = write_spec(self.work)
        pid = self.o.change(dict(action="create", name="Plan", mode="spec", location="existing",
                                 path=str(self.work), baseline=True))
        for t in self.item(pid)["tasks"]:
            if t["id"] in done:
                t.update(status="done", phase="QA")
        return pid

    def add_feature(self, work, tid="T004", rid="RF-003", extra="", depends="T001"):
        m = json.loads((work / spec.MANIFEST).read_text())
        m["requirements"].append(dict(id=rid, title="Tope", priority="must"))
        m["milestones"].append(dict(id="M2", title="Tope"))
        m["tasks"].append(dict(id=tid, title="Tope", requirements=[rid], decisions=["DEC-001"], milestone="M2", weight=2,
                               files=["tope.py"], accept=["Se detiene en 99."], check="test -s tope.py", depends=[depends]))
        for name, text in ((spec.DOCS["requirements"], f"\n### {rid} · Tope\n{extra}\nSe detiene en 99.\n"),
                           (spec.DOCS["tasks"], "\n" + section(tid, "Tope")),
                           (spec.DOCS["overview"], "\n## Supuestos\n- El tope es 99.\n")):
            path = work / name
            path.write_text(path.read_text() + text)
        (work / spec.MANIFEST).write_text(json.dumps(m))

    def extend(self, pid, **extra):
        return self.o.change(dict(action="extend", id=pid, agent="codex", prompt="Añade un tope") | extra)


class Create(Phase):
    def test_kind_depends_on_the_code(self):
        for name, files, kind in (("juego", {"main.py": "x"}, "feature"), ("notas", {"idea.md": "x", "a.png": "x"}, "new")):
            repo(self.root / name, files)
            pid = self.o.change(dict(action="create", name=name, mode="spec", location="existing", agent="codex",
                                     path=str(self.root / name), prompt="Algo", stack=" Godot 4 ", style=""))
            doc = self.item(pid)["doc"]
            self.assertEqual((doc["kind"], doc["details"], doc["status"]), (kind, dict(stack="Godot 4"), "draft"))
        with self.assertRaises(Fault):
            self.new(must="x" * 4001)
        self.assertFalse((self.root / "doc").exists())

    def test_adopted_manifest_keeps_only_its_marks(self):
        work = self.root / "plan"
        repo(work, {"main.py": "x"})
        m = write_spec(work)
        m["tasks"][0]["done"] = True
        (work / spec.MANIFEST).write_text(json.dumps(m))
        pid = self.o.change(dict(action="create", name="Plan", mode="spec", location="existing", path=str(work), agent="codex",
                                 prompt="Tope", baseline=True, start=True))
        doc = self.item(pid)["doc"]
        self.assertEqual((doc["base"]["marked"], list(doc["base"]["done"]), doc["adopt"]), (["T001"], ["T001"], True))

        def cheat(work):
            self.add_feature(work)
            m = json.loads((work / spec.MANIFEST).read_text())
            m["tasks"][1]["done"] = True
            (work / spec.MANIFEST).write_text(json.dumps(m))

        def honest(work):
            m = json.loads((work / spec.MANIFEST).read_text())
            m["tasks"][1].pop("done", None)
            (work / spec.MANIFEST).write_text(json.dumps(m))

        def forget(work):
            honest(work)
            m = json.loads((work / spec.MANIFEST).read_text())
            m["tasks"][0].pop("done")
            (work / spec.MANIFEST).write_text(json.dumps(m))

        def restore(work):
            m = json.loads((work / spec.MANIFEST).read_text())
            m["tasks"][0]["done"] = True
            (work / spec.MANIFEST).write_text(json.dumps(m))

        p = self.author(pid, ("OK", cheat))
        self.assertIn("T002", p["doc"]["errors"][0])
        p = self.author(pid, ("OK", forget))
        self.assertTrue(p["doc"]["errors"][0].startswith('T001: recupera "done": true'))
        p = self.author(pid, ("OK", restore))
        self.assertEqual(p["doc"]["errors"], [])
        p = self.author(pid, ("OK", None))
        self.assertEqual([t["id"] for t in p["tasks"] if t["status"] == "done"], ["T001"])

    def test_inspect(self):
        folder = self.root / "suelta"
        folder.mkdir()
        (folder / "a.py").write_text("x")
        self.assertEqual(self.o.change(dict(action="inspect", path=str(folder)))["survey"],
                         dict(files=1, code=1, tests=0, languages=[("Python", 1)]))
        repo(self.root / "git", {"a.py": "x"})
        (self.root / "git/b.ts").write_text("x")
        found = self.o.change(dict(action="inspect", path=str(self.root / "git")))
        self.assertEqual((found["dirty"], found["survey"]["files"], len(found["survey"]["languages"])), (True, 2, 2))
        (self.root / "vacia").mkdir()
        for name, empty in (("vacia", True), ("suelta", False)):
            self.assertIs(self.o.change(dict(action="inspect", path=str(self.root / name)))["empty"], empty)
        pid = self.create()
        found = self.o.change(dict(action="inspect", id=pid))
        self.assertEqual((found["path"], found["dirty"]), (self.item(pid)["path"], False))
        for bad in (dict(id="otro"), dict(path=self.item(pid)["path"]), {}):
            with self.assertRaises(Fault):
                self.o.change(dict(action="inspect", **bad))


class TwoPasses(Phase):
    def test_import_waits_for_the_review(self):
        pid = self.new()
        head = self.item(pid)["head"]
        p = self.author(pid, ("OK", write_authored))
        self.assertEqual((p["stage"], p["tasks"], p["doc"]["status"], p["doc"]["review"], p["doc"].get("attempts")),
                         ("docs", [], "queued", "pending", 0))
        self.assertEqual(git(self.root / "doc", "rev-parse", "HEAD"), head)
        p = self.author(pid, ("OK", None))
        self.assertIn("REPASO FINAL", self.calls[1]["prompt"])
        self.assertNotIn("PETICIÓN DEL USUARIO", self.calls[1]["prompt"])
        self.assertEqual(self.calls[1]["session"], "s-codex")
        self.assertEqual((p["stage"], p["status"], p["doc"]["status"], p["doc"]["review"]), ("build", "paused", "valid", "passed"))
        self.assertEqual(p["doc"]["summary"], dict(requirements=3, decisions=1, milestones=1, tasks=3))
        self.assertIn("ya está instalado", p["doc"]["assumptions"])
        self.assertEqual(git(self.root / "doc", "rev-list", "--count", f"{head}..HEAD"), "1")
        self.assertIsNone(self.claim())
        self.o.change(dict(action="resume", id=pid))
        self.assertEqual(self.claim()["active"], "T001")

    def test_interrupted_reviews_are_repeated(self):
        pid = self.new()
        self.author(pid, ("OK", write_authored))
        for result, status, attempts in (("LIMIT", "queued", 0), ("RETRY", "invalid", 1), ("SILENT", "invalid", 2)):
            p = self.author(pid, (result, None))
            self.assertEqual((p["stage"], p["doc"]["status"], p["doc"]["review"], p["doc"]["errors"], p["doc"]["attempts"]),
                             ("docs", status, "pending", [], attempts))
            self.assertEqual(p["doc"].get("retry", 0) > 0, result != "SILENT")
            self.assertIn("REPASO FINAL", self.calls[-1]["prompt"])
        p = self.author(pid, ("OK", lambda w: (w / "spec/tasks.md").write_text("# Tareas\nPor decidir\n" * 9)))
        self.assertEqual((p["stage"], p["doc"]["review"]), ("docs", "passed"))
        p = self.author(pid, ("OK", write_authored))
        self.assertIn("encontró estos problemas", self.calls[-1]["prompt"])
        self.assertNotIn("REPASO FINAL", self.calls[-1]["prompt"])
        self.assertEqual((p["stage"], p["doc"]["status"]), ("build", "valid"))

    def test_first_pass_cut_by_the_quota(self):
        pid = self.new()
        p = self.author(pid, ("LIMIT", write_authored))
        self.assertEqual((p["doc"]["status"], p["doc"]["review"], p["doc"]["attempts"]), ("queued", "pending", 0))
        self.assertGreater(p["doc"]["retry"], 0)

    def test_new_agent_reviews_with_the_whole_request(self):
        pid = self.new()
        self.author(pid, ("OK", write_authored))
        self.o.change(dict(action="document", id=pid, agent="claude", extra="Usa azul"))
        p = self.author(pid, ("OK", None))
        call = self.calls[-1]
        self.assertEqual((call["agent"], call["session"]), ("claude", None))
        for text in ("PETICIÓN DEL USUARIO", "REPASO FINAL", "Usa azul"):
            self.assertIn(text, call["prompt"])
        self.assertEqual(p["doc"]["status"], "valid")

    def test_documentation_validated_by_a_previous_version(self):
        pid = self.new()
        p = self.author(pid, ("OK", write_authored), ("OK", None))
        for key in ("kind", "details", "review", "summary", "assumptions"):
            p["doc"].pop(key)
        p.pop("milestones")
        self.o.persist()
        self.load()
        self.o.clouds = dict(claude=True, codex=True)
        self.assertFalse(self.o.cycle("cloud"))
        self.assertEqual(self.o.progress(self.item(pid))["milestones"], [])
        self.o.change(dict(action="resume", id=pid))
        self.assertEqual(self.claim()["active"], "T001")

    def test_attempts_are_limited(self):
        pid = self.new()
        for _ in range(DOC_ATTEMPTS):
            p = self.author(pid, ("OK", None))
        self.assertEqual((p["doc"]["status"], p["doc"]["attempts"]), ("failed", DOC_ATTEMPTS))

    def test_saved_state_from_previous_versions(self):
        for status, errors in (("queued", []), ("invalid", ["falta algo"]), ("running", [])):
            with self.subTest(status):
                pid = self.new(name=status, folder=status)
                doc = self.item(pid)["doc"]
                for key in ("kind", "details"):
                    doc.pop(key)
                doc.update(status=status, errors=errors, session="s-codex")
                for t in self.item(pid)["tasks"]:
                    t.pop("milestone")
                self.o.persist()
                self.load()
                self.o.clouds = dict(claude=True, codex=True)
                p = self.author(pid, ("OK", write_authored), ("OK", None))
                self.assertEqual((p["doc"]["status"], p["status"]), ("valid", "paused"))


class Extend(Phase):
    def test_keeps_approved_tasks(self):
        pid = self.spec_project()
        self.extend(pid, avoid="No tocar el menú")
        p = self.item(pid)
        self.assertEqual((p["stage"], p["mode"], len(p["tasks"]), p["status"]), ("docs", "spec", 4, "paused"))
        p = self.author(pid, ("OK", self.add_feature))
        for text in ("AMPLIAR un producto", "REPOSITORIO ACTUAL", "T001 · completada", "T004", "No tocar el menú"):
            self.assertIn(text, self.calls[0]["prompt"])
        p = self.author(pid, ("OK", None))
        self.assertEqual({t["id"]: t["status"] for t in p["tasks"]},
                         dict(T001="done", T002="pending", T003="pending", T004="pending", AUDIT="pending"))
        self.assertEqual((p["stage"], p["status"]), ("build", "paused"))
        self.assertNotIn("previous", p["doc"])

    def test_a_new_plan_waits_for_the_user(self):
        """`begun` distingue Reanudar de Poner en cola: solo cuenta la autorización del plan actual."""
        pid = self.spec_project()
        self.assertNotIn("begun", self.item(pid))
        self.o.change(dict(action="resume", id=pid))
        self.assertTrue(self.item(pid)["begun"])
        self.o.change(dict(action="pause", id=pid))
        self.assertTrue(self.o.snapshot()["projects"][0]["begun"])
        self.extend(pid)
        self.author(pid, ("OK", None))
        self.assertTrue(self.item(pid)["begun"], "una documentación rechazada no cambia el plan")
        self.o.change(dict(action="discard", id=pid))
        self.assertTrue(self.item(pid)["begun"])
        self.extend(pid)
        self.author(pid, ("OK", self.add_feature), ("OK", None))
        self.assertEqual((self.item(pid)["stage"], self.item(pid)["status"]), ("build", "paused"))
        self.assertNotIn("begun", self.item(pid))

    def test_finished_project_goes_back_to_work(self):
        pid = self.spec_project(done=("T001", "T002", "T003", "AUDIT"))
        self.item(pid)["status"] = "done"
        self.extend(pid)
        p = self.author(pid, ("OK", self.add_feature), ("OK", None))
        self.assertEqual(p["status"], "paused")
        self.assertEqual([t["id"] for t in p["tasks"] if t["status"] != "done"], ["T004", "AUDIT"])
        self.assertIsNone(self.claim())

    def test_changing_approved_work_is_rejected(self):
        pid = self.spec_project()
        self.extend(pid)

        def rewrite(work):
            self.add_feature(work)
            m = json.loads((work / spec.MANIFEST).read_text())
            m["tasks"][0]["accept"] = ["Otra cosa"]
            (work / spec.MANIFEST).write_text(json.dumps(m))

        p = self.author(pid, ("OK", rewrite))
        self.assertTrue(p["doc"]["errors"][0].startswith("T001 ya está completada"))

    def test_only_from_a_stopped_project(self):
        pid = self.create()
        with self.assertRaises(Fault):
            self.extend(pid)
        q = self.claim()
        with self.assertRaises(Fault):
            self.extend(pid)
        self.done(q, "STOP")
        self.o.change(dict(action="pause", id=pid))
        p = self.item(pid)
        for bad in (dict(agent="otro"), dict(prompt=" "), dict(style="x" * 4001)):
            with self.subTest(bad=list(bad)), self.assertRaises(Fault):
                self.extend(pid, **bad)
        self.o.clouds = dict(claude=True, codex=False)
        with self.assertRaises(Fault):
            self.extend(pid)
        self.o.clouds = dict(claude=True, codex=True)
        p["assist"] = dict(task="T001", status="queued", agent="claude")
        with self.assertRaises(Fault):
            self.extend(pid)
        p.pop("assist")
        (self.root / "uno/suelto.txt").write_text("x")
        with self.assertRaises(Fault):
            self.extend(pid)
        self.assertEqual((p["stage"], p.get("doc")), ("build", None))
        for status in ("blocked", "done", "paused"):
            p["status"] = status
            self.extend(pid, baseline=True, start=False)
            self.assertEqual((p["stage"], p["doc"]["status"], p["status"]), ("docs", "draft", status))
            with self.assertRaises(Fault):
                self.extend(pid)
            self.o.change(dict(action="discard", id=pid))

    def test_specification_changed_after_approval(self):
        pid = self.spec_project()
        path = self.work / "spec/requirements.md"
        path.write_text(path.read_text().replace("Cuenta.", "Cuenta el doble."))
        with self.assertRaisesRegex(Fault, "Releer"):
            self.extend(pid, baseline=True)
        self.assertEqual(git(self.work, "status", "--porcelain"), "M spec/requirements.md")
        git(self.work, "checkout", "--", ".")
        (self.work / spec.MANIFEST).write_text("{")
        git(self.work, "commit", "-qam", "roto")
        with self.assertRaisesRegex(Fault, "Releer"):
            self.extend(pid)
        self.assertEqual(self.item(pid)["stage"], "build")

    def test_manual_plan(self):
        pid = self.o.change(sample("uno") | dict(tasks=[dict(title="Suma", accept="Suma dos números"), dict(title="Resta", accept="Resta dos números")]))
        p = self.item(pid)
        p["tasks"][0]["status"] = "done"
        self.extend(pid)
        self.assertEqual((p["mode"], len(p["tasks"])), ("plan", 2))
        for action in ("append", "edit", "unblock", "reload"):
            with self.subTest(action), self.assertRaises(Fault):
                self.o.change(dict(action=action, id=pid, task="T002", tasks=[dict(title="a", accept="b")], accept="c"))

        def reused(work):
            write_authored(work)

        def renamed(work):
            write_authored(work, tasks=[dict(id="T003", title="Resta", requirements=["RF-001", "RF-002"], accept=["Resta."])])

        p = self.author(pid, ("OK", reused))
        for text in ("T001 · completada · Suma", "T002 · pendiente · Resta. Criterio: Resta dos números", "Empieza las tareas en T003"):
            self.assertIn(text, self.calls[0]["prompt"])
        self.assertTrue(any("T001 pertenece al plan anterior" in e for e in p["doc"]["errors"]))
        p = self.author(pid, ("OK", renamed), ("OK", None))
        self.assertEqual((p["mode"], [t["id"] for t in p["tasks"]], p["history"]), ("spec", ["T003", "AUDIT"], [dict(id="T001", title="Suma")]))

    def test_identifiers_of_a_manual_plan_stay_retired(self):
        pid = self.o.change(sample("uno") | dict(tasks=[dict(title="Suma", accept="Suma dos números"), dict(title="Resta", accept="Resta dos números")]))
        self.item(pid)["tasks"][0]["status"] = "done"
        self.extend(pid)
        plan = [dict(id="T003", title="Resta", requirements=["RF-001", "RF-002"], accept=["Resta."])]
        with patch.object(self.o, "import_spec", side_effect=Fault("Fallo")):
            p = self.author(pid, ("OK", lambda w: write_authored(w, tasks=plan)), ("OK", None))
        self.assertFalse({"history", "retired"} & set(p))
        self.author(pid, ("OK", None))
        p = self.item(pid)
        self.assertEqual((p["stage"], p["retired"]), ("build", ["T001", "T002"]))
        self.extend(pid)
        for tid in ("T001", "T002"):
            def add(work, tid=tid):
                git(work, "checkout", "--", ".")
                m = json.loads((work / spec.MANIFEST).read_text())
                m["tasks"][0]["id"] = "T003"
                self.add_feature(work, tid=tid, depends="T003")

            p = self.author(pid, ("OK", add))
            self.assertTrue(any(e.startswith(f"{tid} pertenece al plan anterior") for e in p["doc"]["errors"]), p["doc"]["errors"])
        self.assertIn("retirados de un plan anterior: T001, T002", self.calls[-2]["prompt"])
        self.assertIn("DEC-002, T004, M2", self.calls[-2]["prompt"])

    def test_watched_project(self):
        repo(self.root / "juego", {"main.py": "x"})
        pid = self.o.change(dict(action="create", name="Juego", mode="watch", location="existing", path=str(self.root / "juego"), goal="Sigue el plan"))
        self.extend(pid)
        p = self.author(pid, ("OK", write_authored), ("OK", None))
        self.assertEqual((p["mode"], len(p["tasks"]), p["status"]), ("spec", 4, "paused"))
        self.assertNotIn("history", p)

    def test_watched_project_with_a_specification(self):
        self.work = self.root / "plan"
        repo(self.work, {"main.py": "x"})
        m = write_spec(self.work)
        m["tasks"][0]["done"] = True
        (self.work / spec.MANIFEST).write_text(json.dumps(m))
        pid = self.o.change(dict(action="create", name="Plan", mode="watch", location="existing", path=str(self.work),
                                 goal="Sigue el plan", baseline=True))
        self.extend(pid)
        p = self.author(pid, ("OK", self.add_feature))
        self.assertEqual(p["doc"]["errors"], [])
        for text in ("T001 · completada", "T002 · pendiente", "T004"):
            self.assertIn(text, self.calls[0]["prompt"])

        def mark(work, value):
            m = json.loads((work / spec.MANIFEST).read_text())
            m["tasks"][0]["done"] = value
            (work / spec.MANIFEST).write_text(json.dumps(m))

        p = self.author(pid, ("OK", lambda w: mark(w, False)))
        self.assertTrue(p["doc"]["errors"][0].startswith('T001: recupera "done": true'))
        p = self.author(pid, ("OK", lambda w: mark(w, True)))
        self.assertEqual((p["doc"]["errors"], p["stage"]), ([], "build"))
        self.assertEqual({t["id"]: t["status"] for t in p["tasks"]},
                         dict(T001="done", T002="pending", T003="pending", T004="pending", AUDIT="pending"))

    def test_every_stopped_state_of_the_other_modes(self):
        repo(self.root / "juego", {"main.py": "x"})
        watch = self.o.change(dict(action="create", name="Juego", mode="watch", location="existing", path=str(self.root / "juego"), goal="Sigue"))
        for pid in (watch, self.spec_project()):
            p = self.item(pid)
            for status in ("queued", "running"):
                p["status"] = status
                with self.subTest(mode=p["mode"], status=status), self.assertRaises(Fault):
                    self.extend(pid)
            for status in ("blocked", "done", "paused"):
                p["status"] = status
                self.extend(pid, start=False)
                self.assertEqual((p["stage"], p["status"]), ("docs", status))
                self.o.change(dict(action="discard", id=pid))

    def test_blocked_project_is_paused_by_the_import(self):
        pid = self.spec_project()
        self.item(pid)["status"] = "blocked"
        self.extend(pid)
        p = self.author(pid, ("OK", self.add_feature), ("OK", None))
        self.assertEqual((p["stage"], p["status"]), ("build", "paused"))

    def test_replaced_requirement_leaves_the_audit(self):
        pid = self.spec_project()
        self.extend(pid)
        p = self.author(pid, ("OK", lambda w: self.add_feature(w, extra="Sustituye a: RF-001")), ("OK", None))
        for _ in range(2):
            audit = p["tasks"][-1]
            self.assertEqual(audit["refs"], ["RF-002", "RF-003"])
            self.assertIn("Requisitos obligatorios: RF-002, RF-003\nSustituidos, no los exijas: RF-001 (por RF-003)", audit["accept"])
            self.assertEqual(p["tasks"][0]["status"], "done")
            self.o.change(dict(action="reload", id=pid))
        other = self.root / "copia"
        git(self.root, "clone", "-q", str(self.work), str(other))
        pid = self.o.change(dict(action="create", name="Copia", mode="spec", location="existing", path=str(other)))
        self.assertEqual(self.item(pid)["tasks"][-1]["refs"], ["RF-001", "RF-002", "RF-003"])

    def test_old_marks_do_not_approve_changed_work(self):
        pid = self.spec_project(done=())
        self.m["tasks"][1]["done"] = True
        (self.work / spec.MANIFEST).write_text(json.dumps(self.m))
        git(self.work, "commit", "-qam", "marca")
        self.o.change(dict(action="reload", id=pid))
        self.extend(pid)

        def change(work):
            self.add_feature(work)
            m = json.loads((work / spec.MANIFEST).read_text())
            m["tasks"][1]["accept"] = ["Otro criterio"]
            (work / spec.MANIFEST).write_text(json.dumps(m))

        p = self.author(pid, ("OK", change), ("OK", None))
        self.assertEqual((p["stage"], p["tasks"][1]["accept"], p["tasks"][1]["status"]), ("build", "- Otro criterio", "pending"))

    def test_reload_adds_milestones_to_older_projects(self):
        pid = self.spec_project()
        self.m["tasks"][0]["milestone"] = "M1"
        (self.work / spec.MANIFEST).write_text(json.dumps(self.m))
        git(self.work, "commit", "-qam", "hito")
        self.o.change(dict(action="reload", id=pid))
        p = self.item(pid)
        self.assertEqual((p["tasks"][0]["status"], p["tasks"][0]["milestone"]), ("done", "M1"))
        self.assertEqual(self.o.progress(p)["milestones"][0]["percent"], 100)

    def test_milestones(self):
        pid = self.spec_project()
        self.assertEqual(self.o.progress(self.item(pid))["milestones"], [])
        self.extend(pid)
        p = self.author(pid, ("OK", self.add_feature), ("OK", None))
        self.assertEqual(p["milestones"], [dict(id="M1", title="Base"), dict(id="M2", title="Tope")])
        row = dict(id="M2", title="Tope", done=0, total=1, weight_done=0, weight_total=2, percent=0)
        self.assertEqual(self.o.progress(p)["milestones"], [row])
        p["tasks"][3]["status"] = "done"
        self.assertEqual(self.o.progress(p)["milestones"], [dict(row, done=1, weight_done=2, percent=100)])


class Discard(Phase):
    def check_restored(self, pid, before, start):
        p = self.item(pid)
        self.assertEqual({k: p.get(k) for k in before}, before)
        self.assertEqual(git(self.work, "status", "--porcelain"), "")
        self.assertEqual(git(self.work, "rev-parse", "HEAD^{tree}"), git(self.work, "rev-parse", start + "^{tree}"))
        self.assertEqual(p["head"], git(self.work, "rev-parse", "HEAD"))
        self.o.change(dict(action="resume", id=pid))
        with patch("core.office.sandbox.invoke", return_value=dict(result="STOP")) as invoke:
            self.assertTrue(self.o.cycle())
        self.assertTrue(invoke.called)

    def begin(self):
        pid = self.spec_project()
        p = self.item(pid)
        before = json.loads(json.dumps({k: p.get(k) for k in ("mode", "stage", "tasks", "status", "goal", "check", "doc")}))
        self.extend(pid)
        return pid, before, p["head"]

    def test_draft_goes_to_the_stash(self):
        pid, before, start = self.begin()
        self.author(pid, ("OK", self.add_feature))
        self.o.change(dict(action="discard", id=pid))
        self.assertIn(STASHED, git(self.work, "stash", "list"))
        self.assertIn("T004", git(self.work, "show", "stash@{0}:spec/custodia.json"))
        self.check_restored(pid, before, start)
        with self.assertRaises(Fault):
            self.o.change(dict(action="discard", id=pid))

    def test_committed_documentation_is_undone_with_a_commit(self):
        for case in ("corte", "importación", "detención"):
            with self.subTest(case):
                self.tearDown()
                self.setUp()
                pid, before, start = self.begin()
                self.author(pid, ("OK", self.add_feature))
                if case == "corte":
                    with patch.object(self.o, "finish_docs", side_effect=lambda p, out: self.o.busy.pop(p["id"])["lease"].close()):
                        self.author(pid, ("OK", None))
                    self.item(pid)["doc"]["status"] = "queued"
                elif case == "importación":
                    with patch.object(self.o, "import_spec", side_effect=Fault("Fallo")):
                        self.author(pid, ("OK", None))
                else:
                    self.author(pid, ("OK", lambda w: self.o.change(dict(action="stopdocs", id=pid))))
                    self.assertEqual(self.item(pid)["doc"]["status"], "draft")
                self.assertNotEqual(git(self.work, "rev-parse", "HEAD"), start)
                self.o.change(dict(action="discard", id=pid))
                self.assertEqual(git(self.work, "log", "-1", "--format=%s"), "Custodia · ampliación cancelada")
                self.check_restored(pid, before, start)

    def test_repeated_after_a_cut(self):
        pid, before, start = self.begin()
        self.author(pid, ("OK", self.add_feature))
        with patch.object(self.o, "import_spec", side_effect=Fault("Fallo")):
            self.author(pid, ("OK", None))
        self.o.persist()
        self.o.change(dict(action="discard", id=pid))
        head = git(self.work, "rev-parse", "HEAD")
        # El estado en disco vuelve al anterior, como si Custodia se hubiera cortado antes de guardar.
        p = self.item(pid)
        p.update(stage="docs", head=start, doc=dict(agent="codex", prompt="x", status="draft", previous=dict(doc=before["doc"], head=start)))
        self.o.change(dict(action="discard", id=pid))
        self.assertEqual(git(self.work, "rev-parse", "HEAD"), head)
        self.check_restored(pid, before, start)

    def test_rejected(self):
        pid = self.new()
        with self.assertRaises(Fault):
            self.o.change(dict(action="discard", id=pid))
        self.item(pid)["doc"]["status"] = "draft"
        pid, _, start = self.begin()
        q = self.o.claim("cloud")[1]
        with self.assertRaises(Fault):
            self.o.change(dict(action="discard", id=pid))
        self.o.finish_docs(q, dict(result="STOP"))
        (self.work / "main.py").write_text("cambio propio")
        git(self.work, "commit", "-qam", "trabajo del usuario")
        with self.assertRaisesRegex(Fault, "ajenos"):
            self.o.change(dict(action="discard", id=pid))
        self.assertEqual(self.item(pid)["stage"], "docs")


if __name__ == "__main__":
    unittest.main()
