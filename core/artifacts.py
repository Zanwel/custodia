"""Adjuntos privados de Playwright de una comprobación fallida."""

import os
import stat
import tempfile
from contextlib import closing
from itertools import islice
from pathlib import Path

MAX_BYTES = 32 * 1024 * 1024
MAX_FILES = 16
PLAYWRIGHT_FILES = ("trace.zip", "error-context.md")


def preserve(work, log):
    """Publica una carpeta por intento, con datos acotados y sin seguir enlaces."""
    dest = log.with_suffix(".artifacts")
    try:
        root = os.open(work / "test-results", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError:
        return ""
    try:
        with tempfile.TemporaryDirectory(prefix=".evidencia-", dir=log.parent) as temp:
            stage = Path(temp) / "adjuntos"
            remaining, count = MAX_BYTES, 0
            with closing(os.fwalk(".", dir_fd=root, follow_symlinks=False)) as tree:
                for directory, _, names, fd in islice(tree, 512):
                    for name in PLAYWRIGHT_FILES:
                        if count >= MAX_FILES or not remaining:
                            break
                        if name not in names:
                            continue
                        target = stage / directory / name
                        try:
                            file = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
                        except OSError:
                            continue
                        with os.fdopen(file, "rb") as src:
                            info = os.fstat(src.fileno())
                            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > remaining:
                                continue
                            data = src.read(info.st_size + 1)
                        if len(data) != info.st_size:
                            continue
                        target.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
                        fd_target = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                        with os.fdopen(fd_target, "wb") as out:
                            out.write(data)
                        remaining -= len(data)
                        count += 1
                    if count >= MAX_FILES or not remaining:
                        break
            if count:
                stage.chmod(0o700)
                stage.rename(dest)
                return dest.name
    finally:
        os.close(root)
    return ""
