"""Lectura acotada del formato JSONL de OpenCode. Nunca expone imágenes o instrucciones internas."""

import json
import re

from .reasoning import valid_count


def clean(value, n=340):
    s = re.sub(
        r"""(?i)\b(bearer\s+|(?:api[_-]?key|token|password|secret|authorization)["']?\s*[:=]\s*)"""
        r"""(?:["'][^"'\r\n]*["']|bearer\s+[^\s,;]+|[^\s,;]+)""",
        r"\1[oculto]",
        str(value),
    )
    return re.sub(r"[\x00-\x08\x0b-\x1f]", " ", s).strip()[:n]


ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
# Encabezado de una prueba fallida, ya sin colores ni la regla final de Playwright.
PLAYWRIGHT = r"(?:\[(?P<project>[^]]+)\] › )?(?P<file>[^\s:][^:]*):(?P<place>\d+):\d+ › (?P<title>.+)"
VITEST = r"(?P<file>\S+\.[cm]?[jt]sx?)(?: > (?P<place>.+)| \[ .+ \])"
HEADERS = [re.compile(x) for x in (
    r"\d+\) " + PLAYWRIGHT,
    r"FAIL +" + VITEST,
    r"FAIL +(?P<project>\S.{0,59}?) +" + VITEST,
    r"(?:FAIL|ERROR|UNEXPECTED SUCCESS): (?P<place>\w+) \((?P<unit>[\w.]+)\)(?: .*)?",
)]
LISTED = re.compile(PLAYWRIGHT)
PASSED_LATER = re.compile(r"\d+ (?:flaky|interrupted)")
DETAIL = re.compile(r"(?!Error Context)(?:[\w.]*Error\b|Expected|Received|Timeout\b|Test timeout)", re.I)
TESTS = 1000
PENDING = "Corrige todas las que fallaron en la comprobación de Custodia: "
UNREAD = "; y más pruebas sin leer"


def failed_test(match):
    """Archivo, lugar, proyecto y título de una prueba. El título solo distingue las de una misma línea."""
    row = match.groupdict()
    place = row["place"] or ""
    file = row["unit"].removesuffix("." + place) if "unit" in row else row["file"]
    return file, place, (row.get("project") or "").strip("|"), " ".join((row.get("title") or "").split())


def check_report(path, code):
    """Resumen de una comprobación fallida y pruebas que fallaron, leídas del registro completo."""
    tests, aside, sharing, recent = {}, set(), [], []
    adjacent = listing = more = False
    with path.open("rb") as src:
        while raw := src.readline(8192):
            line = clean(ANSI.sub("", raw.decode(errors="replace")), 500)
            if not line:
                continue
            recent = (recent + [line])[-6:]
            line = re.sub(r" ─+$", "", line)
            if listing and (match := LISTED.fullmatch(line)):
                # Más allá del límite, una prueba inestable contaría como fallida.
                if len(aside) < TESTS:
                    aside.add(failed_test(match))
                continue
            # Playwright presenta igual las pruebas fallidas y las que pasaron al reintentar. Las separa al final.
            listing = bool(PASSED_LATER.fullmatch(line))
            if match := next((m for header in HEADERS if (m := header.fullmatch(line))), None):
                test = failed_test(match)
                if test not in tests and len(tests) == TESTS:
                    more, sharing = True, []
                    continue
                rows = tests.setdefault(test, [re.sub(" +", " ", line)])
                # Vitest agrupa los encabezados de las pruebas que comparten el error.
                sharing = [*sharing, rows] if adjacent else [rows]
                adjacent = True
                continue
            adjacent = False
            if sharing and DETAIL.match(line):
                for rows in sharing:
                    if len(rows) < 5:
                        rows.append(line[:150])

    def set_aside(test):
        # El encabezado de un fallo añade el paso en que ocurrió. La lista final, no.
        parts = test[3].split(" › ")
        return any((*test[:3], " › ".join(parts[:size])) in aside for size in range(1, len(parts) + 1))

    if aside:
        tests = {test: rows for test, rows in tests.items() if not set_aside(test)}
    count = ""
    if tests:
        # Equilibra el nombre del caso y la aserción dentro del límite del historial.
        name, *error = next(iter(tests.values()))
        mark = " › " if " › " in name else " > "
        location, separator, title = name.rpartition(mark)
        if separator and len(name) > 120:
            name = clean(location, 77) + mark + clean(title, 40)
        excerpt = clean(name, 120) + (" · " + clean(" · ".join(error), 150) if error else "")
        if len(tests) > 1:
            count = f" · Fallaron {'al menos ' if more else ''}{len(tests)} pruebas"
    else:
        excerpt = clean(" · ".join(recent), 270)
    return f"Código {code}{count}" + (f" · {excerpt}" if excerpt else " · Sin salida"), list(tests)


def last_line(path):
    """Última línea con texto de un registro, sin colores ni credenciales, o una cadena vacía."""
    with path.open("rb") as src:
        size = src.seek(0, 2)
        src.seek(max(0, size - 8192))
        rows = src.read(8192).splitlines()
    if size > 8192:
        rows = rows[1:]  # Sin su comienzo no se puede reconocer una credencial.
    texts = (clean(ANSI.sub("", row.decode(errors="replace")), 200) for row in reversed(rows))
    return next(filter(None, texts), "")


def failure_list(tests, summary="", limit=1200):
    """Una línea con los lugares que fallaron en cada archivo, o una cadena vacía si hay menos de dos pruebas.

    Si el resumen dice que no se leyeron todas, la línea también: un relevo conserva la línea y no el resumen.
    """
    if len(tests) < 2:
        return ""
    if "Fallaron al menos " in summary:
        return failure_list(tests, limit=limit - len(UNREAD)) + UNREAD
    files = {}
    for file, place, project, _ in tests:
        files.setdefault(file, {}).setdefault(place, []).append(project)

    def short(text, size):
        return text if len(text) <= size else "…" + text[1 - size:]

    def entry(file, places, room=limit):
        groups = {}
        for place, projects in places:
            groups.setdefault(tuple(dict.fromkeys(filter(None, projects))), []).append(place)
        rows = []
        for group, names in groups.items():
            where = ", ".join(group)
            if len(where) > room:
                rest = len(group) - 1
                where = short(group[0], 40 if rest else 60) + (f" y {rest} proyecto{'s' if rest > 1 else ''} más" if rest else "")
            rows.append(" ".join(filter(None, (", ".join(filter(None, names)), where and f"[{where}]"))))
        return " · ".join([file, *filter(None, rows)])

    full = "; ".join(entry(file, places.items()) for file, places in files.items())
    if len(full) <= limit:
        return PENDING + full

    def fitted(file, places, room):
        """La entrada de un archivo con todos los lugares que caben y las pruebas que faltan."""
        for size in range(min(len(places), room // 3), 0, -1):
            rest = sum(len(projects) for _, projects in places[size:])
            text = entry(file, places[:size], 60) + (f" y {rest} más" if rest else "")
            if len(text) <= room:
                return text
        return ""

    rows = [(short(file, 120), [(short(place, 80), projects) for place, projects in places.items()])
            for file, places in files.items()]
    # Los archivos con pocos lugares ceden su espacio a los demás. Se reserva el resumen de los que no caben.
    left = budget = limit - len("; y 1000 archivos más")
    rooms = {}
    sizes = [len(entry(*row, 60)) for row in rows]
    for i in sorted(range(len(rows)), key=sizes.__getitem__):
        rooms[i] = min(sizes[i], max(300, left // (len(rows) - len(rooms)) - 2))
        left = max(0, left - rooms[i] - 2)
    parts = []
    for i, row in enumerate(rows):
        if text := fitted(*row, min(rooms[i], budget)):
            parts.append(text)
            budget -= len(text) + 2
    rest = len(rows) - len(parts)
    if rest:
        parts.append(f"y {rest} {'archivo' if rest == 1 else 'archivos'} más")
    return PENDING + "; ".join(parts)


def split_failures(note):
    """Separa la nota de una tarea de la enumeración de pruebas que añade `failure_list`."""
    text, mark, listed = str(note or "").partition("\n" + PENDING)
    return text, mark[1:] + listed


def missing_tests(note):
    """Indica si la enumeración de una nota deja pruebas sin citar, porque no cabían o no se leyeron."""
    listed = split_failures(note)[1]
    return listed.endswith(UNREAD) or bool(re.search(r" y \d+ más(?:;|$)|; y \d+ archivos? más$", listed))


def keep_failures(before, note):
    """Conserva en la nota nueva la enumeración que tuviera la anterior."""
    listed = split_failures(before)[1]
    return f"{note}\n{listed}" if listed and not split_failures(note)[1] else note


def review_evidence(commands, passed, failed):
    """Resumen del trabajo observado por Custodia, sin salida ni órdenes del agente."""
    if not commands:
        return "Custodia no registró comprobaciones del revisor."
    return f"Comandos ejecutados: {commands}. Salidas correctas confirmadas: {passed}. Fallos confirmados: {failed}."


def command_exit(state):
    metadata = state.get("metadata")
    if isinstance(metadata, dict):
        code = metadata.get("exit", metadata.get("exitCode"))
        if type(code) is int:
            return code
    return None


def parse(line):
    try:
        event = json.loads(line)
        if not isinstance(event, dict):
            return None
        kind = event.get("type", "")
        part = event.get("part") or event
        state = part.get("state", {})
        usage = part.get("tokens") or part.get("usage") or {}
        size = max(
            int(usage.get("total") or 0),
            sum(
                int(i or 0)
                for i in (usage.get("input"), usage.get("output"), (usage.get("cache") or {}).get("read"))
            ),
        )
        text = ""
        if kind in ("text", "text-delta", "message"):
            text = part.get("text", "")
        if kind == "tool_use":
            params = state.get("input", {})
            label = part.get("tool") or part.get("name") or "Herramienta"
            detail = next(
                (
                    params[k]
                    for k in ("description", "path", "filePath", "command", "pattern")
                    if params.get(k)
                ),
                None,
            )
            text = (
                str(label)
                + "  ·  "
                + str(detail or state.get("title") or state.get("status") or "ejecutada")
            )
        if kind in ("error", "session.error"):
            text = "Error comunicado por OpenCode"
        row = dict(
            type=kind,
            text=clean(text, 1600),
            size=size,
            reason=part.get("reason"),
            session=event.get("sessionID"),
            at=event.get("timestamp"),
        )
        if kind == "step_finish":
            if valid_count(usage.get("reasoning")):
                row["reasoning"] = usage["reasoning"]
            if isinstance(part.get("id"), str):
                row["step_id"] = part["id"]
        return row
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def tail(path, limit=1200000):
    if path is None or path.is_symlink() or not path.is_file():
        return []
    with path.open("rb") as src:
        src.seek(0, 2)
        if src.tell() > limit:
            src.seek(-limit, 2)
            src.readline(limit)
        else:
            src.seek(0)
        return src.read(limit).splitlines()


def last(path):
    out = dict(lines=[], session=None, context=None, updated=None)
    for line in tail(path):
        row = parse(line)
        if not row:
            continue
        if row["at"]:
            out["updated"] = row["at"]
        if row["session"]:
            out["session"] = row["session"]
        if row["size"]:
            out["context"] = row["size"]
        if row["text"]:
            out["lines"].append(row)
    out["lines"] = out["lines"][-60:]
    return out


def digest(path, limit=2400):
    """Resumen de una sesión para la siguiente: lecturas, cambios, comandos y último mensaje."""
    reads, edits, commands, text = [], [], [], ""
    for line in tail(path, 6000000):
        try:
            event = json.loads(line)
            part = event.get("part") or {}
            kind = event.get("type")
            if kind == "text":
                text = str(part.get("text") or text)
            if kind != "tool_use":
                continue
            tool = part.get("tool") or part.get("name")
            state = part.get("state") or {}
            params = state.get("input") or {}
            target = params.get("filePath") or params.get("path")
            if tool == "read" and target:
                reads.append(str(target))
            elif tool in ("edit", "write", "patch") and target:
                edits.append(str(target))
            elif tool in ("shell", "bash") and params.get("command"):
                code = command_exit(state)
                status = (
                    f"salida {code}" if state.get("status") == "completed" and code is not None
                    else "error de herramienta" if state.get("status") == "error"
                    else "resultado desconocido"
                )
                command = clean(str(params["command"]).split("\n", 1)[0], 95)
                commands.append(f"{command} ({status})")
        except (ValueError, TypeError, AttributeError):
            continue

    def unique(items, n):
        return list(dict.fromkeys(reversed(items)))[:n][::-1]

    rows = []
    if commands:
        rows.append("Comandos observados: " + " | ".join(unique(commands, 6)))
    if text:
        rows.append("Último mensaje: " + clean(text[-380:], 380))
    if edits:
        rows.append("Archivos modificados: " + ", ".join(unique(edits, 12)))
    if reads:
        rows.append("Archivos ya leídos: " + ", ".join(unique(reads, 12)))
    return clean("\n".join(rows), limit) if rows else ""


def cloud(path):
    """Mensajes y herramientas de Claude Code (stream-json) o Codex (exec --json)."""
    out = dict(lines=[], session=None, context=None, updated=None)
    for line in tail(path):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict):
            continue
        kind = e.get("type")
        out["session"] = e.get("session_id") or e.get("thread_id") or out["session"]
        rows = []
        if kind == "assistant":
            for part in (e.get("message") or {}).get("content") or []:
                if part.get("type") == "text":
                    rows.append(("text", part.get("text")))
                elif part.get("type") == "tool_use":
                    params = part.get("input") or {}
                    detail = next((params[k] for k in ("description", "file_path", "command", "pattern", "url", "query") if params.get(k)), "")
                    rows.append(("tool_use", f"{part.get('name')}  ·  {detail}"))
        elif kind == "result":
            rows.append(("text", "Resultado · " + str(e.get("result") or e.get("subtype"))))
        elif kind in ("item.started", "item.completed"):
            item = e.get("item") or {}
            t = item.get("type")
            if t == "agent_message" and kind == "item.completed":
                rows.append(("text", item.get("text")))
            elif t == "command_execution" and kind == "item.started":
                rows.append(("tool_use", "shell  ·  " + str(item.get("command"))))
            elif t in ("file_change", "web_search", "mcp_tool_call", "image_generation") and kind == "item.completed":
                rows.append(("tool_use", t + "  ·  " + str(item.get("changes") or item.get("query") or item.get("tool") or "")[:300]))
        elif kind in ("turn.failed", "error"):
            rows.append(("text", "Error · " + str(e.get("error") or e.get("message"))))
        for k, txt in rows:
            if txt:
                out["lines"].append(dict(type=k, text=clean(txt, 1600), size=0, reason=None, session=out["session"], at=None))
    out["lines"] = out["lines"][-60:]
    return out
