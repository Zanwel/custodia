"""Pruebas de tests/release_notes.py con el registro real y con repositorios temporales sintéticos."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import release_notes  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ENV = dict(GIT_AUTHOR_NAME="Caso", GIT_AUTHOR_EMAIL="caso@example.invalid", GIT_COMMITTER_NAME="Caso",
           GIT_COMMITTER_EMAIL="caso@example.invalid", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
           PATH=os.environ.get("PATH", ""))
REPO = "Ejemplo/proyecto"


def spec(number, state):
    return f"# SPEC-{number} · Ejemplo\n\n- Identificador: SPEC-{number}\n- Estado: {state}\n"


class Synthetic:
    """Repositorio temporal con core/common.py, especificaciones y registro de cambios."""

    def __init__(self, path):
        self.path = Path(path)
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.path), *args], env=ENV, check=True,
                              capture_output=True, text=True).stdout.strip()

    def write(self, name, text):
        target = self.path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def commit(self, message, **files):
        for name, text in files.items():
            self.write(name.replace("__", "/"), text)
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def version(self, value):
        self.write("core/common.py", f'VERSION = "{value}"\n')

    def changelog(self, *sections):
        self.write("CHANGELOG.md", "# Registro de cambios\n\nIntroducción.\n\n" + "\n".join(sections))

    def run(self, *args):
        lines = []
        code = release_notes.main(["--root", str(self.path), "--repo", REPO, *args], out=lines.append)
        return code, "\n".join(lines)


def section(version, specs=None, body="- Entrega."):
    head = f"## {version} · 2026-01-01\n\n"
    if specs is None:
        return head + body + "\n"
    increment = "MINOR" if version.endswith(".0") else "PATCH"
    return head + f"- Incremento: {increment}\n- Especificaciones: {specs}\n\n{body}\n"


class Notes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Synthetic(self.tmp.name)
        self.repo.version("2.0.0")
        self.base = self.repo.commit("base", **{"docs__guia.md": "# Guía\n"})
        self.repo.version("2.1.0")
        self.verified = self.repo.commit("verifica", **{"specs__001-uno__spec.md": spec("001", "VERIFIED")})
        body = ("- [SPEC-001](specs/001-uno/spec.md) y [guía](docs/guia.md#uso), [externo](https://example.org/x), "
                "[ancla](#arriba), [futuro](docs/nuevo.md) y `[no](enlace.md)` en código.")
        self.repo.changelog(section("2.1.0", "SPEC-001", body), section("2.0.0", body=f"- `{self.base[:7]}` Base."))
        self.repo.commit("registro")

    def test_relative_links_point_to_the_tag_or_to_main(self):
        code, text = self.repo.run("notas", "2.1.0")
        self.assertEqual(code, 0, text)
        url = f"https://github.com/{REPO}/blob"
        self.assertTrue(text.startswith("- Incremento: MINOR\n- Especificaciones: SPEC-001\n\n"), text)
        self.assertIn(f"[SPEC-001]({url}/v2.1.0/specs/001-uno/spec.md)", text)
        self.assertIn(f"[guía]({url}/v2.1.0/docs/guia.md#uso)", text)
        self.assertIn(f"[futuro]({url}/main/docs/nuevo.md)", text)
        self.assertIn("[externo](https://example.org/x)", text)
        self.assertIn("[ancla](#arriba)", text)
        self.assertIn("`[no](enlace.md)`", text)
        self.assertNotIn("## 2.1.0", text)

    def test_code_blocks_are_kept(self):
        block = "```bash\n## 9.9.9 · no es una sección\ncustodia update\n```"
        self.repo.changelog(section("2.1.0", "SPEC-001", f"- Entrega.\n\n{block}"),
                            section("2.0.0", body=f"- `{self.base[:7]}` Base."))
        code, text = self.repo.run("notas", "2.1.0")
        self.assertEqual(code, 0, text)
        self.assertTrue(text.rstrip().endswith(block), text)
        self.assertEqual(self.repo.run("notas", "9.9.9")[0], 1)

    def test_notes_are_deterministic(self):
        self.assertEqual(self.repo.run("notas", "2.1.0"), self.repo.run("notas", "2.1.0"))

    def test_missing_and_empty_sections_fail(self):
        code, text = self.repo.run("notas", "9.9.9")
        self.assertEqual(code, 1)
        self.assertIn("no hay sección", text)
        self.repo.changelog(section("2.1.0", "SPEC-001", body=""), "## 2.0.0 · 2026-01-01\n\n")
        code, text = self.repo.run("notas", "2.0.0")
        self.assertEqual(code, 1)
        self.assertIn("vacía", text)

    def test_existing_tag_fixes_the_link_commit(self):
        self.repo.git("tag", "v2.1.0", self.base)
        code, text = self.repo.run("notas", "2.1.0")
        self.assertEqual(code, 0, text)
        self.assertIn(f"https://github.com/{REPO}/blob/main/specs/001-uno/spec.md", text)
        self.assertIn(f"https://github.com/{REPO}/blob/v2.1.0/docs/guia.md#uso", text)


class Versions(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Synthetic(self.tmp.name)

    def base(self):
        self.repo.version("2.0.0")
        return self.repo.commit("base")

    def test_verified_cited_and_tag_states(self):
        base = self.base()
        self.repo.version("2.1.0")
        self.repo.commit("converge", **{"specs__001-uno__spec.md": spec("001", "IN_FINAL_REVIEW")})
        verified = self.repo.commit("verifica", **{"specs__001-uno__spec.md": spec("001", "VERIFIED")})
        self.repo.commit("posterior", **{"otro.txt": "x\n"})
        self.repo.changelog(section("2.1.0", "SPEC-001"), section("2.0.0", body=f"- `{base[:7]}` Base."))
        self.repo.commit("registro")
        code, text = self.repo.run("versiones")
        self.assertEqual(code, 0, text)
        self.assertEqual(text.splitlines(), [f"2.1.0\t{verified[:12]}\tverificada\tsin etiqueta",
                                             f"2.0.0\t{base[:12]}\tcitada\tsin etiqueta"])
        self.repo.git("tag", "v2.1.0", verified)
        self.repo.git("tag", "v2.0.0", verified)
        code, text = self.repo.run("versiones")
        self.assertEqual(code, 1)
        self.assertIn("2.1.0\t" + verified[:12] + "\tverificada\tetiquetada", text)
        self.assertIn("2.0.0\t" + base[:12] + "\tcitada\tetiqueta en otro commit", text)
        self.assertEqual(self.repo.run("comprobar", "v2.1.0")[0], 0)
        code, text = self.repo.run("comprobar", "v2.0.0")
        self.assertEqual(code, 1)
        self.assertIn(f"apunta a {verified[:12]} y el commit propuesto es {base[:12]}", text)

    def test_reopened_spec_keeps_the_commit_of_its_version(self):
        self.base()
        self.repo.version("2.1.0")
        first = self.repo.commit("verifica", **{"specs__001-uno__spec.md": spec("001", "VERIFIED")})
        self.repo.commit("reabre", **{"specs__001-uno__spec.md": spec("001", "IN_PROGRESS")})
        self.repo.version("2.2.0")
        again = self.repo.commit("verifica de nuevo", **{"specs__001-uno__spec.md": spec("001", "VERIFIED")})
        self.repo.changelog(section("2.2.0", "SPEC-001"), section("2.1.0", "SPEC-001"), section("2.0.0", body="- Base."))
        self.repo.commit("registro")
        code, text = self.repo.run("versiones")
        self.assertEqual(code, 1, text)  # 2.0.0 no cita commits
        self.assertIn(f"2.2.0\t{again[:12]}\tverificada", text)
        self.assertIn(f"2.1.0\t{first[:12]}\tverificada", text)
        self.assertIn("error: 2.0.0: sin especificaciones verificables ni commits citados", text)

    def test_several_specs_use_the_latest_verification(self):
        base = self.base()
        self.repo.version("2.1.0")
        self.repo.commit("uno", **{"specs__001-uno__spec.md": spec("001", "VERIFIED")})
        last = self.repo.commit("dos", **{"specs__002-dos__spec.md": spec("002", "VERIFIED")})
        self.repo.changelog(section("2.1.0", "SPEC-001, SPEC-002"), section("2.0.0", body=f"- `{base[:7]}`."))
        self.repo.commit("registro")
        code, text = self.repo.run("versiones")
        self.assertEqual(code, 0, text)
        self.assertIn(f"2.1.0\t{last[:12]}\tverificada", text)

    def test_unverified_spec_with_spec_file_is_an_error_not_a_citation(self):
        base = self.base()
        self.repo.version("2.1.0")
        self.repo.commit("converge", **{"specs__001-uno__spec.md": spec("001", "IN_FINAL_REVIEW")})
        self.repo.changelog(section("2.1.0", "SPEC-001", body=f"- `{base[:7]}` citado."),
                            section("2.0.0", body=f"- `{base[:7]}`."))
        self.repo.commit("registro")
        code, text = self.repo.run("versiones")
        self.assertEqual(code, 1)
        self.assertIn("error: 2.1.0: SPEC-001 no tiene un commit que la verifique", text)

    def test_cited_commits_without_a_chain_fail(self):
        base = self.base()
        self.repo.git("checkout", "-q", "-b", "lado")
        side = self.repo.commit("lado", **{"lado.txt": "x\n"})
        self.repo.git("checkout", "-q", "main")
        main = self.repo.commit("principal", **{"principal.txt": "x\n"})
        self.repo.git("merge", "-q", "--no-ff", "lado", "-m", "integra")
        self.repo.changelog(section("2.0.0", body=f"- `{side[:7]}` y `{main[:7]}`; `{base[:7]}`."))
        self.repo.commit("registro")
        code, text = self.repo.run("versiones")
        self.assertEqual(code, 1)
        self.assertIn("error: 2.0.0: los commits citados no forman una cadena", text)

    def test_invalid_tag_and_missing_ref(self):
        self.base()
        self.repo.changelog(section("2.0.0", body="- Base."))
        self.repo.commit("registro")
        self.assertEqual(self.repo.run("comprobar", "2.0.0")[0], 1)
        self.assertIn("etiqueta no válida", self.repo.run("comprobar", "v2.0")[1])
        code, text = self.repo.run("--ref", "inexistente", "versiones")
        self.assertEqual(code, 1)
        self.assertIn("no existe", text)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(release_notes.main(["desconocida"], out=lambda *_: None), 2)


class RealHistory(unittest.TestCase):
    """La historia real propone el commit esperado para las versiones ya verificadas (SPEC-022-AC-002)."""

    EXPECTED = {"2.8.1": "487ffe407b87", "2.8.0": "72b809180b35", "2.7.1": "c0ab6b4118ff", "2.5.0": "8925a12e12be",
                "2.4.0": "891aba1479e9", "2.2.1": "506a9d2b0799", "2.2.0": "b15dae7eccba", "2.1.0": "604167983a01",
                "2.0.0": "065e12104369"}

    def test_known_versions(self):
        repo = release_notes.Repo(ROOT)
        if not repo.commit("065e12104369") or repo.run("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
            self.skipTest("historial incompleto")
        data = release_notes.load(repo)
        for version, commit in self.EXPECTED.items():
            with self.subTest(version=version):
                found, rule = release_notes.propose(repo, "HEAD", version, *data[version])
                self.assertEqual(found[:12], commit)
                self.assertEqual(rule, "citada" if version in ("2.0.0", "2.1.0", "2.2.0") else "verificada")
        notes = release_notes.notes(repo, "HEAD", "2.2.0", "Zanwel/custodia", data)
        self.assertIn("https://github.com/Zanwel/custodia/blob/main/specs/002-recuperacion-qa/spec/overview.md", notes)


if __name__ == "__main__":
    unittest.main()
