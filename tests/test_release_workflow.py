"""Pruebas del flujo de releases y de la orden publicar con un gh simulado (SPEC-022-AC-003)."""

import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import release_notes  # noqa: E402
from test_release_notes import REPO, Synthetic, section, spec  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/release.yml"

# gh simulado: registra cada llamada y responde según un estado JSON con las releases existentes.
FAKE_GH = """#!/usr/bin/env python3
import json, sys
from pathlib import Path
state_path = Path(__file__).with_name("estado.json")
state = json.loads(state_path.read_text())
args = sys.argv[1:]
call = {"args": args}
if "--notes-file" in args:
    call["notes"] = Path(args[args.index("--notes-file") + 1]).read_text()
state["calls"].append(call)
code = 0
if args[:2] == ["release", "view"]:
    code = 0 if args[2] in state["releases"] else 1
elif args[:2] == ["release", "list"]:
    print(json.dumps([{"tagName": t} for t in state["releases"]]))
elif args[:2] == ["release", "create"]:
    state["releases"].append(args[2])
state_path.write_text(json.dumps(state))
sys.exit(code)
"""


class Workflow(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")

    def runs(self):
        """Texto de cada bloque run del flujo."""
        return re.findall(r"run: \|\n((?:          .*\n?)+)", self.text)

    def test_triggers_and_permissions(self):
        self.assertIn('on:\n  push:\n    tags: ["v*.*.*"]\n  workflow_dispatch:\n', self.text)
        self.assertNotIn("pull_request", self.text)
        self.assertIn("permissions:\n  contents: write\n", self.text)
        self.assertEqual(self.text.count("permissions:"), 1)
        self.assertIn("if: github.event_name == 'push' || github.ref == 'refs/heads/main'", self.text)
        self.assertIn("cancel-in-progress: false", self.text)

    def test_actions_are_pinned_and_there_are_no_secrets(self):
        uses = re.findall(r"uses: (\S+)", self.text)
        self.assertTrue(uses)
        for action in uses:
            self.assertRegex(action, r"^[\w-]+/[\w-]+@[0-9a-f]{40}$")
        self.assertNotIn("secrets.", self.text)
        self.assertIn("GH_TOKEN: ${{ github.token }}", self.text)
        self.assertIn("persist-credentials: false", self.text)

    def test_the_tag_reaches_the_step_only_by_env_and_only_the_tool_publishes(self):
        self.assertIn("TAG: ${{ github.event_name == 'push' && github.ref_name || inputs.tag }}", self.text)
        runs = self.runs()
        self.assertEqual(len(runs), 1)
        self.assertNotIn("${{", runs[0])
        self.assertIn('python3 tests/release_notes.py --ref origin/main publicar "$TAG"', runs[0])
        self.assertIn("ref: main", self.text)
        self.assertIn("fetch-depth: 0", self.text)


class Publish(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        (root / "repo").mkdir()
        self.repo = Synthetic(root / "repo")
        self.repo.version("2.0.0")
        self.base = self.repo.commit("base")
        self.repo.version("2.1.0")
        self.verified = self.repo.commit("verifica", **{"specs__001-uno__spec.md": spec("001", "VERIFIED")})
        self.repo.changelog(section("2.1.0", "SPEC-001", "- [SPEC-001](specs/001-uno/spec.md) entrega."),
                            section("2.0.0", body=f"- `{self.base[:7]}` Base."))
        self.repo.commit("registro")
        self.gh = root / "gh" / "gh"
        self.gh.parent.mkdir()
        self.gh.write_text(FAKE_GH, encoding="utf-8")
        self.gh.chmod(0o755)
        self.state(releases=[])
        patcher = mock.patch.dict(os.environ, GH_BIN=str(self.gh))
        patcher.start()
        self.addCleanup(patcher.stop)

    def state(self, **values):
        path = self.gh.with_name("estado.json")
        if values:
            path.write_text(json.dumps(dict(calls=[], **values)), encoding="utf-8")
        return json.loads(path.read_text(encoding="utf-8"))

    def calls(self, verb):
        return [c for c in self.state()["calls"] if c["args"][:2] == ["release", verb]]

    def test_malformed_tag_calls_nothing(self):
        for tag in ("2.1.0", "v2.1", "v2.1.0;x", "v2.1.0\n", "v\u0662.1.0"):
            with self.subTest(tag=tag):
                code, text = self.repo.run("publicar", tag)
                self.assertEqual(code, 1)
                self.assertIn("etiqueta no válida", text)
        self.assertEqual(self.state()["calls"], [])

    def test_new_release_requires_the_proposed_commit(self):
        self.repo.git("tag", "v2.1.0", self.base)
        code, text = self.repo.run("publicar", "v2.1.0")
        self.assertEqual(code, 1)
        self.assertIn("el commit propuesto es", text)
        self.assertEqual(self.calls("create"), [])

    def test_creates_with_title_notes_and_marks_the_greatest(self):
        self.repo.git("tag", "v2.1.0", self.verified)
        self.state(releases=["v2.0.0"])
        code, text = self.repo.run("publicar", "v2.1.0")
        self.assertEqual(code, 0, text)
        [create] = self.calls("create")
        args = create["args"]
        self.assertEqual(args[2], "v2.1.0")
        for flag in ("--verify-tag", "--latest=false"):
            self.assertIn(flag, args)
        self.assertEqual(args[args.index("--title") + 1], "Custodia 2.1.0")
        self.assertEqual(args[args.index("--repo") + 1], REPO)
        self.assertEqual(create["notes"], release_notes.notes(release_notes.Repo(self.repo.path), "main", "2.1.0", REPO))
        self.assertIn(f"https://github.com/{REPO}/blob/v2.1.0/specs/001-uno/spec.md", create["notes"])
        latest = [c["args"] for c in self.calls("edit") if "--latest" in c["args"]]
        self.assertEqual(latest, [["release", "edit", "v2.1.0", "--repo", REPO, "--latest"]])

    def test_existing_release_is_edited_without_checking_the_commit(self):
        self.repo.git("tag", "v2.1.0", self.base)
        self.state(releases=["v2.1.0", "v2.10.0", "v2.9.0"])
        code, text = self.repo.run("publicar", "v2.1.0")
        self.assertEqual(code, 0, text)
        self.assertEqual(self.calls("create"), [])
        edits = [c["args"] for c in self.calls("edit")]
        self.assertIn("--notes-file", edits[0])
        self.assertIn("--latest=false", edits[0])
        self.assertEqual(edits[-1], ["release", "edit", "v2.10.0", "--repo", REPO, "--latest"])
        self.assertIn("editada", text)

    def test_gh_failure_is_reported(self):
        self.repo.git("tag", "v2.1.0", self.verified)
        self.gh.write_text("#!/bin/sh\necho fallo simulado >&2\nexit 3\n", encoding="utf-8")
        code, text = self.repo.run("publicar", "v2.1.0")
        self.assertEqual(code, 1)
        self.assertIn("fallo simulado", text)


if __name__ == "__main__":
    unittest.main()
