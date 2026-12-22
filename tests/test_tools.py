"""Búsqueda de los agentes instalados fuera del PATH del servicio."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_core import repo

from core import agents, common, sandbox
from core.common import DEFAULT
from core.office import Office


def program(path, mode=0o755):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n")
    path.chmod(mode)
    return path


class Home(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.home = self.root / "home"
        self.system = self.root / "sistema"
        self.home.mkdir()
        self.system.mkdir()
        self.enterContext(patch.dict(os.environ, PATH=str(self.system)))
        self.enterContext(patch.object(Path, "home", return_value=self.home))

    def found(self, name):
        path = common.tool(name)
        return path and str(Path(path).relative_to(self.root))


class Search(Home):
    def test_each_place(self):
        self.assertIsNone(self.found("claude"))
        self.assertIsNone(self.found("node"))
        before = dict(os.environ)
        for name in common.AGENTS:
            for folder in (".local/bin", ".opencode/bin", ".npm-global/bin", ".nvm/versions/node/v24.1.0/bin"):
                with self.subTest(name=name, folder=folder):
                    path = program(self.home / folder / name)
                    self.assertEqual(self.found(name), f"home/{folder}/{name}")
                    path.unlink()
        self.assertEqual(dict(os.environ), before)

    def test_path_wins_and_newest_node_comes_first(self):
        for version in ("v9.9.0", "v24.2.0", "v24.19.0", "vieja"):
            program(self.home / f".nvm/versions/node/{version}/bin/node")
            program(self.home / f".nvm/versions/node/{version}/bin/codex")
        self.assertEqual(self.found("node"), "home/.nvm/versions/node/v24.19.0/bin/node")
        self.assertEqual(self.found("codex"), "home/.nvm/versions/node/v24.19.0/bin/codex")
        program(self.system / "codex")
        program(self.system / "node")
        self.assertEqual((self.found("codex"), self.found("node")), ("sistema/codex", "sistema/node"))

    def test_only_agents_and_node_are_searched_outside_the_path(self):
        for name in ("git", "bwrap", "python3", "node"):
            program(self.home / ".local/bin" / name)
        for name in ("git", "bwrap", "python3", "node"):
            self.assertIsNone(self.found(name), name)

    def test_node_outside_its_version_is_rejected(self):
        real = program(self.home / ".local/bin/node")
        link = self.home / ".nvm/versions/node/v24.0.0/bin/node"
        link.parent.mkdir(parents=True)
        link.symlink_to(real)
        self.assertIsNone(self.found("node"))

    def test_a_linked_version_is_rejected(self):
        versions = self.home / ".nvm/versions/node"
        versions.mkdir(parents=True)
        program(self.home / ".local/bin/node")
        program(self.home / "bin/node")
        for target in (self.home / ".local", self.home):
            (versions / "v99.0.0").symlink_to(target)
            self.assertIsNone(self.found("node"), target)
            (versions / "v99.0.0").unlink()

    def test_untrusted_files(self):
        path = program(self.home / ".local/share/claude/versions/2")
        link = self.home / ".local/bin/claude"
        link.parent.mkdir(parents=True)
        link.symlink_to(path)
        self.assertEqual(self.found("claude"), "home/.local/bin/claude")
        for item in (path, path.parent, link.parent, self.home / ".local", self.home):
            mode = item.stat().st_mode & 0o777
            item.chmod(mode | 0o002)
            self.assertIsNone(self.found("claude"), item)
            item.chmod(mode | 0o020)
            self.assertIsNotNone(self.found("claude"), item)
            with patch("core.common.os.getgid", return_value=os.getgid() + 1):
                self.assertIsNone(self.found("claude"), item)
            for shared in (0o1777, 0o1775):
                # El bit adhesivo solo vale por encima de las carpetas que contienen el ejecutable o su enlace.
                item.chmod(shared)
                with patch("core.common.os.getgid", return_value=os.getgid() + 1):
                    (self.assertIsNotNone if item in (self.home, self.home / ".local") else self.assertIsNone)(self.found("claude"), item)
            item.chmod(mode)
        with patch("core.common.os.getuid", return_value=os.getuid() + 1):
            self.assertIsNone(self.found("claude"))
        # Un enlace ajeno, aunque su destino sea del usuario.
        real, foreign = Path.lstat, os.getuid() + 1

        def lstat(item):
            info = real(item)
            return os.stat_result((*info[:4], foreign, *info[5:])) if item == link else info

        with patch.object(Path, "lstat", lstat):
            self.assertIsNone(self.found("claude"))
        self.assertIsNotNone(self.found("claude"))
        # El grupo de root tampoco puede escribir si no es el grupo principal del usuario.
        real_stat, path_mode = Path.stat, path.stat().st_mode

        def root_group(item, **kw):
            info = real_stat(item, **kw)
            return os.stat_result((path_mode | 0o020, *info[1:5], 0, *info[6:])) if item == path else info

        with patch.object(Path, "stat", root_group), patch("core.common.os.getgid", return_value=1000):
            self.assertIsNone(self.found("claude"))
        # Una cadena de enlaces se comprueba entera.
        middle = self.home / "abierta/claude"
        middle.parent.mkdir()
        middle.symlink_to(path)
        link.unlink()
        link.symlink_to(middle)
        self.assertIsNotNone(self.found("claude"))
        middle.parent.chmod(0o777)
        self.assertIsNone(self.found("claude"))
        middle.parent.chmod(0o755)
        # Una carpeta enlazada: también cuentan las que están por encima de su destino.
        link.unlink()
        link.parent.rmdir()
        program(self.home / "abierta/bin/claude")
        link.parent.symlink_to("../abierta/bin")
        self.assertIsNotNone(self.found("claude"))
        middle.parent.chmod(0o777)
        self.assertIsNone(self.found("claude"))
        path.chmod(0o644)
        self.assertIsNone(self.found("claude"))
        path.unlink()
        self.assertIsNone(self.found("claude"))
        link.unlink()
        link.symlink_to(link)
        self.assertIsNone(self.found("claude"))


class Service(Home):
    def test_refresh_finds_an_agent_installed_later(self):
        projects = self.root / "proyectos"
        projects.mkdir()
        office = Office(projects, projects / ".state", dict(DEFAULT))
        self.assertEqual((office.snapshot()["agents"]["claude"], office.snapshot()["deps"]["claude"]), (False, False))
        program(self.home / ".local/bin/claude")
        office.change(dict(action="refresh"))
        self.assertEqual((office.snapshot()["agents"]["claude"], office.snapshot()["deps"]["claude"]), (False, True))
        (self.home / ".claude").mkdir()
        office.change(dict(action="refresh"))
        self.assertTrue(office.snapshot()["agents"]["claude"])
        self.assertEqual(agents.available(), dict(claude=True, codex=False))

    def test_mounts_never_cover_a_general_folder(self):
        """El mismo claude, dentro y fuera del PATH, produce los mismos montajes."""
        binary = program(self.home / ".local/bin/claude")
        program(self.home / ".local/bin/node")
        program(self.home / ".nvm/versions/node/v24.0.0/bin/node")
        (self.home / ".claude").mkdir()
        with patch.dict(os.environ, PATH="/usr/bin:/bin"):
            repo(self.root / "obra")
        orders = []
        for path in (self.system, self.system / "con-claude"):
            path.mkdir(exist_ok=True)
            with patch.dict(os.environ, PATH=str(path)), patch.object(sandbox, "HOME", self.home):
                orders.append(sandbox.isolated(self.root / "obra", self.root / "tmp", ["true"], home=self.root / "agente", agent="claude"))
            if len(orders) == 1:
                (self.system / "con-claude").mkdir()
                (self.system / "con-claude/claude").symlink_to(binary)
        self.assertEqual(*orders)
        order = orders[0]
        sources = [order[i + 1] for i, x in enumerate(order) if x in ("--bind", "--ro-bind")]
        self.assertIn(str(binary), sources)
        self.assertIn(str(self.home / ".nvm/versions/node/v24.0.0"), sources)
        for folder in (self.home, *(self.home / x for x in (".local", ".npm-global", ".nvm", ".nvm/versions/node"))):
            self.assertNotIn(str(folder), sources)
        self.assertEqual(order[order.index("PATH") + 1], "/tools:/node/bin:/usr/bin:/bin")

    def test_doctor(self):
        program(self.home / ".local/bin/claude")
        env = dict(HOME=str(self.home), PATH="/usr/bin:/bin", CUSTODIA_DATA=str(self.root / "datos"), CUSTODIA_ROOT=str(self.root))
        out = subprocess.run([sys.executable, str(common.BASE / "custodia"), "doctor"], env=env, capture_output=True, text=True, timeout=60)
        self.assertIn("✓ claude", out.stdout, json.dumps([out.stdout, out.stderr]))


if __name__ == "__main__":
    unittest.main()
