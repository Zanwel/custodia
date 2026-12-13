import io
import os
import re
import subprocess
from contextlib import redirect_stdout
from unittest.mock import patch

from test_core import Base, repo

from core import update
from core.common import Fault, git, lock
from core.update import REMOTE

UNIT = "custodia-local.service"


class Updates(Base):
    def setUp(self):
        super().setUp()
        self.remote = self.root / "upstream"
        self.local = self.root / "instalacion"
        (self.remote / "core").mkdir(parents=True)
        self.before = repo(self.remote, {
            "core/__init__.py": "", "custodia": "v1", ".gitignore": ".local/\n.private/\n*.log\n",
        })
        git(self.root, "clone", "-q", "--no-local", str(self.remote), str(self.local))
        self.enterContext(patch.dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                                     GIT_ALLOW_PROTOCOL="file"))
        self.enterContext(patch.object(update, "BASE", self.local))
        self.enterContext(patch.object(update, "DATA", self.local / ".local"))
        self.enterContext(patch.object(update, "REMOTE", re.compile(re.escape(str(self.remote)))))
        self.panel = self.enterContext(patch.object(update, "ping", return_value=None))

    def run_update(self, check=False):
        with redirect_stdout(io.StringIO()) as output:
            update.update(4400, UNIT, check_only=check)
        return output.getvalue()

    def publish(self, name="custodia"):
        path = self.remote / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text("v2")
        git(self.remote, "add", "-f", name)
        git(self.remote, "commit", "-qm", "nueva versión")
        return git(self.remote, "rev-parse", "HEAD")

    def head(self):
        return git(self.local, "rev-parse", "HEAD")

    def test_check_then_fast_forward_keeps_private_data(self):
        for folder in (".local", ".private"):
            (self.local / folder).mkdir()
            (self.local / folder / "estado").write_text("intacto")
        target = self.publish()
        with patch.dict(os.environ, GIT_DIR=str(self.remote / ".git"), GIT_WORK_TREE=str(self.remote)):
            self.assertIn("disponible", self.run_update(check=True))
            self.assertEqual(self.head(), self.before)
            self.assertEqual((self.local / "custodia").read_text(), "v1")
            self.panel.assert_not_called()
            self.assertIn("actualizada", self.run_update())
        self.assertEqual(self.head(), target)
        self.assertEqual((self.local / "custodia").read_text(), "v2")
        self.assertIn("al día", self.run_update())
        self.panel.assert_called_once_with(4400)
        for folder in (".local", ".private"):
            self.assertEqual((self.local / folder / "estado").read_text(), "intacto")

    def test_untracked_modified_and_staged_files(self):
        self.publish()
        pending = self.local / "pendiente"
        pending.write_text("local")
        with self.assertRaisesRegex(Fault, "cambios locales"):
            self.run_update()
        pending.unlink()
        (self.local / "custodia").write_text("edición")
        with self.assertRaisesRegex(Fault, "cambios locales"):
            self.run_update()
        git(self.local, "add", "custodia")
        with self.assertRaisesRegex(Fault, "cambios locales"):
            self.run_update()
        self.assertEqual(self.head(), self.before)
        self.assertEqual(git(self.local, "show", ":custodia"), "edición")

    def test_local_commits_and_divergence(self):
        git(self.local, "commit", "--allow-empty", "-qm", "local")
        local = self.head()
        self.assertIn("1 commit local", self.run_update())
        self.publish()
        with self.assertRaisesRegex(Fault, "divergido"):
            self.run_update()
        self.assertEqual(self.head(), local)

    def test_requires_official_origin_and_main_branch(self):
        for prefix in ("https://github.com/", "git@github.com:", "ssh://git@github.com/"):
            self.assertTrue(REMOTE.fullmatch(prefix + "Zanwel/custodia.git"))
            self.assertFalse(REMOTE.fullmatch(prefix + "Zanwel/custodia-fork.git"))
        self.assertFalse(REMOTE.fullmatch("https://github.com.example.org/Zanwel/custodia.git"))
        git(self.local, "switch", "-c", "otra")
        with self.assertRaisesRegex(Fault, "rama main"):
            self.run_update()
        git(self.local, "switch", "--detach")
        with self.assertRaisesRegex(Fault, "rama main"):
            self.run_update()
        git(self.local, "switch", "main")
        git(self.local, "remote", "set-url", "origin", "https://github.com/Zanwel/custodia-fork.git")
        with self.assertRaisesRegex(Fault, "origin debe"):
            self.run_update()
        self.assertEqual(self.head(), self.before)

    def test_pending_merge_is_preserved(self):
        self.publish()
        pending = self.local / ".git/MERGE_HEAD"
        pending.write_text(self.before + "\n")
        with self.assertRaisesRegex(Fault, "en curso"):
            self.run_update()
        self.assertEqual(self.head(), self.before)
        self.assertTrue(pending.exists())

    def test_failed_fetch_does_not_apply_stale_ref(self):
        self.publish()
        self.run_update(check=True)
        self.remote.rename(self.root / "offline")
        with self.assertRaisesRegex(Fault, "descargar"):
            self.run_update()
        self.assertEqual(self.head(), self.before)

    def test_reject_incoming_private_paths(self):
        self.publish(".local/state.json")
        with self.assertRaisesRegex(Fault, "datos privados"):
            self.run_update()
        self.assertEqual(self.head(), self.before)

    def test_no_overwrite_ignored_file(self):
        self.publish("ejemplo.log")
        path = self.local / "ejemplo.log"
        path.write_text("local")
        with self.assertRaises(Fault):
            self.run_update()
        self.assertEqual(path.read_text(), "local")
        self.assertEqual(self.head(), self.before)

    def test_sessions_exclude_updates_and_updates_exclude_sessions(self):
        self.publish()
        self.create()
        self.create("dos")
        with patch("core.office.BASE", self.local):
            with lock(self.local / "core", False):
                self.assertIsNone(self.claim())
            first, second = self.claim(), self.claim()
            self.done(first, "STOP")
            self.assertIn("disponible", self.run_update(check=True))
            with self.assertRaisesRegex(Fault, "sesión"):
                self.run_update()
            self.assertEqual(self.head(), self.before)
            self.done(second, "STOP")
            self.assertIn("actualizada", self.run_update())

    def test_wrong_port_legacy_or_unrelated_panel(self):
        update.DATA.mkdir()
        with lock(update.DATA / "server.lock"), self.assertRaisesRegex(Fault, "port"):
            update._service(4400, UNIT)
        self.panel.return_value = dict(pid=123)
        with self.assertRaisesRegex(Fault, "anterior"):
            update._service(4400, UNIT)
        self.panel.return_value = dict(pid=123, update_lock=True)
        with patch("core.update.subprocess.run") as run:
            run.return_value.returncode = 0
            for pid, path in [(123, self.remote), (321, self.local)]:
                run.return_value.stdout = f"MainPID={pid}\nWorkingDirectory={path}\n"
                with self.assertRaisesRegex(Fault, "serve"):
                    update._service(4400, UNIT)
            run.return_value.stdout = f"MainPID=123\nWorkingDirectory={self.local}\n"
            self.assertTrue(update._service(4400, UNIT))

    def test_restart_once_after_successful_update(self):
        target = self.publish()
        with patch.object(update, "_service", return_value=True), patch.object(update, "_restart") as restart:
            self.run_update(check=True)
            restart.assert_not_called()
            self.run_update()
            self.assertEqual(self.head(), target)
            self.run_update()
            restart.assert_called_once_with(4400, UNIT)

    def test_identifies_restart_failure(self):
        with patch("core.update.subprocess.run", side_effect=subprocess.CalledProcessError(1, "systemctl")):
            with self.assertRaisesRegex(Fault, "Código actualizado, pero falló el reinicio"):
                update._restart(4400, UNIT)
