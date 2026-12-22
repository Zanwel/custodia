"""Fallos de la auditoría general: reintento, escalado, política de bloqueo y validaciones (SPEC-031)."""

import json
import unittest
from unittest.mock import patch

from test_core import Base, job, repo, write_spec

from core import spec
from core.common import DEFAULT, Fault, git, lock, validate


class Retry(Base):
    def commit(self, work, name="ajeno.txt", body="ajeno"):
        (work / name).write_text(body)
        git(work, "add", "-A")
        git(work, "commit", "-qm", "commit del usuario")
        return git(work, "rev-parse", "HEAD")

    def turn(self):
        """Un turno local con el agente simulado. Indica si llegó a abrir la sesión."""
        with patch("core.office.sandbox.invoke", return_value=dict(result="YIELD", note="relevo")) as invoke:
            self.assertTrue(self.o.cycle())
        return invoke.called

    def blocked(self, pid, work):
        previous = self.item(pid)["head"]
        head = self.commit(work)
        self.assertFalse(self.turn())
        p = self.item(pid)
        self.assertEqual(p["head"], previous)
        self.assertIn("HEAD cambió", next(t for t in p["tasks"] if t["status"] == "blocked")["note"])
        return previous, head

    def adopted(self, pid, previous, head):
        p = self.item(pid)
        self.assertEqual((p["status"], p["head"]), ("queued", head))
        text = next(e["text"] for e in p["events"] if e["kind"] == "git")
        self.assertIn(head[:8], text)
        self.assertIn(previous[:8], text)
        self.assertTrue(self.turn())

    def imported(self):
        self.work = self.root / "plan"
        repo(self.work)
        self.m = write_spec(self.work, [dict(id="T001", title="Base", requirements=["RF-001", "RF-002"], accept=["a"])])
        pid = self.o.change(dict(action="create", name="Plan", mode="spec", location="existing",
                                 path=str(self.work), baseline=True))
        self.o.change(dict(action="resume", id=pid))
        return pid

    def test_retry_continues_from_the_user_commit(self):
        pid = self.create()
        previous, head = self.blocked(pid, self.root / "uno")
        self.o.change(dict(action="resume", id=pid))
        self.adopted(pid, previous, head)

    def test_retry_reads_the_specification_again(self):
        pid = self.imported()
        previous = self.item(pid)["head"]
        self.m["tasks"][0]["accept"] = ["otro criterio"]
        (self.work / spec.MANIFEST).write_text(json.dumps(self.m))
        _, head = self.blocked(pid, self.work)
        self.o.change(dict(action="resume", id=pid))
        self.assertIn("otro criterio", self.item(pid)["tasks"][0]["accept"])
        self.adopted(pid, previous, head)

    def test_rejected_retry_changes_nothing(self):
        pid = self.imported()
        self.m["tasks"] = []
        (self.work / spec.MANIFEST).write_text(json.dumps(self.m))
        self.blocked(pid, self.work)
        before = json.dumps(self.item(pid))
        with self.assertRaisesRegex(Fault, "tasks debe ser"):
            self.o.change(dict(action="resume", id=pid))
        self.assertEqual(json.dumps(self.item(pid)), before)
        with lock(self.work, False), self.assertRaises(Fault):
            self.o.change(dict(action="resume", id=pid))
        self.assertEqual(json.dumps(self.item(pid)), before)

    def test_pause_does_not_hide_a_foreign_commit(self):
        pid = self.create()
        self.o.change(dict(action="pause", id=pid))
        self.commit(self.root / "uno")
        self.o.change(dict(action="resume", id=pid))
        self.assertFalse(self.turn())
        self.assertEqual(self.item(pid)["status"], "blocked")

    def test_missing_repository_still_blocks(self):
        pid = self.create()
        (self.root / "uno").rename(self.root / "otro")
        for _ in range(2):
            self.o.cycle()
            self.assertEqual(self.item(pid)["status"], "blocked")
            self.o.change(dict(action="resume", id=pid))

    def test_linked_folder_still_blocks(self):
        pid = self.create()
        (self.root / "uno").rename(self.root / "otro")
        (self.root / "uno").symlink_to(self.root / "otro")
        for _ in range(2):
            self.o.cycle()
            self.assertEqual(self.item(pid)["status"], "blocked")
            self.o.change(dict(action="resume", id=pid))
            self.assertEqual(self.item(pid)["status"], "queued")

    def test_paused_project_with_a_blocked_task_continues(self):
        pid = self.create()
        previous = self.item(pid)["head"]
        self.item(pid)["tasks"][0]["status"] = "blocked"
        self.o.change(dict(action="pause", id=pid))
        head = self.commit(self.root / "uno")
        self.o.change(dict(action="resume", id=pid))
        self.adopted(pid, previous, head)


class Escalation(Base):
    def setUp(self):
        super().setUp()
        self.o.clouds = dict(claude=True, codex=True)
        self.o.conf = dict(DEFAULT, escalate="claude")
        self.pid = self.create()
        for _ in range(3):
            self.done(self.claim(), "ROTATE")
        self.assertEqual(self.item(self.pid)["assist"]["status"], "queued")

    def test_kept_while_the_supervisor_is_the_same(self):
        self.assertIsNone(self.claim())
        self.assertEqual(self.o.claim("cloud")[0], "assist")

    def test_dropped_when_the_supervisor_changes(self):
        for helper in ("", "codex"):
            with self.subTest(helper=helper):
                self.o.conf = dict(self.o.conf, escalate=helper)
                self.assertIsNone(self.o.claim("cloud"))
                p = self.item(self.pid)
                self.assertEqual((p["assist"]["status"], job(p)["retry"], job(p)["escalated"]), ("stopped", 0, False))
                self.assertIn("ya no es el supervisor", p["events"][-1]["text"])
                self.load()
                self.assertEqual(self.item(self.pid)["assist"]["status"], "stopped")
                self.o.clouds = dict(claude=True, codex=True)
                self.o.conf = dict(DEFAULT, escalate="claude")
                self.done(self.claim(), "ROTATE")
                for _ in range(2):
                    self.done(self.claim(), "ROTATE")
                self.assertEqual(self.item(self.pid)["assist"]["status"], "queued")


class Stop(Base):
    def test_blocked_project_pauses_the_running_ones(self):
        self.o.conf = dict(DEFAULT, after_block="stop", parallel=2)
        a, b, c = self.create(), self.create("dos"), self.create("tres")
        first, second = self.claim(), self.claim()
        self.done(first, "HALT", "motivo")
        self.assertEqual([self.item(x)["status"] for x in (a, b, c)], ["blocked", "running", "paused"])
        self.assertTrue(self.o.stopper(second).is_set())
        self.done(second, "STOP", session="ses_1")
        p = self.item(b)
        self.assertEqual((p["status"], job(p)["session"], job(p)["resume"]), ("paused", "ses_1", True))
        self.assertIsNone(self.claim())

    def test_requested_pause_is_not_repeated(self):
        self.o.conf = dict(DEFAULT, after_block="stop", parallel=2)
        self.create()
        b = self.create("dos")
        first = self.claim()
        self.claim()
        self.o.change(dict(action="pause", id=b))
        events = len(self.item(b)["events"])
        self.done(first, "HALT", "motivo")
        self.assertEqual(len(self.item(b)["events"]), events)

    def test_unavailable_folder_also_stops_the_queue(self):
        self.o.conf = dict(DEFAULT, after_block="stop", parallel=2)
        a, b, c = self.create(), self.create("dos"), self.create("tres")
        self.o.change(dict(action="pause", id=b))
        first = self.claim()
        self.assertEqual(first["id"], a)
        self.o.change(dict(action="resume", id=b))
        (self.root / "dos").rename(self.root / "movida")
        (self.root / "dos").symlink_to(self.root / "movida")
        self.assertIsNone(self.claim())
        self.assertEqual([self.item(x)["status"] for x in (a, b, c)], ["running", "blocked", "paused"])
        self.assertTrue(self.o.stopper(first).is_set())

    def test_next_leaves_them_alone(self):
        self.o.conf = dict(DEFAULT, parallel=2)
        self.create(), self.create("dos")
        first, second = self.claim(), self.claim()
        self.done(first, "HALT", "motivo")
        self.assertFalse(self.o.stopper(second).is_set())


class Validation(Base):
    def test_milestone_titles(self):
        for title, valid in ((None, False), (5, False), ("", True), ("Base", True), ("x" * 300, True)):
            with self.subTest(title=title):
                work = self.root / f"plan-{len(list(self.root.iterdir()))}"
                repo(work)
                write_spec(work, milestones=[dict(id="M1") | ({} if title is None else dict(title=title))])
                self.assertEqual([e for e in spec.validate(work)[0] if "M1" in e], [] if valid else ["M1 necesita title."])
                alta = dict(action="create", name=work.name, mode="spec", location="existing", path=str(work), baseline=True)
                if valid:
                    self.o.change(alta)
                else:
                    with self.assertRaisesRegex(Fault, "M1 necesita title"):
                        self.o.change(alta)

    def test_model_identifiers(self):
        for model in ("vllm/Qwen/Qwen3-30B", "lmstudio/qwen/qwen3@q4_k_m", "ollama/qwen3:30b"):
            with self.subTest(model=model):
                self.assertEqual(validate(dict(DEFAULT, model=model))["model"], model)
        for model in ("modelo", "a/", "/b", "a//b", "a/b/", "a/b c", "a/b#high"):
            with self.subTest(model=model), self.assertRaises(Fault):
                validate(dict(DEFAULT, model=model))


if __name__ == "__main__":
    unittest.main()
