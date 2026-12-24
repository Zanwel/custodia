import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from test_core import Base, job

from core import office, sandbox
from core.common import Fault, git, git_read_limited
from core.office import copy_repository

KIB = 1024
MIB = 1024 * KIB


def commit_file(work, name, data, label):
    path = work / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    git(work, "add", "-A")
    git(work, "commit", "-qm", label)


def make_repo(work, commits=5, size=64 * KIB):
    """Repositorio sintético: un archivo estable y otro que se reescribe con contenido aleatorio."""
    work.mkdir(parents=True, exist_ok=True)
    git(work, "init", "-q", "-b", "main")
    commit_file(work, "estable.txt", b"estable\n" * 200, "base")
    for number in range(commits):
        commit_file(work, "datos.bin", os.urandom(size), f"cambio {number}")
    return work


def folder_size(path):
    return sum(f.stat().st_size for f in Path(path).rglob("*") if f.is_file() and not f.is_symlink())


def head_size(work):
    rows = git(work, "ls-tree", "-r", "-l", "HEAD").splitlines()
    return sum(int(row.split()[3]) for row in rows)


class Copies(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.tmp = self.root / "tmp"
        self.tmp.mkdir()
        self.skip = shutil.ignore_patterns(".custodia")
        self.notes = []
        patcher = patch("core.office.LIGHT_LIMIT", 0)
        patcher.start()
        self.addCleanup(patcher.stop)

    def copy(self, work, name="copia", tmp=None):
        dest = self.root / name
        copy_repository(work, dest, self.skip, tmp or self.tmp, self.notes.append)
        return dest

    def test_light_copy_keeps_two_commits_with_a_clean_status(self):
        work = make_repo(self.root / "original", commits=5)
        copy = self.copy(work)
        self.assertEqual(git(copy, "rev-list", "--count", "HEAD"), "2")
        self.assertEqual(git(copy, "rev-parse", "HEAD"), git(work, "rev-parse", "HEAD"))
        self.assertEqual(git(copy, "status", "--porcelain"), "")
        self.assertIn("datos.bin", git(copy, "diff", "HEAD~1", "--stat"))
        self.assertEqual(self.notes, [])
        self.assertEqual((copy / "datos.bin").read_bytes(), (work / "datos.bin").read_bytes())

    def test_size_does_not_grow_with_history_and_stays_proportional_to_head(self):
        short = self.copy(make_repo(self.root / "corto", commits=5, size=256 * KIB), "copia-corta")
        other = self.root / "otro"
        other.mkdir()
        tmp = other / "tmp"
        tmp.mkdir()
        long_work = make_repo(self.root / "largo", commits=30, size=256 * KIB)
        long = self.root / "copia-larga"
        copy_repository(long_work, long, self.skip, tmp, self.notes.append)
        a, b = folder_size(short / ".git"), folder_size(long / ".git")
        self.assertLessEqual(abs(a - b), max(MIB, 0.05 * max(a, b)))
        self.assertLessEqual(b, 2.5 * head_size(long_work) + 5 * MIB)
        self.assertLess(b, folder_size(long_work / ".git"))
        self.assertEqual(git(long, "rev-list", "--count", "HEAD"), "2")

    def test_path_with_spaces_and_no_remote_traces(self):
        work = make_repo(self.root / "con espacios y ñ #1 %20 ?x", commits=3)
        copy = self.copy(work)
        self.assertEqual(git(copy, "rev-list", "--count", "HEAD"), "2")
        self.assertEqual(git(copy, "remote"), "")
        packed = copy / ".git/packed-refs"
        self.assertNotIn("refs/remotes", packed.read_text() if packed.exists() else "")
        self.assertFalse((copy / ".git/refs/remotes").exists())
        self.assertNotIn(str(work), (copy / ".git/config").read_text())
        self.assertEqual((copy / ".git/config").read_bytes(), (work / ".git/config").read_bytes())

    def test_each_copy_takes_the_index_of_that_moment_and_builds_the_light_git_once(self):
        work = make_repo(self.root / "original", commits=3)
        (work / ".git/info/exclude").write_text("ignorado.tmp\n")
        (work / ".git/info").mkdir(exist_ok=True)
        (work / ".git/info/attributes").write_text("*.bin -diff\n")
        with patch("core.office.build_light_git", wraps=office.build_light_git) as build:
            first = self.copy(work, "uno")
            (work / "nuevo.txt").write_text("preparado")
            git(work, "add", "nuevo.txt")
            second = self.copy(work, "dos")
            self.assertEqual(build.call_count, 1)
        self.assertEqual(git(first, "diff", "--cached", "--name-only"), "")
        self.assertEqual(git(second, "diff", "--cached", "--name-only"), "nuevo.txt")
        self.assertEqual(git(second, "status", "--porcelain"), "A  nuevo.txt")
        self.assertEqual((second / ".git/info/exclude").read_text(), "ignorado.tmp\n")
        self.assertEqual((second / ".git/info/attributes").read_text(), "*.bin -diff\n")

    def test_file_mode_setting_of_the_original_is_kept(self):
        work = make_repo(self.root / "original", commits=3)
        git(work, "config", "core.fileMode", "false")
        os.chmod(work / "estable.txt", 0o755)
        self.assertEqual(git(work, "status", "--porcelain"), "")
        copy = self.copy(work)
        self.assertEqual(git(copy, "config", "core.fileMode"), "false")
        self.assertEqual(git(copy, "status", "--porcelain"), "")

    def test_repositories_that_cannot_be_lightened_get_a_complete_copy(self):
        for case in ("submodule", "alternates", "shallow", "splitindex"):
            with self.subTest(case=case):
                work = make_repo(self.root / case, commits=4)
                if case == "submodule":
                    commit = git(work, "rev-parse", "HEAD")
                    git(work, "update-index", "--add", "--cacheinfo", f"160000,{commit},vendor/sub")
                    (work / "vendor/sub").mkdir(parents=True)
                elif case == "alternates":
                    (work / ".git/objects/info").mkdir(parents=True, exist_ok=True)
                    (work / ".git/objects/info/alternates").write_text(str(work / ".git/objects") + "\n")
                elif case == "splitindex":
                    git(work, "config", "core.splitIndex", "true")
                    (work / "otro.txt").write_text("x")
                    git(work, "add", "otro.txt")
                    git(work, "update-index", "--split-index")
                    self.assertTrue(list((work / ".git").glob("sharedindex.*")))
                else:
                    (work / ".git/shallow").write_text("")
                notes = []
                tmp = self.root / f"tmp-{case}"
                tmp.mkdir()
                dest = self.root / f"copia-{case}"
                copy_repository(work, dest, self.skip, tmp, notes.append)
                self.assertEqual(git(dest, "rev-list", "--count", "HEAD"), "5")
                if case == "splitindex":
                    self.assertIn("índice dividido", notes[0])
                    self.assertTrue(git(dest, "status", "--porcelain").startswith("A"))
                self.assertEqual(len(notes), 1)
                self.assertIn("Copias completas", notes[0])
                self.assertTrue((tmp / "light-off").exists())

    def test_a_failed_clone_falls_back_to_the_complete_copy_once(self):
        work = make_repo(self.root / "original", commits=4)
        real = office.git

        def broken(folder, *args, **kwargs):
            if "clone" in args:
                raise Fault("clon simulado fallido")
            return real(folder, *args, **kwargs)

        with patch("core.office.git", side_effect=broken):
            first = self.copy(work, "uno")
            second = self.copy(work, "dos")
        for copy in (first, second):
            self.assertEqual(git(copy, "rev-list", "--count", "HEAD"), "5")
            self.assertEqual(git(copy, "status", "--porcelain"), "")
        self.assertEqual(len(self.notes), 1)
        self.assertIn("clon simulado fallido", self.notes[0])

    def test_below_the_threshold_the_copy_is_the_current_one(self):
        work = make_repo(self.root / "original", commits=4)
        with patch("core.office.LIGHT_LIMIT", 1 << 40), patch("core.office.build_light_git") as build:
            copy = self.copy(work)
        build.assert_not_called()
        names = lambda base: sorted(str(p.relative_to(base)) for p in Path(base).rglob("*"))
        self.assertEqual(names(copy / ".git"), names(work / ".git"))
        self.assertEqual(git(copy, "rev-list", "--count", "HEAD"), "5")
        self.assertEqual(self.notes, [])

    def test_the_custodia_folder_is_still_skipped(self):
        work = make_repo(self.root / "original", commits=3)
        (work / ".custodia").mkdir()
        (work / ".custodia/nota.md").write_text("fuera de Git")
        copy = self.copy(work)
        self.assertFalse((copy / ".custodia").exists())


class Integration(Base):
    def test_review_and_check_copies_use_the_light_git(self):
        pid = self.create()
        work = self.root / "uno"
        for number in range(4):
            commit_file(work, "datos.bin", os.urandom(KIB), f"cambio {number}")
        snapshot = self.claim()
        self.o.finish(snapshot, dict(result="OK", note="listo", head=git(work, "rev-parse", "HEAD")))
        seen = {}

        def review(target, *args):
            seen["review"] = git(target, "rev-list", "--count", "HEAD")
            return dict(result="OK", session="ses_qa", note="Bien")

        def gate(folder, *args):
            seen["gate"] = git(folder, "rev-list", "--count", "HEAD")

        snapshot = self.claim()
        with patch("core.office.LIGHT_LIMIT", 0), patch("core.office.sandbox.invoke", side_effect=review), \
                patch("core.office.sandbox.check", side_effect=gate):
            out = self.o.execute(snapshot)
        self.assertEqual(seen, dict(review="2", gate="2"))
        self.assertEqual(out["result"], "OK")
        self.assertGreater(int(git(work, "rev-list", "--count", "HEAD")), 2)

    def test_the_reason_for_a_complete_copy_reaches_the_history(self):
        pid = self.create()
        work = self.root / "uno"
        commit = git(work, "rev-parse", "HEAD")
        git(work, "update-index", "--add", "--cacheinfo", f"160000,{commit},vendor/sub")
        git(work, "commit", "-qm", "gitlink")
        (work / "vendor/sub").mkdir(parents=True)
        snapshot = self.claim()
        self.o.finish(snapshot, dict(result="OK", note="listo", head=git(work, "rev-parse", "HEAD")))
        snapshot = self.claim()
        with patch("core.office.LIGHT_LIMIT", 0), \
                patch("core.office.sandbox.invoke", return_value=dict(result="OK", session="s", note="Bien")), \
                patch("core.office.sandbox.check"):
            out = self.o.execute(snapshot)
            self.o.finish(snapshot, out)
        texts = [e["text"] for e in self.item(pid)["events"] if e["kind"] == "git"]
        self.assertTrue(any("Copias completas" in text and "submódulos" in text for text in texts), texts)


class Growth(Base):
    """Aviso de crecimiento del repositorio gestionado (SPEC-006 T006)."""

    def develop(self, size, result="YIELD"):
        snapshot = self.claim()

        def work(target, *args):
            (target / "captura.bin").write_bytes(os.urandom(size))
            return dict(result=result, session="ses_dev", note="Listo")

        with patch("core.office.sandbox.invoke", side_effect=work), patch("core.office.sandbox.check"):
            out = self.o.execute(snapshot)
        self.o.finish(snapshot, out)
        return out

    def warnings(self, pid):
        return [e["text"] for e in self.item(pid)["events"] if e["kind"] == "git" and "almacén" in e["text"]]

    def test_a_large_checkpoint_warns_once_per_task_and_threshold(self):
        pid = self.create()
        with patch("core.office.GROWTH_LIMIT", 20 * KIB), patch("core.office.GROWTH_TOTAL", 1 << 40):
            out = self.develop(64 * KIB)
            self.assertGreater(out["growth"]["delta"], 20 * KIB)
            self.assertEqual(len(self.warnings(pid)), 1)
            text = self.warnings(pid)[0]
            for phrase in ("T001", "creció", "MiB", "almacén ocupa", "capturas", "versionan"):
                self.assertIn(phrase, text)
            self.assertEqual(job(self.item(pid))["growth_warned"], ["delta"])
            self.assertEqual(job(self.item(pid))["phase"], "DEV")
            second = self.develop(64 * KIB)
            self.assertGreater(second["growth"]["delta"], 20 * KIB)
            self.assertEqual(len(self.warnings(pid)), 1)

    def test_a_checked_delivery_keeps_the_warning(self):
        """El checkpoint se adelanta a la comprobación sin ocultar el aumento (SPEC-025 T003)."""
        pid = self.create()
        with patch("core.office.GROWTH_LIMIT", 20 * KIB), patch("core.office.GROWTH_TOTAL", 1 << 40):
            out = self.develop(64 * KIB, "OK")
        self.assertEqual(out["result"], "OK")
        self.assertGreater(out["growth"]["delta"], 20 * KIB)
        self.assertEqual(len(self.warnings(pid)), 1)
        self.assertEqual(job(self.item(pid))["phase"], "QA")

    def test_both_thresholds_are_evaluated_and_each_warns_once(self):
        pid = self.create()
        with patch("core.office.GROWTH_LIMIT", 20 * KIB), patch("core.office.GROWTH_TOTAL", 100 * KIB):
            first = self.develop(64 * KIB)
            self.assertLess(first["growth"]["total"], 100 * KIB)
            self.assertEqual(job(self.item(pid))["growth_warned"], ["delta"])
            self.assertEqual(len(self.warnings(pid)), 1)
            second = self.develop(64 * KIB)
            self.assertGreater(second["growth"]["total"], 100 * KIB)
            self.assertEqual(job(self.item(pid))["growth_warned"], ["delta"])
            self.assertEqual(self.item(pid)["growth_total"], second["growth"]["total"])
            self.assertEqual(len(self.warnings(pid)), 2)
            self.develop(64 * KIB)
            self.assertEqual(len(self.warnings(pid)), 2)

    def test_both_thresholds_in_one_checkpoint_give_one_event_and_two_marks(self):
        pid = self.create()
        with patch("core.office.GROWTH_LIMIT", 20 * KIB), patch("core.office.GROWTH_TOTAL", 10 * KIB):
            first = self.develop(64 * KIB)
            self.develop(64 * KIB)
        self.assertEqual(job(self.item(pid))["growth_warned"], ["delta"])
        self.assertEqual(self.item(pid)["growth_total"], first["growth"]["total"])
        self.assertEqual(len(self.warnings(pid)), 1)

    def test_a_failing_measurement_does_not_lose_the_checkpoint(self):
        pid = self.create()
        work = self.root / "uno"
        before = git(work, "rev-parse", "HEAD")
        for failing in ("before", "after"):
            with self.subTest(failing=failing):
                calls = []

                def measure(folder):
                    calls.append(folder)
                    if failing == "before" or len(calls) > 1:
                        raise Fault("count-objects falló")
                    return 0

                with patch("core.office.store_bytes", side_effect=measure):
                    out = self.develop(8 * KIB)
                self.assertNotIn("growth", out)
                self.assertNotEqual(git(work, "rev-parse", "HEAD"), before)
                self.assertEqual(out["head"], git(work, "rev-parse", "HEAD"))
                before = git(work, "rev-parse", "HEAD")
        self.assertEqual(self.warnings(pid), [])

    def test_a_malformed_warning_list_is_normalized(self):
        for value in (None, "delta", 3, {"a": 1}, ["otro", 4]):
            with self.subTest(value=value):
                self.setUp()
                pid = self.create()
                job(self.item(pid))["growth_warned"] = value
                with patch("core.office.GROWTH_LIMIT", 20 * KIB), patch("core.office.GROWTH_TOTAL", 1 << 40):
                    self.develop(64 * KIB)
                self.assertEqual(job(self.item(pid))["growth_warned"], ["delta"])
                self.assertEqual(len(self.warnings(pid)), 1)

    def test_a_small_checkpoint_does_not_warn(self):
        pid = self.create()
        with patch("core.office.GROWTH_LIMIT", 1 << 30), patch("core.office.GROWTH_TOTAL", 1 << 40):
            out = self.develop(2 * KIB)
        self.assertIn("growth", out)
        self.assertEqual(self.warnings(pid), [])
        self.assertNotIn("growth_warned", job(self.item(pid)))

    def test_the_total_threshold_warns_separately(self):
        pid = self.create()
        with patch("core.office.GROWTH_LIMIT", 1 << 30), patch("core.office.GROWTH_TOTAL", 10 * KIB):
            first = self.develop(64 * KIB)
            self.develop(64 * KIB)
        self.assertEqual(len(self.warnings(pid)), 1)
        self.assertNotIn("creció", self.warnings(pid)[0])
        self.assertIn("El almacén del repositorio ocupa", self.warnings(pid)[0])
        self.assertNotIn("growth_warned", job(self.item(pid)))
        self.assertEqual(self.item(pid)["growth_total"], first["growth"]["total"])

    def sizes(self, pid, *rows):
        """Un turno por cada par de MiB (almacén antes, después) y el número de avisos tras cada uno."""
        seen = []
        for before, after in rows:
            with patch("core.office.store_bytes", side_effect=[before << 20, after << 20]):
                self.develop(1)
            seen.append(len(self.warnings(pid)))
        return seen

    def test_the_total_repeats_only_after_another_gibibyte(self):
        """SPEC-032 T003: una vez por proyecto y otra por cada GiB, también dentro de la misma tarea."""
        pid = self.create()
        self.assertEqual(self.sizes(pid, (2047, 2048), (2048, 2049), (2049, 2050), (3072, 3073), (3073, 3074)),
                         [0, 1, 1, 1, 2])
        self.assertEqual(self.item(pid)["growth_total"], 3074 << 20)
        self.load()
        job(self.item(pid)).pop("growth_warned", None)  # Como al aprobar una tarea y empezar otra.
        self.assertEqual(self.sizes(pid, (3074, 3075), (4097, 4099)), [2, 3])
        self.assertFalse(any("creció" in text for text in self.warnings(pid)))

    def test_a_compacted_store_lowers_the_reference(self):
        """SPEC-035 T004: si el almacén mengua, el siguiente aviso se cuenta desde su nuevo tamaño."""
        pid = self.create()
        self.item(pid)["growth_total"] = 12 << 30
        self.assertEqual(self.sizes(pid, (1024, 1024)), [0])
        self.assertEqual(self.item(pid)["growth_total"], 1024 << 20)
        self.assertEqual(self.sizes(pid, (2040, 2050)), [1])
        # La bajada cuenta aunque sea pequeña y no avisa por sí misma.
        self.assertEqual(self.sizes(pid, (2050, 2049), (3070, 3073), (3073, 3074)), [1, 1, 2])
        # Volver al tamaño anterior tras bajar menos de 1 GiB no repite el aviso.
        self.assertEqual(self.sizes(pid, (3074, 2100), (3000, 3074), (3123, 3125)), [2, 2, 3])
        self.assertFalse(any("creció" in text for text in self.warnings(pid)))
        # Sin medición no cambia la referencia.
        with patch("core.office.store_bytes", side_effect=Fault("count-objects falló")):
            self.develop(1)
        self.assertEqual(self.item(pid)["growth_total"], 3125 << 20)

    def test_a_growth_warning_does_not_replace_the_total_one(self):
        pid = self.create()
        self.assertEqual(self.sizes(pid, (1700, 1900)), [1])
        self.assertNotIn("growth_total", self.item(pid))
        self.assertEqual(self.sizes(pid, (2049, 2050)), [2])
        # Un aviso que solo se debe al aumento no desplaza la referencia del tamaño total.
        job(self.item(pid)).pop("growth_warned")
        self.assertEqual(self.sizes(pid, (2050, 2900)), [3])
        self.assertEqual(self.item(pid)["growth_total"], 2050 << 20)
        self.assertIn("creció 850 MiB en este punto de control y su almacén ocupa 2900 MiB", self.warnings(pid)[-1])
        self.assertEqual(self.sizes(pid, (3074, 3075)), [4])

    def test_a_malformed_total_is_read_as_missing(self):
        for value in (None, "2050", True, -1, 2.5, [], {}):
            with self.subTest(value=value):
                self.setUp()
                pid = self.create()
                self.item(pid)["growth_total"] = value
                self.assertEqual(self.sizes(pid, (2050, 2051), (2051, 2052)), [1, 1])
                self.assertEqual(self.item(pid)["growth_total"], 2051 << 20)

    def test_the_warning_list_is_cleared_when_the_task_is_approved(self):
        pid = self.create()
        with patch("core.office.GROWTH_LIMIT", 20 * KIB), patch("core.office.GROWTH_TOTAL", 1 << 40):
            self.develop(64 * KIB)
        task = job(self.item(pid))
        self.assertEqual(task["growth_warned"], ["delta"])
        with patch("core.office.GROWTH_LIMIT", 1 << 30), patch("core.office.GROWTH_TOTAL", 1 << 40):
            self.develop(1, result="OK")
        self.assertEqual(job(self.item(pid))["phase"], "QA")
        self.assertEqual(job(self.item(pid))["growth_warned"], ["delta"])
        snapshot = self.claim()
        with patch("core.office.sandbox.invoke", return_value=dict(result="OK", session="s", note="Bien")), \
                patch("core.office.sandbox.check"):
            self.o.finish(snapshot, self.o.execute(snapshot))
        self.assertEqual(self.item(pid)["status"], "done")
        self.assertNotIn("growth_warned", self.item(pid)["tasks"][0])

    def test_store_bytes_counts_loose_and_packed_objects(self):
        with tempfile.TemporaryDirectory() as d:
            work = make_repo(Path(d) / "r", commits=3, size=64 * KIB)
            loose = office.store_bytes(work)
            git(work, "gc", "-q")
            packed = office.store_bytes(work)
        self.assertGreater(loose, 100 * KIB)
        self.assertGreater(packed, 100 * KIB)


class ImageCheckpoints(Base):
    def test_counts_unique_destination_blobs_and_preserves_binary_paths(self):
        for fmt in ("sha1", "sha256"):
            with self.subTest(format=fmt):
                work = self.root / fmt
                work.mkdir()
                git(work, "init", "-q", "--object-format=" + fmt)
                for name in ("viejo.JPG", "borrar.webp", "mover.gif"):
                    (work / name).write_bytes(name.encode())
                before = office.checkpoint(work, "base")
                identical = b"a" * 1024
                (work / "nueva\n.PNG").write_bytes(identical)
                (work / "viejo.JPG").write_bytes(identical)
                (work / "borrar.webp").unlink()
                (work / "código.py").write_text("print(1)")
                (work / "enlace.avif").symlink_to(self.root / "ausente")
                after = office.checkpoint(work, "cambio")
                self.assertEqual(office.checkpoint_images(work, before, after, threading.Event()),
                                 dict(added=1, updated=1, size=1024))
                (work / "mover.gif").rename(work / "movida.gif")
                moved = office.checkpoint(work, "renombre")
                self.assertEqual(office.checkpoint_images(work, after, moved, threading.Event()),
                                 dict(added=1, updated=0, size=len(b"mover.gif")))

    def test_two_diagnostics_with_independent_growth_warning_and_no_empty_commit(self):
        pid = self.create()
        work = self.root / "uno"

        def turn(data):
            def develop(target, *args):
                if data:
                    (target / "secreto-sintético.png").write_bytes(data)
                return dict(result="YIELD", session="ses_dev", note="Listo")

            snapshot = self.claim()
            with patch("core.office.sandbox.invoke", side_effect=develop):
                result = self.o.execute(snapshot)
            self.o.finish(snapshot, result)
            return result

        with patch("core.office.GROWTH_LIMIT", 0), patch("core.office.GROWTH_TOTAL", 1 << 60):
            first = turn(b"uno")
            second = turn(b"segundo")
            with patch("core.office.git_read_limited") as read:
                empty = turn(b"")
            read.assert_not_called()
        self.assertNotEqual(first["head"], second["head"])
        self.assertEqual(second["head"], empty["head"])
        messages = [row["text"] for row in self.item(pid)["events"] if row["kind"] == "git"]
        images = [msg for msg in messages if msg.startswith("Imágenes versionadas")]
        self.assertEqual(len(images), 2)
        self.assertIn("1 nueva, 0 actualizadas · 3 bytes", images[0])
        self.assertIn("0 nuevas, 1 actualizada · 7 bytes", images[1])
        self.assertEqual(sum("creció" in msg for msg in messages), 1)
        self.assertNotIn("secreto-sintético", " ".join(messages))
        self.assertEqual((work / "secreto-sintético.png").read_bytes(), b"segundo")

    def test_diagnostic_error_preserves_checkpoint_and_verdict(self):
        pid = self.create()
        snapshot = self.claim()

        def develop(work, *args):
            (work / "ejemplo.png").write_bytes(b"legitima")
            return dict(result="YIELD", session="ses_dev", note="Listo")

        with patch("core.office.sandbox.invoke", side_effect=develop), \
                patch("core.office.git_read_limited", side_effect=Fault("ruta-sintética privada")):
            out = self.o.execute(snapshot)
        self.assertEqual(out["result"], "YIELD")
        self.assertEqual(git(self.root / "uno", "show", "HEAD:ejemplo.png"), "legitima")
        self.o.finish(snapshot, out)
        git_events = [e["text"] for e in self.item(pid)["events"] if e["kind"] == "git"]
        self.assertIn("Medición de imágenes versionadas incompleta", git_events)
        self.assertNotIn("ruta-sintética", " ".join(git_events))
        self.assertEqual(self.item(pid)["head"], out["head"])

    def test_a_pause_does_not_announce_an_incomplete_measurement(self):
        """SPEC-032 T003: la pausa cancela la medición a propósito."""
        pid = self.create()
        snapshot = self.claim()

        def develop(work, *args):
            (work / "ejemplo.png").write_bytes(b"parcial")
            self.o.change(dict(action="pause", id=pid))
            return dict(result="STOP", session="ses_dev", note="Sesión pausada")

        with patch("core.office.sandbox.invoke", side_effect=develop):
            out = self.o.execute(snapshot)
        self.o.finish(snapshot, out)
        self.assertEqual((self.item(pid)["status"], self.item(pid)["head"]), ("paused", out["head"]))
        self.assertEqual(git(self.root / "uno", "show", "HEAD:ejemplo.png"), "parcial")
        events = [e["text"] for e in self.item(pid)["events"]]
        self.assertTrue(any("Checkpoint" in text for text in events))
        self.assertFalse(any("Medición de imágenes" in text for text in events))

    def test_record_limit_and_batch_format(self):
        work = make_repo(self.root / "uno", commits=0)
        before = git(work, "rev-parse", "HEAD")
        (work / "uno.png").write_bytes(b"imagen")
        (work / "dos").write_text("código")
        after = office.checkpoint(work, "cambio")
        stop = threading.Event()
        with patch("core.office.IMAGE_RECORD_LIMIT", 1):
            self.assertIsNone(office.checkpoint_images(work, before, after, stop))
        with patch("core.office.IMAGE_LIMIT", 30):
            self.assertIsNone(office.checkpoint_images(work, before, after, stop))
        blob = git(work, "rev-parse", "HEAD:uno.png").encode()
        raw = git(work, "diff-tree", "-r", "--raw", "--no-commit-id", "-z", before, after, raw=True)
        for response in (b"", blob + b" tree 6\n", blob + b" blob -6\n"):
            with patch("core.office.git_read_limited", side_effect=[raw, response]):
                self.assertIsNone(office.checkpoint_images(work, before, after, stop))
        stop.set()
        self.assertIsNone(office.checkpoint_images(work, before, after, stop))

    def test_reader_times_out_without_stdout_and_cancels(self):
        for cancel in (False, True):
            with self.subTest(cancel=cancel):
                stop = threading.Event()
                timer = threading.Timer(0.1, stop.set)
                if cancel:
                    timer.start()
                self.addCleanup(timer.cancel)
                with patch("core.common._git_command",
                           return_value=([sys.executable, "-c", "import time; time.sleep(20)"], {})):
                    start = time.monotonic()
                    with self.assertRaises(Fault):
                        git_read_limited(self.root, "diff-tree", deadline=start + (5 if cancel else 0.1),
                                         limit=8, stop=stop)
                    self.assertLess(time.monotonic() - start, 3)


class CaptureHistory(Base):
    def test_temporary_output_preserves_assets_and_avoids_new_capture_blobs(self):
        base = make_repo(self.root / "base", commits=0)
        commit_file(base, "referencia.png", b"referencia inicial", "imagen de referencia")
        initial = git(base, "rev-parse", "HEAD")

        def counts(work):
            paths = git(work, "ls-files", "referencia.png", "recurso.png").splitlines()
            reachable = git(work, "rev-list", "--objects", "HEAD").splitlines()
            blobs = {line.split()[0] for line in reachable if line.endswith((" referencia.png", " recurso.png"))}
            return len(paths), len(blobs)

        for name, output in (
            ("temporal", '"$CUSTODIA_SCREENSHOTS_DIR/diagnostico.png"'),
            ("control", "referencia.png"),
        ):
            work = self.root / name
            shutil.copytree(base, work)
            pid = self.create(name, location="existing", path=str(work))
            with (work / ".git/info/exclude").open("a") as rules:
                rules.write("/referencia.png\n")
            self.assertEqual(git(work, "rev-parse", "HEAD"), initial)
            self.assertEqual(git(work, "check-ignore", "--no-index", "referencia.png"), "referencia.png")
            history = [counts(work)]

            for step in (1, 2, 3, 4):
                snapshot = self.claim()
                command = f"printf 'captura-{step}' > {output}" if step < 4 else "true"
                if step == 1:
                    command += " && printf 'recurso estable' > recurso.png"

                def invoke(target, *args):
                    office.sandbox.check(target, self.root / "generador.log", command, threading.Event())
                    return dict(result="YIELD", session="ses_dev", note="Listo")

                with patch("core.office.sandbox.invoke", side_effect=invoke):
                    result = self.o.execute(snapshot)
                self.o.finish(snapshot, result)
                history.append(counts(work))
                self.assertEqual(result["head"] == snapshot["head"], step == 4 or (name == "temporal" and step > 1))
            self.assertEqual(git(work, "show", "HEAD:recurso.png"), "recurso estable")
            self.assertFalse((work / "diagnostico.png").exists())
            events = [row["text"] for row in self.item(pid)["events"]
                      if row["text"].startswith("Imágenes versionadas")]
            if name == "temporal":
                self.assertEqual(git(work, "show", "HEAD:referencia.png"), "referencia inicial")
                self.assertEqual(history, [(1, 1), (2, 2), (2, 2), (2, 2), (2, 2)])
                self.assertEqual(len(events), 1)
                self.assertIn("1 nueva, 0 actualizadas", events[0])
            else:
                self.assertEqual(git(work, "show", "HEAD:referencia.png"), "captura-3")
                self.assertEqual(history, [(1, 1), (2, 3), (2, 4), (2, 5), (2, 5)])
                self.assertEqual(len(events), 3)
                self.assertIn("1 nueva, 1 actualizada", events[0])
                self.assertTrue(all("0 nuevas, 1 actualizada" in event for event in events[1:]))
            print(f"{name}: (rutas, blobs) {history}. Eventos: {len(events)}", flush=True)
            if "CUSTODIA_CAPTURE_HISTORY_DETAIL" in os.environ:
                for query in (
                    ("ls-files", "--", "referencia.png", "recurso.png", "diagnostico.png"),
                    ("diff-tree", "--name-status", "--no-commit-id", "-r", "HEAD"),
                    ("log", "--oneline", "--", "referencia.png"),
                    ("count-objects", "-vH"),
                ):
                    print("git", *query)
                    print(git(work, *query))
            self.o.change(dict(action="pause", id=pid))



TREES = ("review", "gate-1", "gate-2", "light-git")


def trees(tmp):
    return sorted(child.name for child in Path(tmp).iterdir() if child.name in TREES)


class Release(Base):
    """SPEC-008 T003: cada copia de QA y de comprobación se libera en cuanto se agota."""

    def qa(self, review=None, check=None, light=False):
        self.create()
        work = self.root / "uno"
        for number in range(3):
            commit_file(work, "datos.bin", os.urandom(KIB), f"cambio {number}")
        self.o.finish(self.claim(), dict(result="OK", note="listo", head=git(work, "rev-parse", "HEAD")))
        snapshot = self.claim()
        self.assertEqual(snapshot["tasks"][0]["phase"], "QA")
        self.temps, self.states, self.seen = [], [], []
        real = self.o.verify_qa_base

        def verify(path, head):
            if self.temps:
                self.states.append(trees(self.temps[0]))
            return real(path, head)

        def invoke(target, *args):
            self.temps.append(Path(target).parent)
            return review(target) if review else dict(result="OK", session="ses_qa", note="Bien")

        def run(folder, log, *args):
            self.seen.append((Path(folder).name, trees(Path(folder).parent), (Path(folder) / "test-results").exists()))
            return check(folder, log) if check else None

        with patch("core.office.LIGHT_LIMIT", 0 if light else 1 << 30), \
                patch("core.office.sandbox.invoke", side_effect=invoke), \
                patch("core.office.sandbox.check", side_effect=run), \
                patch.object(self.o, "verify_qa_base", side_effect=verify):
            out = self.o.execute(snapshot)
        return snapshot, out

    def first_fails_with_attachment(self, folder, log):
        if len(self.seen) == 1:
            (Path(folder) / "test-results").mkdir()
            (Path(folder) / "test-results/trace.zip").write_bytes(b"adjunto")
            raise sandbox.CheckFailed("primer fallo")

    def scenario(self, light):
        snapshot, out = self.qa(check=self.first_fails_with_attachment, light=light)
        extra = ["light-git"] if light else []
        self.assertEqual(out["result"], "OK")
        # La revisión se libera antes de la primera comprobación y cada gate antes del siguiente.
        self.assertEqual(self.states[0], sorted(["review", *extra]))
        self.assertEqual(self.seen[0], ("gate-1", sorted(["gate-1", *extra]), False))
        self.assertEqual(self.seen[1], ("gate-2", sorted(["gate-2", *extra]), False))
        self.assertTrue(all("review" not in s and "gate-1" not in s for s in self.states[1:]))
        attachments = list((self.state / "runs" / snapshot["id"]).glob("*.check.artifacts/**/trace.zip"))
        self.assertEqual([a.read_bytes() for a in attachments], [b"adjunto"])

    def test_one_tree_at_a_time_and_attachments_survive_in_full_mode(self):
        self.scenario(light=False)

    def test_one_tree_at_a_time_and_the_light_git_stays_in_light_mode(self):
        self.scenario(light=True)

    def test_a_dirty_review_is_released_after_its_changes_are_classified(self):
        def review(target):
            (target / "datos.bin").write_bytes(b"modificado")
            return dict(result="OK", session="ses_qa")

        snapshot, out = self.qa(review=review)
        self.assertEqual(out["result"], "QA_DIRTY")
        self.assertEqual(out["qa_changes"][0].path, "datos.bin")
        self.assertFalse((self.temps[0] / "review").exists())
        self.assertEqual(self.seen, [])

    def test_gate_is_released_after_an_interruption(self):
        def check(folder, log):
            raise sandbox.Stop()

        snapshot, out = self.qa(check=check)
        self.assertEqual(out["result"], "STOP")
        self.assertEqual(self.states[0], ["review"])
        self.assertTrue(all(state == [] for state in self.states[1:]))
        self.assertEqual([s[1] for s in self.seen], [["gate-1"]])

    def test_two_failed_checks_never_coexist_and_still_close_as_qa_gate(self):
        def check(folder, log):
            raise sandbox.CheckFailed("fallo " + Path(folder).name)

        snapshot, out = self.qa(check=check)
        self.assertEqual(out["result"], "QA_GATE")
        self.assertEqual([s[1] for s in self.seen], [["gate-1"], ["gate-2"]])
        self.assertTrue(all(state == [] for state in self.states[1:]))

    def test_an_external_link_inside_the_copy_is_not_followed(self):
        outside = self.root / "fuera"
        outside.mkdir()
        (outside / "centinela.txt").write_text("intacto")

        def review(target):
            (target / "enlace").symlink_to(outside)
            return dict(result="OK", session="ses_qa")

        snapshot, out = self.qa(review=review)
        self.assertEqual(out["result"], "OK")
        self.assertEqual((outside / "centinela.txt").read_text(), "intacto")
        self.assertEqual(self.states[0], ["review"])
        self.assertNotIn("review", self.seen[0][1])

    def test_a_failed_release_keeps_the_verdict_and_leaves_cleanup_to_the_context(self):
        real = shutil.rmtree

        def failing(path, *args, **kwargs):
            if Path(path).name == "review":
                raise PermissionError("sin permiso en /ruta/privada")
            return real(path, *args, **kwargs)

        with patch("core.office.shutil.rmtree", side_effect=failing):
            snapshot, out = self.qa()
        self.assertEqual(out["result"], "OK")
        self.assertEqual(out["copy_notes"], [office.RELEASE_NOTE])
        self.assertNotIn("ruta/privada", out["copy_notes"][0])
        self.assertIn("review", self.seen[0][1])
        self.assertFalse(self.temps[0].exists())

    def test_release_copy_only_touches_fixed_direct_children(self):
        tmp = self.root / "libre"
        tmp.mkdir()
        outside = self.root / "externo"
        outside.mkdir()
        (outside / "dato").write_text("intacto")
        (tmp / "review").symlink_to(outside)
        office.release_copy(tmp, "review")
        self.assertFalse((tmp / "review").exists() or (tmp / "review").is_symlink())
        self.assertEqual((outside / "dato").read_text(), "intacto")
        (tmp / "gate-1/sub").mkdir(parents=True)
        (tmp / "gate-1/sub/a").write_text("x")
        (tmp / "gate-1/sub").chmod(0o500)
        office.release_copy(tmp, "gate-1")
        self.assertFalse((tmp / "gate-1").exists())
        (tmp / "light-git").mkdir()
        for bad in ("light-git", "../externo", "work", "/tmp"):
            with self.assertRaises(ValueError):
                office.release_copy(tmp, bad)
        self.assertTrue((tmp / "light-git").is_dir())
        office.release_copy(tmp, "gate-2")

    def test_release_copy_opens_folders_without_permissions_and_never_raises(self):
        tmp = self.root / "libre"
        for mode in (0o000, 0o100, 0o300, 0o500, 0o700):
            with self.subTest(mode=oct(mode)):
                (tmp / "review/a/b").mkdir(parents=True)
                (tmp / "review/a/b/dato").write_text("x")
                (tmp / "review/a/b").chmod(mode)
                (tmp / "review/a").chmod(mode)
                notes = []
                office.release_copy(tmp, "review", notes.append)
                self.assertFalse((tmp / "review").exists())
                self.assertEqual(notes, [])
        with patch("core.office.shutil.rmtree", side_effect=PermissionError("fallo")):
            (tmp / "gate-1").mkdir()
            notes = []
            office.release_copy(tmp, "gate-1", notes.append)
            self.assertEqual(notes, [office.RELEASE_NOTE])

    def test_release_copy_does_not_use_the_python_3_12_only_callback(self):
        calls = []
        (self.root / "gate-2").mkdir()
        with patch("core.office.shutil.rmtree", side_effect=lambda *a, **k: calls.append((a, k))):
            office.release_copy(self.root, "gate-2")
        self.assertEqual([k for _, k in calls], [{}])

if __name__ == "__main__":
    unittest.main()
