"""Pruebas de tests/vigencia.py con repositorios temporales sintéticos."""

import hashlib
import os
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import vigencia  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ENV = dict(GIT_AUTHOR_NAME="Caso", GIT_AUTHOR_EMAIL="caso@example.invalid", GIT_COMMITTER_NAME="Caso",
           GIT_COMMITTER_EMAIL="caso@example.invalid", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
           PATH=os.environ.get("PATH", ""))

INDEX = """# Índice

| Id | Título | Estado | Tipo | Dependencias | Especificación | Versión |
| --- | --- | --- | --- | --- | --- | --- |
| SPEC-001 | Ejemplo | IN_PROGRESS | Funcionalidad | — | [spec.md](001-ejemplo/spec.md) | — |
| SPEC-002 | Cerrada | VERIFIED | Funcionalidad | — | [spec.md](002-cerrada/spec.md) | 1.0.0 |
"""

SPEC = """# SPEC-001 · Ejemplo

- Identificador: SPEC-001
- Estado: IN_PROGRESS
- Versión: pendiente

## Requisitos funcionales

- **SPEC-001-FR-001** (MUST) Sumar.
"""

TASKS = """# Tareas · SPEC-001

### [ ] T001 — Sumar

- Estado: IN_QA
- Archivos: `src/suma.py`, `docs/`, `CHANGELOG.md`
- Commit: pendiente
- QA: pendiente

### [ ] T002 — Restar

- Estado: PENDING
- Archivos: `src/resta.py`
- Commit: pendiente
- QA: pendiente
"""


def report(commit, verdict="APPROVED", rounds=1):
    parts = ["# Revisión · SPEC-001\n"]
    for n in range(1, rounds + 1):
        parts.append(f"\n## Ronda {n} · 2026-01-01\n\n- Especificación: SPEC-001\n- Commit revisado: {commit}\n\n"
                     f"- Veredicto: {verdict if n == rounds else 'CHANGES_REQUESTED'}\n")
    return "".join(parts)


class Repo:
    def __init__(self, path):
        self.path = Path(path)
        self.run("init", "-q", "-b", "main")
        self.write("specs/index.md", INDEX)
        self.write("specs/001-ejemplo/spec.md", SPEC)
        self.write("specs/001-ejemplo/tasks.md", TASKS)
        self.write("src/suma.py", "def suma(a, b):\n    return a + b\n")
        self.write("src/resta.py", "def resta(a, b):\n    return a - b\n")
        self.write("docs/guia.md", "# Guía\n")
        self.write("core/common.py", 'VERSION = "1.0.0"\n')
        self.write("CHANGELOG.md", "# Cambios\n\n## 1.0.0 · 2026-01-01\n\n- Inicio.\n")
        self.write("docs/reference/configuration.md", "# Configuración\n\n| Campo | Valor |\n| --- | --- |\n"
                                                      "| Versión | `1.0.0` |\n")
        self.reviewed = self.commit("Estado inicial")

    def run(self, *args):
        done = subprocess.run(["git", *args], cwd=self.path, env=ENV, capture_output=True, text=True, check=True)
        return done.stdout.strip()

    def write(self, name, text):
        target = self.path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def edit(self, name, old, new):
        target = self.path / name
        text = target.read_text()
        assert old in text, (name, old)
        target.write_text(text.replace(old, new))

    def commit(self, message):
        self.run("add", "-A")
        self.run("commit", "-q", "-m", message)
        return self.run("rev-parse", "HEAD")

    def review(self, name="T001-review.md", commit=None, **kw):
        self.write(f"specs/001-ejemplo/reviews/{name}", report(commit or self.reviewed, **kw))

    def snapshot(self):
        status = self.run("status", "--porcelain", "--untracked-files=all")
        return status, hashlib.sha256((self.path / ".git" / "index").read_bytes()).hexdigest()

    def check(self):
        """Ejecuta la orden y comprueba en cada caso que no cambia el árbol ni el índice."""
        lines, before = [], self.snapshot()
        code = vigencia.main(["--root", str(self.path)], out=lines.append)
        assert self.snapshot() == before, "la orden modificó el árbol o el índice"
        return code, lines


class Vigencia(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="custodia-vigencia-")
        self.repo = Repo(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def line(self, lines, label):
        found = [line for line in lines if line.startswith(f"SPEC-001 {label}:")]
        self.assertEqual(len(found), 1, lines)
        return found[0]

    def test_code_change_is_candidate(self):
        """AC-001: un cambio de código posterior se informa con su commit y su archivo."""
        r = self.repo
        r.review()
        r.commit("docs: registra la aprobación")
        r.edit("src/suma.py", "a + b", "b + a")
        sha = r.commit("fix: cambia la suma")
        code, lines = r.check()
        self.assertEqual(code, 1)
        self.assertEqual(self.line(lines, "T001"), f"SPEC-001 T001: candidatos: {sha[:7]} src/suma.py")

    def test_administrative_changes_are_ignored(self):
        """AC-002: registros de estado, informe, índice, versionado y editoriales aprobados no invalidan."""
        r = self.repo
        r.review()
        r.write("specs/001-ejemplo/reviews/spec-review.md", report(r.reviewed))
        r.edit("specs/001-ejemplo/tasks.md", "### [ ] T001", "### [x] T001")
        r.edit("specs/001-ejemplo/tasks.md", "- Estado: IN_QA", "- Estado: VERIFIED")
        r.edit("specs/001-ejemplo/tasks.md", "- Commit: pendiente\n- QA: pendiente\n\n### [ ] T002",
               "- Commit: abc1234\n- QA: [T001](reviews/T001-review.md)\n- Bloqueo: ninguno\n\n### [ ] T002")
        r.edit("specs/001-ejemplo/spec.md", "- Estado: IN_PROGRESS", "- Estado: IN_FINAL_REVIEW")
        r.edit("specs/001-ejemplo/spec.md", "- Versión: pendiente", "- Versión: 1.1.0\n- Bloqueo: ninguno")
        r.edit("specs/index.md", "| IN_PROGRESS |", "| IN_FINAL_REVIEW |")
        r.commit("docs: registra la aprobación de T001")
        r.edit("core/common.py", "1.0.0", "1.1.0")
        r.edit("docs/reference/configuration.md", "`1.0.0`", "`1.1.0`")
        r.edit("CHANGELOG.md", "## 1.0.0 · 2026-01-01", "## 1.0.1 · 2026-01-02")
        r.commit("chore: fija la versión")
        r.edit("docs/guia.md", "# Guía", "# Guía de uso")
        r.commit("docs: aclara el título\n\nRevisión editorial: APPROVED, revisor, 2026-01-02")
        r.edit("specs/001-ejemplo/tasks.md", "- Archivos: `src/resta.py`", "- Archivos: `src/resta.py`, `src/x.py`")
        other = r.commit("docs: amplía T002")
        code, lines = r.check()
        self.assertEqual(self.line(lines, "T001"), "SPEC-001 T001: vigente")
        # La revisión de especificación descarta estado, bloqueo y versión de spec.md, pero no otra tarea.
        self.assertEqual(self.line(lines, "spec-review"),
                         f"SPEC-001 spec-review: candidatos: {other[:7]} specs/001-ejemplo/tasks.md")
        self.assertEqual(code, 1)

    def test_registration_that_changes_files_is_candidate(self):
        """AC-003: un registro que además cambia el campo Archivos de la tarea es candidato."""
        r = self.repo
        r.review()
        r.edit("specs/001-ejemplo/tasks.md", "- Estado: IN_QA", "- Estado: VERIFIED")
        r.edit("specs/001-ejemplo/tasks.md", "`src/suma.py`, `docs/`", "`src/suma.py`")
        sha = r.commit("docs: registra la aprobación de T001")
        code, lines = r.check()
        self.assertEqual(code, 1)
        self.assertEqual(self.line(lines, "T001"), f"SPEC-001 T001: candidatos: {sha[:7]} specs/001-ejemplo/tasks.md")

    def test_errors_do_not_stop_other_reviews(self):
        """AC-006: sin commit, commit ajeno y alcance vacío son errores con código 2; el resto se comprueba."""
        r = self.repo
        r.run("checkout", "-q", "-b", "otra")
        r.write("otra.txt", "x\n")
        foreign = r.commit("Commit ajeno")
        r.run("checkout", "-q", "main")
        r.edit("specs/001-ejemplo/tasks.md", "- Archivos: `src/resta.py`", "- Archivos: ninguno")
        r.commit("docs: vacía T002")
        r.review("T001-review.md", commit=foreign)
        r.review("T002-review.md")
        r.write("specs/001-ejemplo/reviews/spec-review.md", report("zzz").replace("zzz", ""))
        r.write("specs/001-ejemplo/reviews/final-review.md", report(r.reviewed))
        r.commit("docs: informes")
        code, lines = r.check()
        self.assertEqual(code, 2, lines)
        self.assertIn("no está en la historia de HEAD", self.line(lines, "T001"))
        self.assertIn("T002 no tiene rutas en Archivos", self.line(lines, "T002"))
        self.assertIn("no tiene un commit revisado válido", self.line(lines, "spec-review"))
        self.assertTrue(self.line(lines, "final-review").startswith("SPEC-001 final-review: candidatos:"))

    def test_missing_commit_is_error(self):
        r = self.repo
        r.review(commit="0123456789abcdef0123456789abcdef01234567")
        r.commit("docs: informe")
        code, lines = r.check()
        self.assertEqual(code, 2)
        self.assertIn("no existe", self.line(lines, "T001"))

    def test_folder_delete_rename_and_merge(self):
        """AC-007: carpetas, borrados, renombrados y fusiones son candidatos con la ruta original."""
        r = self.repo
        r.write("docs/otra.md", "# Otra\n")
        r.write("src/vieja.py", "x = 1\n")
        r.edit("specs/001-ejemplo/tasks.md", "`src/suma.py`, `docs/`", "`src/suma.py`, `docs/`, `src/vieja.py`")
        r.reviewed = r.commit("feat: base")
        r.review()
        r.commit("docs: registra la aprobación")
        r.edit("docs/otra.md", "# Otra", "# Otra guía")
        folder = r.commit("docs: cambia un archivo de la carpeta")
        r.run("mv", "src/vieja.py", "src/nueva.py")
        moved = r.commit("refactor: renombra")
        r.run("rm", "-q", "docs/guia.md")
        deleted = r.commit("docs: borra la guía")
        r.run("checkout", "-q", "-b", "rama")
        r.edit("src/suma.py", "a + b", "b + a")
        r.commit("fix: en la rama")
        r.run("checkout", "-q", "main")
        r.write("libre.txt", "x\n")
        r.commit("chore: avanza main")
        r.run("merge", "-q", "--no-ff", "-m", "Merge rama", "rama")
        merge = r.run("rev-parse", "HEAD")
        code, lines = r.check()
        self.assertEqual(code, 1)
        self.assertEqual(self.line(lines, "T001"), "SPEC-001 T001: candidatos: " + ", ".join(
            [f"{folder[:7]} docs/otra.md", f"{moved[:7]} src/vieja.py", f"{deleted[:7]} docs/guia.md",
             f"{merge[:7]} src/suma.py"]))

    def test_versioning_depends_on_review_type(self):
        """AC-007: el versionado se descarta en la revisión de tarea y es candidato en la auditoría final."""
        r = self.repo
        r.review("T001-review.md")
        r.write("specs/001-ejemplo/reviews/final-review.md", report(r.reviewed))
        r.commit("docs: informes")
        r.edit("specs/001-ejemplo/spec.md", "- Versión: pendiente", "- Versión: 1.1.0")
        r.edit("core/common.py", "1.0.0", "1.1.0")
        sha = r.commit("chore: fija la versión")
        r.edit("specs/001-ejemplo/tasks.md", "- Archivos: `src/suma.py`, `docs/`",
               "- Archivos: `src/suma.py`, `docs/`, `core/common.py`")
        r.edit("specs/001-ejemplo/tasks.md", "- Estado: IN_QA", "- Estado: VERIFIED")
        code, lines = r.check()
        self.assertEqual(self.line(lines, "T001"), "SPEC-001 T001: vigente")
        self.assertEqual(self.line(lines, "final-review"),
                         f"SPEC-001 final-review: candidatos: {sha[:7]} specs/001-ejemplo/spec.md")
        r.commit("docs: añade la versión a T001")
        code, lines = r.check()
        self.assertIn(f"{sha[:7]} core/common.py", self.line(lines, "final-review"))
        self.assertIn("specs/001-ejemplo/tasks.md", self.line(lines, "T001"))
        self.assertNotIn("core/common.py", self.line(lines, "T001"))

    def test_last_round_without_approval(self):
        """AC-007: la última ronda decide; una ronda anterior aprobada no cuenta."""
        r = self.repo
        r.write("specs/001-ejemplo/reviews/T001-review.md",
                report(r.reviewed, verdict="APPROVED", rounds=1) + report(r.reviewed, "CHANGES_REQUESTED")
                .split("\n", 1)[1].replace("## Ronda 1", "## Ronda 2"))
        r.review("T002-review.md", verdict="APPROVED", rounds=2)
        r.commit("docs: informes")
        code, lines = r.check()
        self.assertEqual(code, 0, lines)
        self.assertEqual(self.line(lines, "T001"), "SPEC-001 T001: sin aprobación vigente (CHANGES_REQUESTED)")
        self.assertEqual(self.line(lines, "T002"), "SPEC-001 T002: vigente")

    def test_paths_with_accents_and_spaces(self):
        """T003: rutas no ASCII y con espacios, añadidas, cambiadas y borradas, sin error y con su código."""
        r = self.repo
        r.write("docs/guía de uso.md", "# Guía\n")
        r.reviewed = r.commit("docs: guía con tildes y espacios")
        r.review()
        r.write("specs/001-ejemplo/reviews/final-review.md", report(r.reviewed))
        r.commit("docs: informes")
        r.edit("docs/guía de uso.md", "# Guía", "# Guía nueva")
        changed = r.commit("docs: cambia la guía")
        r.write("docs/otra guía.md", "# Otra\n")
        added = r.commit("docs: añade otra guía")
        r.run("rm", "-q", "docs/otra guía.md")
        removed = r.commit("docs: borra la otra guía")
        code, lines = r.check()
        self.assertEqual(code, 1, lines)
        self.assertEqual(self.line(lines, "T001"), "SPEC-001 T001: candidatos: " + ", ".join(
            [f"{changed[:7]} docs/guía de uso.md", f"{added[:7]} docs/otra guía.md",
             f"{removed[:7]} docs/otra guía.md"]))
        self.assertTrue(self.line(lines, "final-review").startswith("SPEC-001 final-review: candidatos:"))

    def test_new_task_does_not_touch_the_previous_section(self):
        """T003: añadir una tarea al final no cambia la sección de la anterior."""
        r = self.repo
        r.review("T002-review.md")
        r.commit("docs: informe")
        r.write("specs/001-ejemplo/tasks.md", TASKS.rstrip("\n") + "\n\n### [ ] T003 — Multiplicar\n\n"
                "- Estado: PENDING\n- Archivos: `src/mult.py`\n")
        r.commit("docs: añade T003")
        code, lines = r.check()
        self.assertEqual((code, self.line(lines, "T002")), (0, "SPEC-001 T002: vigente"), lines)

    def test_inactive_specs_are_skipped(self):
        r = self.repo
        r.write("specs/002-cerrada/reviews/T001-review.md", report("0123456"))
        r.commit("docs: informe de una especificación cerrada")
        code, lines = r.check()
        self.assertEqual((code, lines), (0, []))

    def test_usage_errors(self):
        lines = []
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(vigencia.main(["--root", empty], out=lines.append), 2)
        with unittest.mock.patch("sys.stderr"):
            self.assertEqual(vigencia.main(["--desconocida"], out=lines.append), 2)

    def test_real_repository_is_fast_and_read_only(self):
        """AC-004: sobre este repositorio, menos de cinco segundos de reloj y sin cambios."""
        def state():
            status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
            index = ROOT / ".git" / "index"
            if not index.exists():  # worktree: el índice está en su carpeta de Git
                gitdir = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=ROOT, capture_output=True,
                                        text=True).stdout.strip()
                index = (ROOT / gitdir / "index").resolve()
            return status, hashlib.sha256(index.read_bytes()).hexdigest()
        before = state()
        start = time.monotonic()
        done = subprocess.run([sys.executable, str(ROOT / "tests" / "vigencia.py")], cwd=ROOT, capture_output=True,
                              text=True)
        elapsed = time.monotonic() - start
        self.assertIn(done.returncode, (0, 1, 2), done.stderr)
        self.assertLess(elapsed, 5)
        self.assertEqual(state(), before)


if __name__ == "__main__":
    unittest.main()
