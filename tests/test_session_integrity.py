import contextlib
import copy
import json
import os
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from test_core import Base, job, repo, write_spec

from core import sandbox, spec
from core.common import DEFAULT, git
from core.office import (CHANGES_KEPT, QA_LIMIT_GUIDANCE, TRACKING, Change, Halt, brief, changed_review_files,
                         dirty_event, dirty_hint, nudge, short_path)


class SessionIntegrity(Base):
    def review(self):
        pid = self.create()
        work = self.root / "uno"
        (work / "tests").mkdir()
        (work / "tests/camera.test").write_text("original")
        git(work, "add", "tests")
        git(work, "commit", "-qm", "Prueba de cámara")
        snapshot = self.claim()
        self.o.finish(snapshot, dict(result="OK", head=git(work, "rev-parse", "HEAD")))
        return pid, work

    def test_discards_mutated_review_and_starts_fresh(self):
        pid, work = self.review()

        def redraft(target, *args):
            (target / "tests/camera.test").write_text("ajustada")
            return dict(result="OK", session="ses_modificada", note="Prueba superada")

        with patch("core.office.sandbox.invoke", side_effect=redraft), patch("core.office.sandbox.check") as check:
            self.o.cycle()
            check.assert_not_called()
        task = job(self.item(pid))
        self.assertEqual((task["phase"], task["status"], task["retries"]), ("QA", "pending", 1))
        self.assertIsNone(task["session"])
        self.assertIn("tests/camera.test", task["note"])
        self.assertEqual((work / "tests/camera.test").read_text(), "original")

        def pristine(target, *args):
            self.assertIsNone(args[7])
            self.assertEqual((target / "tests/camera.test").read_text(), "original")
            (target / "sonda-no-versionada").write_text("observación")
            return dict(result="OK", session="ses_limpia")

        with patch("core.office.sandbox.invoke", side_effect=pristine), patch("core.office.sandbox.check") as check:
            self.o.cycle()
            check.assert_called_once()
        self.assertEqual(self.item(pid)["status"], "done")

    def test_link_replacement_invalidates_watch_audit_without_check(self):
        pid = self.o.change(dict(action="create", name="Vigilancia", folder="uno", mode="watch", goal="Revisar"))
        self.o.change(dict(action="resume", id=pid))
        self.done(self.claim(), "DONE")

        def review(target, *args):
            (target / ".gitignore").unlink()
            (target / ".gitignore").symlink_to(self.root / "fuera")
            return dict(result="FAIL", session="ses_external", note="Criterio perdido")

        with patch("core.office.sandbox.invoke", side_effect=review), patch("core.office.sandbox.check") as check:
            self.o.cycle()
            check.assert_not_called()
        task = job(self.item(pid))
        self.assertEqual((task["phase"], task["qa"]), ("QA", 0))
        self.assertIn(".gitignore", task["note"])

    def test_playwright_artifacts_are_private_and_per_attempt(self):
        pid, _ = self.review()
        outside = self.root / "fuera"
        outside.mkdir()
        (outside / "trace.zip").write_bytes(b"PARTE DEL EXTERIOR")
        expected = []

        def check(gate, log, *args):
            output = gate / "test-results"
            browser = output / "firefox"
            browser.mkdir(parents=True)
            (output / "fuera").symlink_to(outside, target_is_directory=True)
            (output / "trace.zip").symlink_to(outside / "trace.zip")
            (output / "error-context.md").write_bytes(b"x" * 100)
            (browser / "trace.zip").write_bytes(log.suffix.encode() + (b"uno" if not expected else b"dos"))
            (browser / "error-context.md").write_text("detalle")
            (browser / "adjunto.png").write_bytes(b"imagen")
            (output / "duplicado").mkdir()
            os.link(outside / "trace.zip", output / "duplicado" / "trace.zip")
            log.write_text("fallo")
            expected.append(log.with_suffix(".artifacts"))
            raise sandbox.CheckFailed("fallo de cámara")

        with patch("core.office.sandbox.invoke", return_value=dict(result="OK")):
            with patch("core.office.sandbox.check", side_effect=check), patch("core.artifacts.MAX_BYTES", 30):
                self.o.cycle()
        self.assertEqual(len(expected), 2)
        first, second = expected
        self.assertNotEqual(first, second)
        for folder in expected:
            names = {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()}
            self.assertEqual(names, {"firefox/trace.zip", "firefox/error-context.md"})
            self.assertEqual(folder.stat().st_mode & 0o777, 0o700)
            self.assertEqual((folder / "firefox/trace.zip").stat().st_mode & 0o777, 0o600)
            self.assertTrue(any(folder.name in e["text"] for e in self.item(pid)["events"]))
        self.assertNotEqual((first / "firefox/trace.zip").read_bytes(), (second / "firefox/trace.zip").read_bytes())

    def test_handoff_carries_checkpoint_and_observed_commands(self):
        pid = self.create()
        snapshot = self.claim()
        before = snapshot["head"]

        def rotate(target, log, *args):
            (target / "trabajo").write_text("avance")
            commands = (("npm run test:a", 0), ("npm run test:b", 1), ("npm run test:c", None))
            log.write_text("\n".join(
                json.dumps(dict(type="tool_use", part=dict(tool="shell", state=dict(
                    status="completed", input=dict(command=command), metadata=dict(exit=code),
                ))))
                for command, code in commands
            ))
            return dict(result="ROTATE", session="ses_anterior", note="Compactación")

        with patch("core.office.sandbox.invoke", side_effect=rotate):
            self.o.finish(snapshot, self.o.execute(snapshot))
        self.load()
        project = self.item(pid)
        task = job(project)
        self.assertNotEqual(project["head"], before)
        memory = self.o.memory(project, task, self.root / "uno")
        for phrase in (project["head"], "Compactación", "salida 0", "salida 1", "resultado desconocido", "Próximo paso"):
            self.assertIn(phrase, memory)
        for changes in ({"revision": 1}, {"phase": "FIX"}):
            self.assertNotIn("npm run test:", self.o.memory(project, dict(task, **changes), self.root / "uno"))
        self.assertNotIn("npm run test:", self.o.memory(dict(project, head=before), task, self.root / "uno"))

    def test_repair_evidence_is_scoped_to_delivery(self):
        pid = self.create()
        self.done(self.claim(), "SILENT", "Formato inválido", session="ses_anterior", repair_kind="OK")
        self.load()
        snapshot = self.claim()
        for key, value in (("revision", 2), ("phase", "FIX"), ("session", "ses_otra"), ("check", "true")):
            changed = copy.deepcopy(snapshot)
            job(changed)[key] = value
            with patch("core.office.sandbox.invoke", return_value={"result": "SILENT"}) as invoke:
                self.o.execute(changed)
            self.assertNotIn("receipt_repair", invoke.call_args.kwargs)
            self.assertNotIn("Corrige solo el formato", invoke.call_args.args[3])
        with patch("core.office.sandbox.invoke", return_value={"result": "SILENT"}) as invoke:
            self.o.execute(snapshot)
        self.assertEqual(invoke.call_args.kwargs["receipt_repair"], "OK")
        self.assertEqual(job(self.item(pid))["phase"], "DEV")
        self.o.finish(snapshot, dict(result="STOP"))

    def test_repair_requires_same_session_outcome_and_no_new_tools(self):
        pid = self.create()
        work = self.root / "uno"

        def feed(*args, **kwargs):
            reply = args[3]
            for event in events:
                reply.feed(json.dumps(event))

        def step(session, outcome, extra=()):
            return [
                *extra,
                dict(type="text", sessionID=session, part=dict(text=f"CUS|T001|{outcome}|listo")),
                dict(type="step_finish", sessionID=session, part=dict(reason="stop")),
            ]

        config = dict(DEFAULT, rotate=200000, internet=False)
        tool = dict(type="tool_use", sessionID="ses_1", part=dict(tool="read", state=dict(status="completed")))
        for events, expected in (
            (step("ses_1", "OK"), "OK"),
            (step("ses_2", "OK"), "SILENT"),
            (step("ses_1", "OK", [tool]), "SILENT"),
            (step("ses_1", "DONE"), "SILENT"),
        ):
            with patch.object(sandbox, "run", feed), patch.object(sandbox, "isolated"), patch.object(
                sandbox, "gateway", return_value=contextlib.nullcontext(),
            ):
                out = sandbox.invoke(work, self.state / "recibo.jsonl", config, "", "T001", threading.Event(),
                                     session="ses_1", outcomes=("OK", "DONE"), receipt_repair="OK")
            self.assertEqual(out["result"], expected)
        self.assertEqual(self.item(pid)["status"], "queued")


class TrackingChanges(Base):
    """El dictamen se conserva si la copia solo cambia documentos o imágenes (SPEC-006 T002)."""

    def qa_project(self, check=True, files=None):
        pid = self.create()
        work = self.root / "uno"
        for name, text in {"tests/camera.test": "original", "NOTAS.md": "notas", "captura.png": "imagen",
                           **(files or {})}.items():
            file = work / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text)
        git(work, "add", "-A")
        git(work, "commit", "-qm", "base")
        self.o.finish(self.claim(), dict(result="OK", head=git(work, "rev-parse", "HEAD")))
        if not check:
            project = self.item(pid)
            project["check"] = ""
            for task in project["tasks"]:
                task.pop("check", None)
        return pid, work

    def run_review(self, edits, result="OK", note="Revisión"):
        def review(target, *args):
            for name, text in edits.items():
                file = target / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text)
            return dict(result=result, session="ses_qa", note=note)

        with patch("core.office.sandbox.invoke", side_effect=review), patch("core.office.sandbox.check") as check:
            self.o.cycle()
        return check

    def events(self, pid):
        return " | ".join(e["text"] for e in self.item(pid)["events"])

    def test_ok_with_only_tracking_changes_is_approved_after_a_clean_check(self):
        pid, work = self.qa_project()
        head = git(work, "rev-parse", "HEAD")
        seen = []

        def gate(folder, *args):
            seen.append((folder / "NOTAS.md").read_text())

        def review(target, *args):
            (target / "NOTAS.md").write_text("hallazgos")
            (target / "captura.png").write_text("nueva")
            return dict(result="OK", session="ses_qa", note="Todo bien")

        with patch("core.office.sandbox.invoke", side_effect=review), patch("core.office.sandbox.check", side_effect=gate):
            self.o.cycle()
        self.assertEqual(self.item(pid)["status"], "done")
        self.assertEqual(seen, ["notas"])
        self.assertEqual(git(work, "rev-parse", "HEAD"), head)
        self.assertEqual(((work / "NOTAS.md").read_text(), (work / "captura.png").read_text()), ("notas", "imagen"))
        events = self.events(pid)
        self.assertIn("2 archivos de seguimiento", events)
        self.assertNotIn("descartado", events)

    def test_fail_with_only_tracking_changes_goes_to_correction(self):
        pid, work = self.qa_project()
        check = self.run_review({"NOTAS.md": "hallazgos"}, result="FAIL", note="Defecto reproducible")
        check.assert_not_called()
        task = self.item(pid)["tasks"][0]
        self.assertEqual((task["phase"], task["qa"], task["note"]), ("FIX", 1, "Defecto reproducible"))
        self.assertNotIn("descartado", self.events(pid))
        self.assertEqual((work / "NOTAS.md").read_text(), "notas")

    def test_no_check_command_discards_any_change(self):
        pid, work = self.qa_project(check=False)
        check = self.run_review({"NOTAS.md": "hallazgos"})
        check.assert_not_called()
        task = job(self.item(pid))
        self.assertEqual((task["phase"], task["retries"], task["session"]), ("QA", 1, None))
        self.assertIn("NOTAS.md", task["note"])
        self.assertIn("Dictamen descartado", self.events(pid))

    def test_product_change_discards_even_with_tracking_changes(self):
        pid, work = self.qa_project()
        check = self.run_review({"NOTAS.md": "hallazgos", "tests/camera.test": "ajustada"})
        check.assert_not_called()
        task = job(self.item(pid))
        self.assertEqual((task["phase"], task["retries"]), ("QA", 1))
        self.assertEqual((work / "tests/camera.test").read_text(), "original")

    def test_receipt_missing_with_tracking_changes_keeps_the_silent_treatment(self):
        pid, work = self.qa_project()
        self.run_review({"NOTAS.md": "hallazgos"}, result="SILENT", note="Sin recibo")
        events = self.events(pid)
        self.assertIn("Sin recibo", events)
        self.assertNotIn("Dictamen descartado", events)

    def test_discard_reports_verdict_total_and_trimmed_paths_but_the_next_brief_omits_the_verdict(self):
        long_name = "docs/" + "carpeta-muy-larga-" * 5 + "guia.ts"
        pid, work = self.qa_project(files={"src/core.ts": "x", long_name: "g", "a1.md": "1", "a2.md": "2"})
        self.run_review({"tests/camera.test": "y", "src/core.ts": "y", long_name: "y", "NOTAS.md": "y",
                         "captura.png": "y", "a1.md": "y", "a2.md": "y"}, result="FAIL", note="Defecto")
        task = job(self.item(pid))
        event = self.item(pid)["events"][-1]
        self.assertEqual(event["kind"], "error")
        self.assertLessEqual(len(event["text"]), 420)
        self.assertIn("FAIL · 7 archivos ·", event["text"])
        self.assertIn("(y 2 más)", event["text"])
        self.assertLess(event["text"].index("tests/camera.test"), event["text"].index("NOTAS.md"))
        self.assertIn("…", event["text"])
        self.assertNotIn(long_name, event["text"])
        self.assertIn("tests/camera.test", task["note"])
        self.assertIn("No los modifiques", task["note"])
        self.assertNotIn("FAIL", task["note"])
        prompts = []

        def next_review(target, log, conf, prompt, *args):
            prompts.append(prompt)
            return dict(result="OK", session="ses_limpia")

        with patch("core.office.sandbox.invoke", side_effect=next_review), patch("core.office.sandbox.check"):
            self.o.cycle()
        self.assertIn(task["note"], prompts[0])
        self.assertNotIn("7 archivos", prompts[0])
        self.assertIn("prevalece esta orden", prompts[0])
        for name in ("src/core.ts", "tests/camera.test", "NOTAS.md", "a1.md", "guia.ts", "(y 2 más)"):
            self.assertIn(name, prompts[0])
        self.assertNotIn("a2.md", prompts[0])
        self.assertNotIn("FAIL", prompts[0].split("Continuidad o defecto anterior:")[1].split("\n")[0])

    def test_very_long_paths_keep_their_end(self):
        path = "a/" * 250 + "final-unico.ts"
        short = short_path(path)
        self.assertEqual(len(short), 50)
        self.assertTrue(short.startswith("…") and short.endswith("final-unico.ts"))
        self.assertEqual(short_path("corta.md"), "corta.md")
        self.assertEqual(short_path("con\nsalto.md"), "con salto.md")

    def test_tracking_event_needs_a_verdict(self):
        pid, work = self.qa_project()
        self.run_review({"NOTAS.md": "hallazgos"}, result="SILENT", note="Sin recibo")
        self.assertNotIn("de seguimiento", self.events(pid))

    def test_qa_brief_forbids_tracking_edits_before_the_local_instructions(self):
        project = dict(name="Demo", goal="Contar", head="abc", check="make test")
        for audit in (False, True):
            task = dict(id="T001", title="Contar", accept="Cuenta", phase="QA", audit=audit)
            text = brief(project, task, False)
            with self.subTest(audit=audit):
                self.assertIn("no modifiques ningún archivo versionado", text)
                for word in ("relevos", "decisiones", "evidencias", "notas", "prevalece esta orden", "recibo"):
                    self.assertIn(word, text)
                self.assertLess(text.index("prevalece esta orden"), text.index("Respeta las instrucciones locales"))
                self.assertNotIn("Conserva los archivos versionados", text)
        for phase in ("DEV", "FIX"):
            with self.subTest(phase=phase):
                task = dict(id="T001", title="Contar", accept="Cuenta", phase=phase)
                self.assertNotIn("prevalece esta orden", brief(project, task, False))

    def test_text_builders_are_pure(self):
        changes = changed_review_files.__globals__["Changes"]([Change("a.ts", "producto"), Change("b.md", "seguimiento")])
        changes.total = 2
        self.assertEqual(dirty_event("OK", changes), "OK · 2 archivos · a.ts, b.md")
        self.assertEqual(dirty_event(None, changes), "sin dictamen · 2 archivos · a.ts, b.md")
        self.assertEqual(dirty_hint(changes),
                         "La copia de la revisión anterior modificó archivos versionados: a.ts, b.md. No los modifiques.")


class ReviewChanges(unittest.TestCase):
    """Clasificación de las diferencias entre la copia de revisión y el original (SPEC-006 T001)."""

    FILES = {
        "NOTAS.md": "notas",
        "captura.png": "imagen",
        "requirements.txt": "dependencias",
        "src/a.ts": "código",
        "docs/guia.md": "guía",
        "tools/run.sh": "#!/bin/sh\n",
    }

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name) / "original"
        self.review = Path(self.tmp.name) / "copia"
        self.work.mkdir()
        git(self.work, "init", "-q")
        for name, text in self.FILES.items():
            file = self.work / name
            file.parent.mkdir(exist_ok=True)
            file.write_text(text)
        (self.work / "tools/run.sh").chmod(0o755)
        git(self.work, "add", "-A")
        git(self.work, "commit", "-qm", "base")
        shutil.copytree(self.work, self.review, symlinks=True, ignore=shutil.ignore_patterns(".git"))

    def edit(self, name, text="cambiada"):
        (self.review / name).write_text(text)

    def test_returns_every_difference_with_product_first(self):
        for name in ("NOTAS.md", "captura.png", "requirements.txt", "src/a.ts"):
            self.edit(name)
        changes = changed_review_files(self.work, self.review, tolerate=True)
        self.assertEqual(
            [tuple(c) for c in changes],
            [("requirements.txt", "producto"), ("src/a.ts", "producto"),
             ("NOTAS.md", "seguimiento"), ("captura.png", "seguimiento")],
        )
        self.assertEqual(changes.total, 4)
        self.assertIsInstance(changes[0], Change)

    def test_nothing_is_tolerated_by_default(self):
        self.edit("NOTAS.md")
        self.assertEqual([tuple(c) for c in changed_review_files(self.work, self.review)],
                         [("NOTAS.md", "producto")])

    def test_clean_copy_has_no_differences(self):
        self.assertEqual(list(changed_review_files(self.work, self.review, tolerate=True)), [])

    def test_extension_is_case_insensitive_and_hidden_names_are_product(self):
        (self.work / "LEEME.MD").write_text("x")
        (self.work / ".md").write_text("x")
        git(self.work, "add", "-A")
        git(self.work, "commit", "-qm", "más")
        shutil.copy(self.work / "LEEME.MD", self.review / "LEEME.MD")
        shutil.copy(self.work / ".md", self.review / ".md")
        self.edit("LEEME.MD")
        self.edit(".md")
        kinds = {c.path: c.kind for c in changed_review_files(self.work, self.review, tolerate=True)}
        self.assertEqual(kinds, {"LEEME.MD": "seguimiento", ".md": "producto"})

    def test_every_tracking_extension_is_tolerated_and_the_rest_are_product(self):
        tracking = (".md", ".markdown", ".rst", ".adoc", ".png", ".jpg", ".jpeg", ".gif", ".webp")
        product = (".txt", ".json", ".yml", ".yaml", ".ts", ".svg", ".html", "")
        self.assertEqual(TRACKING, frozenset(tracking))
        names = [f"lote/archivo{ext}" if ext else "lote/SinExtension" for ext in (*tracking, *product)]
        (self.work / "lote").mkdir()
        (self.review / "lote").mkdir()
        for name in names:
            (self.work / name).write_text("a")
            (self.review / name).write_text("a")
        git(self.work, "add", "-A")
        git(self.work, "commit", "-qm", "extensiones")
        for name in names:
            self.edit(name)
        kinds = {c.path: c.kind for c in changed_review_files(self.work, self.review, tolerate=True)}
        for name in names:
            expected = "seguimiento" if Path(name).suffix in tracking else "producto"
            with self.subTest(name):
                self.assertEqual(kinds[name], expected)

    def test_structural_changes_to_a_document_are_product(self):
        cases = {}
        (self.review / "NOTAS.md").unlink()
        cases["borrado"] = changed_review_files(self.work, self.review, tolerate=True)
        (self.review / "NOTAS.md").symlink_to("docs/guia.md")
        cases["enlace"] = changed_review_files(self.work, self.review, tolerate=True)
        (self.review / "NOTAS.md").unlink()
        (self.review / "NOTAS.md").write_text("notas")
        (self.review / "NOTAS.md").chmod(0o755)
        cases["permiso"] = changed_review_files(self.work, self.review, tolerate=True)
        for name, changes in cases.items():
            with self.subTest(name):
                self.assertEqual([tuple(c) for c in changes], [("NOTAS.md", "producto")])

    def test_script_permission_and_content_are_product(self):
        (self.review / "tools/run.sh").chmod(0o644)
        self.assertEqual([tuple(c) for c in changed_review_files(self.work, self.review, tolerate=True)],
                         [("tools/run.sh", "producto")])

    def test_symlinked_folder_is_product_and_is_not_followed(self):
        shutil.rmtree(self.review / "docs")
        outside = Path(self.tmp.name) / "fuera"
        outside.mkdir()
        (outside / "guia.md").write_text("guía")
        (self.review / "docs").symlink_to(outside)
        with patch("core.office.filecmp.cmp", return_value=True) as cmp:
            changes = changed_review_files(self.work, self.review, tolerate=True)
        self.assertEqual([tuple(c) for c in changes], [("docs/guia.md", "producto")])
        self.assertTrue(cmp.called)
        self.assertEqual([call for call in cmp.call_args_list if "docs" in str(call.args)], [])

    def test_invalid_index_path_halts(self):
        for entry in (b"100644 abc 0\t../fuera.md\0", b"100644 abc 0\t/etc/passwd\0"):
            with self.subTest(entry), patch("core.office.git", return_value=entry):
                with self.assertRaises(Halt):
                    changed_review_files(self.work, self.review, tolerate=True)

    def test_list_is_capped_but_counts_everything(self):
        names = [f"lote/n{i:03d}.md" for i in range(CHANGES_KEPT + 50)]
        for directory in (self.work, self.review):
            (directory / "lote").mkdir()
        for name in names:
            (self.work / name).write_text("a")
            (self.review / name).write_text("a")
        git(self.work, "add", "-A")
        git(self.work, "commit", "-qm", "lote")
        for name in names:
            self.edit(name)
        self.edit("src/a.ts")
        changes = changed_review_files(self.work, self.review, tolerate=True)
        self.assertEqual((len(changes), changes.total), (CHANGES_KEPT, CHANGES_KEPT + 51))
        self.assertEqual(tuple(changes[0]), ("src/a.ts", "producto"))



class ReviewContext(Base):
    """SPEC-008 T002: contexto de QA sin duplicados y sin notas de desarrollo."""

    def sections(self, work, body=5000):
        repo(work)
        write_spec(work)
        (work / "spec/requirements.md").write_text(
            "# Requisitos\n\n### RF-001 · Contar\n" + "a" * body + "\n\n### RF-002 · Mostrar\nMuestra distinta.\n\n"
            "### RF-003 · Variante\n" + "a" * body + "\n"
        )

    def test_dedupe_keeps_the_first_identical_block_and_lets_the_distinct_one_in(self):
        work = self.root / "ctx"
        self.sections(work)
        task = dict(id="T001", refs=["RF-001", "RF-001", "RF-002"])
        plain = spec.context(work, task)
        self.assertEqual(plain.count("### RF-001"), 2)
        self.assertNotIn("Muestra distinta", plain)
        self.assertIn("[…recortado", plain)
        reduced = spec.context(work, task, dedupe=True)
        self.assertEqual(reduced.count("### RF-001"), 1)
        self.assertLess(reduced.index("### RF-001"), reduced.index("### RF-002"))
        self.assertIn("Muestra distinta", reduced)
        self.assertNotIn("[…recortado", reduced)

    def test_dedupe_keeps_almost_equal_blocks_and_the_limit_notice(self):
        work = self.root / "ctx"
        self.sections(work, 2000)
        task = dict(id="T001", refs=["RF-001", "RF-003", "RF-001"])
        reduced = spec.context(work, task, dedupe=True)
        self.assertEqual((reduced.count("### RF-001"), reduced.count("### RF-003")), (1, 1))
        self.sections(work, 6000)
        long = spec.context(work, task, dedupe=True)
        self.assertEqual(long.count("### RF-001"), 1)
        self.assertTrue(long.endswith("consulta el documento completo si lo necesitas]"))
        self.assertEqual(spec.context(work, task, dedupe=True), spec.context(work, task, dedupe=True))

    def review_project(self):
        return (dict(mode="spec", name="Plan", goal="Objetivo", head="1" * 40, check="python3 -m unittest"),
                dict(id="T001", phase="QA", title="Validar", accept="Criterio completo. " + "x" * 9500,
                     check="python3 -m unittest -v t", note="NOTA-DE-DESARROLLO", visual=True))

    def test_new_review_after_fix_requires_current_evidence_without_development_notes(self):
        p, t = self.review_project()
        for turns, expected in ((0, "Revisión de la entrega actual"), (1, "tras 1 vuelta a corrección"),
                                 (3, "tras 3 vueltas a corrección")):
            with self.subTest(turns=turns):
                text = brief(p, dict(t, qa=turns, reason=""), False, display=True, vision=True)
                self.assertNotIn("NOTA-DE-DESARROLLO", text)
                self.assertNotIn("Primer intento", text)
                self.assertIn(expected, text)
                for kept in ("Criterio completo. " + "x" * 9500, "Comando de comprobación: python3 -m unittest -v t",
                             "Base Git: " + "1" * 40, "Playwright", "CUS|T001|",
                             "Comprueba primero el criterio con una prueba focalizada",
                             "nunca de notas de desarrollo", "solo si cambian las condiciones o falta evidencia"):
                    self.assertIn(kept, text)
        self.assertIn("NOTA-DE-DESARROLLO", brief(p, dict(t, phase="FIX"), False))
        self.assertIn("Primer intento", brief(p, dict(t, phase="DEV", note=""), False))

    def test_supervisor_instruction_for_the_same_delivery_is_kept(self):
        p, t = self.review_project()
        text = brief(p, dict(t, reason="QA_DIRTY", note="La revisión anterior modificó a.py", qa=1), False)
        self.assertIn("La revisión anterior modificó a.py", text)
        self.assertNotIn("NOTA-DE-DESARROLLO", text)

    def test_continuations_keep_the_limit_guidance_and_the_independent_check(self):
        p, t = self.review_project()
        limit = nudge(p, t, "QA_LIMIT", QA_LIMIT_GUIDANCE)
        self.assertIn(QA_LIMIT_GUIDANCE, limit)
        silent = nudge(p, t, "SILENT", "")
        self.assertIn("Ejecuta la comprobación en esta continuación antes de emitir OK", silent)
        for text in (limit, silent):
            self.assertIn("nunca de notas de desarrollo", text)
            self.assertIn("solo si cambian las condiciones", text)
        audit = dict(t, audit=True)
        self.assertNotIn("nunca de notas de desarrollo", nudge(p, audit, "SILENT", ""))
        self.assertIn("Primer intento", brief(p, dict(audit, note=""), False))

    def test_execute_dedupes_only_ordinary_reviews_and_hides_development_notes(self):
        work = self.root / "sdd"
        repo(work)
        write_spec(work)
        (work / ".gitignore").write_text(".custodia/\n")
        git(work, "add", "-A")
        git(work, "commit", "-qm", "spec")
        pid = self.o.change(dict(action="create", name="Plan", mode="spec", location="existing", path=str(work)))
        self.o.change(dict(action="resume", id=pid))
        seen = []

        def invoke(target, *args):
            seen.append(args[2])
            if len(seen) == 1:
                (target / "producto.txt").write_text("entrega")
            return dict(result="OK", note="NOTA-DE-DESARROLLO", session="ses")

        for phase in ("DEV", "QA"):
            snapshot = self.claim()
            with (patch("core.office.sandbox.invoke", side_effect=invoke),
                  patch("core.office.sandbox.check"),
                  patch("core.office.spec.context", wraps=spec.context) as context):
                out = self.o.execute(snapshot)
                self.o.finish(snapshot, out)
            self.assertEqual(context.call_args.kwargs.get("dedupe"), phase == "QA")
        self.assertIn("Revisión de la entrega actual", seen[1])
        self.assertNotIn("NOTA-DE-DESARROLLO", seen[1])
        self.assertEqual(self.item(pid)["tasks"][0]["status"], "done")
