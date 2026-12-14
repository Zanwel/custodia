"""Ajusta quickstart.md §5 para contar solo las coincidencias que no estaban en la base."""
import sys
from pathlib import Path
p = Path(sys.argv[1]) / "specs/005-sdd-foundation/quickstart.md"
t = p.read_text(encoding="utf-8")
head, rest = t.split("## 5. Privacidad", 1)
sec, tail = rest.split("## 6.", 1)
t = sec
edits = [
("Se comparan los archivos del índice con la base y se comprueba el cuerpo completo de cada mensaje, incluido el del traslado previo.",
 "Se comparan los archivos del índice con la base y se comprueba el cuerpo completo de cada mensaje, incluido el del traslado previo. En un archivo que ya existía en la base solo cuentan las coincidencias nuevas: las demás ya estaban publicadas antes de SPEC-005, como los datos sintéticos de `tests/test_core.py`."),
("import re, subprocess\nfrom pathlib import PurePosixPath\n",
 "import re, subprocess\nfrom collections import Counter\nfrom pathlib import PurePosixPath\n"),
("def git(*args):\n    return subprocess.check_output([\"git\", *args]).decode()\n",
 "def git(*args):\n    return subprocess.check_output([\"git\", *args], stderr=subprocess.DEVNULL).decode()\ndef base(name):\n    try:\n        return git(\"show\", f\"1509bca:{name}\")\n    except subprocess.CalledProcessError:\n        return \"\"\n"),
("    if sensitive.search(name) or sensitive.search(git(\"show\", f\":{name}\")):\n",
 "    new = Counter(sensitive.findall(git(\"show\", f\":{name}\"))) - Counter(sensitive.findall(base(name)))\n    if sensitive.search(name) or new:\n"),
]
for old, new in edits:
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new)
p.write_text(head + "## 5. Privacidad" + t + "## 6." + tail, encoding="utf-8")
