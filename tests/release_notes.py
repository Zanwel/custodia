#!/usr/bin/env python3
"""Notas, etiquetas y releases de las versiones del registro de cambios (SPEC-022).

Órdenes:
  notas X.Y.Z      imprime la sección de la versión con los enlaces relativos absolutos.
  versiones        lista el commit propuesto para cada versión, la regla y el estado de su etiqueta.
  comprobar vX.Y.Z comprueba que la etiqueta apunta al commit propuesto.
  publicar vX.Y.Z  crea o edita la release de la etiqueta con `gh` y marca la mayor versión como la más reciente.

El registro es CHANGELOG.md del árbol de trabajo. Solo `publicar` modifica algo, y solo las releases de GitHub.
`publicar` usa el ejecutable de la variable GH_BIN, por defecto `gh`.
Códigos de salida: 0 correcto, 1 con errores o discrepancias, 2 uso incorrecto.
"""

import argparse
import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# El formato del registro lo fija y comprueba test_docs.py: se reutilizan sus analizadores.
from test_docs import CODE_SPAN, MD_LINK, SCHEME, document_text, parse_changelog, version_parts  # noqa: E402

TAG = re.compile(r"v([0-9]+\.[0-9]+\.[0-9]+)")
CITED = re.compile(r"`([0-9a-f]{7,40})`")
VERIFIED = re.compile(r"^- Estado: VERIFIED$", re.M)
VERSION_LINE = re.compile(r'^VERSION = "([^"]+)"$', re.M)
DEFAULT_REPO = "Zanwel/custodia"


class Failure(Exception):
    """Error que impide proponer, comprobar o publicar una versión."""


class Repo:
    def __init__(self, root):
        self.root = Path(root)

    def run(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], capture_output=True, text=True)

    def git(self, *args):
        result = self.run(*args)
        if result.returncode:
            raise Failure(f"git {' '.join(args)}: {result.stderr.strip()}")
        return result.stdout

    def show(self, commit, path):
        result = self.run("show", f"{commit}:{path}")
        return result.stdout if result.returncode == 0 else None

    def exists(self, commit, path):
        return self.run("cat-file", "-e", f"{commit}:{path}").returncode == 0

    def commit(self, name):
        result = self.run("rev-parse", "--verify", "--quiet", f"{name}^{{commit}}")
        return result.stdout.strip() if result.returncode == 0 else None

    def ancestor(self, older, newer):
        return self.run("merge-base", "--is-ancestor", older, newer).returncode == 0


def sections(text):
    """{versión: (cuerpo, especificaciones)} en el orden del registro."""
    problems, parsed = parse_changelog(text)
    if problems:
        raise Failure("; ".join(problems))
    # Los encabezados se buscan sin bloques de código ni comentarios, que conservan las líneas,
    # y el cuerpo se toma del texto íntegro para no perder esos bloques en las notas.
    lines = text.splitlines(keepends=True)
    heads = [(i, line[3:].split(" · ")[0].strip()) for i, line in enumerate(document_text(text).splitlines())
             if line.startswith("## ")]
    bodies = {title: "".join(lines[i + 1:end]) for (i, title), end
              in zip(heads, [i for i, _ in heads[1:]] + [len(lines)])}
    return {version: (bodies[version], specs) for version, _, specs in parsed}


def chain_head(repo, commits):
    """El commit que desciende de todos los demás, o None si no forman una cadena."""
    commits = list(dict.fromkeys(commits))
    for candidate in commits:
        if all(other == candidate or repo.ancestor(other, candidate) for other in commits):
            return candidate
    return None


def spec_path(repo, ref, ident):
    number = ident.split("-")[1]
    names = repo.git("ls-tree", "--name-only", ref, "specs/").split()
    folders = [n for n in names if n.startswith(f"specs/{number}-")]
    for folder in folders:
        if repo.exists(ref, f"{folder}/spec.md"):
            return f"{folder}/spec.md"
    return None


def verified_commit(repo, ref, path, version):
    """Commit más reciente que deja la especificación en VERIFIED con una VERSION no mayor que la sección."""
    listed = repo.git("log", "--format=%H", "-G", "^- Estado: VERIFIED", ref, "--", path).split()
    for commit in listed:
        text = repo.show(commit, path)
        if not text or not VERIFIED.search(text):
            continue
        found = VERSION_LINE.search(repo.show(commit, "core/common.py") or "")
        if found and version_parts(found[1]) <= version_parts(version):
            return commit
    return None


def propose(repo, ref, version, body, specs):
    """(commit, regla) de la versión según SPEC-022-FR-002."""
    paths = [(ident, spec_path(repo, ref, ident)) for ident in specs]
    if specs and all(path for _, path in paths):
        commits = []
        for ident, path in paths:
            commit = verified_commit(repo, ref, path, version)
            if not commit:
                raise Failure(f"{version}: {ident} no tiene un commit que la verifique con VERSION ≤ {version}")
            commits.append(commit)
        head = chain_head(repo, commits)
        if not head:
            raise Failure(f"{version}: los commits de verificación no forman una cadena")
        return head, "verificada"
    cited = []
    for short in CITED.findall(body):
        commit = repo.commit(short)
        if commit and repo.ancestor(commit, ref):
            cited.append(commit)
    if not cited:
        raise Failure(f"{version}: sin especificaciones verificables ni commits citados en la historia de {ref}")
    head = chain_head(repo, cited)
    if not head:
        raise Failure(f"{version}: los commits citados no forman una cadena")
    return head, "citada"


def load(repo):
    try:
        return sections((repo.root / "CHANGELOG.md").read_text(encoding="utf-8"))
    except OSError as error:
        raise Failure(f"no se puede leer CHANGELOG.md: {error}") from None


def base_commit(repo, ref, version, entry):
    """Commit con el que se resuelven los enlaces: el de la etiqueta si existe y, si no, el propuesto."""
    return repo.commit(f"refs/tags/v{version}") or propose(repo, ref, version, *entry)[0]


def notes(repo, ref, version, repo_name, data=None):
    data = data if data is not None else load(repo)
    if version not in data:
        raise Failure(f"{version}: no hay sección en el registro")
    body = data[version][0].strip("\n")
    if not body.strip():
        raise Failure(f"{version}: la sección está vacía")
    commit = base_commit(repo, ref, version, data[version])

    def absolute(match):
        target = match.group(1)
        if SCHEME.match(target) or target.startswith(("#", "/")):
            return match.group(0)
        path, sep, anchor = target.partition("#")
        path = posixpath.normpath(path)
        where = f"v{version}" if repo.exists(commit, path) else "main"
        url = f"https://github.com/{repo_name}/blob/{where}/{path}{sep}{anchor}"
        return match.group(0).replace(target, url, 1)

    # Los enlaces dentro de código en línea se conservan tal cual.
    parts = re.split(f"({CODE_SPAN.pattern})", body)
    return "".join(part if n % 2 else MD_LINK.sub(absolute, part) for n, part in enumerate(parts)) + "\n"


def table(repo, ref):
    """Filas (versión, commit, regla, estado) y errores."""
    rows, errors = [], []
    for version, entry in load(repo).items():
        try:
            commit, rule = propose(repo, ref, version, *entry)
        except Failure as error:
            errors.append(str(error))
            continue
        tagged = repo.commit(f"refs/tags/v{version}")
        state = "sin etiqueta" if not tagged else "etiquetada" if tagged == commit else "etiqueta en otro commit"
        rows.append((version, commit, rule, state))
    return rows, errors


def check(repo, ref, tag):
    match = TAG.fullmatch(tag)
    if not match:
        raise Failure(f"etiqueta no válida {tag!r}: se esperaba vX.Y.Z")
    version = match[1]
    data = load(repo)
    if version not in data:
        raise Failure(f"{version}: no hay sección en el registro")
    expected, _ = propose(repo, ref, version, *data[version])
    tagged = repo.commit(f"refs/tags/{tag}")
    if not tagged:
        raise Failure(f"{tag}: la etiqueta no existe")
    if tagged != expected:
        raise Failure(f"{tag}: apunta a {tagged[:12]} y el commit propuesto es {expected[:12]}")
    return version


def gh(*args, capture=True):
    command = [os.environ.get("GH_BIN", "gh"), *args]
    return subprocess.run(command, capture_output=capture, text=True)


def publish(repo, ref, tag, repo_name, out):
    match = TAG.fullmatch(tag)
    if not match:
        raise Failure(f"etiqueta no válida {tag!r}: se esperaba vX.Y.Z")
    version = match[1]
    target = ["--repo", repo_name]
    exists = gh("release", "view", tag, *target, "--json", "tagName").returncode == 0
    if not exists:
        check(repo, ref, tag)
    text = notes(repo, ref, version, repo_name)
    title = f"Custodia {version}"
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as handle:
        handle.write(text)
        path = handle.name
    try:
        if exists:
            action = ["release", "edit", tag, *target, "--title", title, "--notes-file", path, "--latest=false"]
        else:
            action = ["release", "create", tag, *target, "--verify-tag", "--title", title,
                      "--notes-file", path, "--latest=false"]
        result = gh(*action)
        if result.returncode:
            raise Failure(f"gh {action[1]} {tag}: {result.stderr.strip()}")
    finally:
        os.unlink(path)
    out(f"{tag}: release {'editada' if exists else 'creada'}")
    listed = gh("release", "list", *target, "--json", "tagName", "--limit", "1000")
    if listed.returncode:
        raise Failure(f"gh release list: {listed.stderr.strip()}")
    versions = [m[1] for item in json.loads(listed.stdout or "[]") if (m := TAG.fullmatch(item.get("tagName", "")))]
    if versions:
        latest = "v" + max(versions, key=version_parts)
        result = gh("release", "edit", latest, *target, "--latest")
        if result.returncode:
            raise Failure(f"gh release edit {latest} --latest: {result.stderr.strip()}")
        out(f"{latest}: marcada como la más reciente")


def main(argv=None, out=print):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="raíz del repositorio")
    parser.add_argument("--ref", default="main", help="referencia cuya historia se recorre")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY") or DEFAULT_REPO,
                        help="repositorio de GitHub OWNER/REPO")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("notas").add_argument("version")
    commands.add_parser("versiones")
    commands.add_parser("comprobar").add_argument("tag")
    commands.add_parser("publicar").add_argument("tag")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    repo = Repo(args.root)
    try:
        if not repo.commit(args.ref):
            raise Failure(f"la referencia {args.ref!r} no existe")
        if args.command == "notas":
            out(notes(repo, args.ref, args.version, args.repo).rstrip("\n"))
        elif args.command == "versiones":
            rows, errors = table(repo, args.ref)
            for version, commit, rule, state in rows:
                out(f"{version}\t{commit[:12]}\t{rule}\t{state}")
            for error in errors:
                out(f"error: {error}")
            return 1 if errors or any(row[3] == "etiqueta en otro commit" for row in rows) else 0
        elif args.command == "comprobar":
            out(f"{args.tag}: apunta al commit propuesto para {check(repo, args.ref, args.tag)}")
        else:
            publish(repo, args.ref, args.tag, args.repo, out)
    except Failure as error:
        out(f"error: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
