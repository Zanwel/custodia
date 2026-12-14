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


def check_diagnostic(path, code):
    """Conserva el primer fallo de Playwright aunque el registro termine con adjuntos."""
    header = re.compile(r"^\d+\)\s+\[[^]]+\]")
    ansi = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
    details, recent = [], []
    with path.open("rb") as src:
        while raw := src.readline(8192):
            line = clean(ansi.sub("", raw.decode(errors="replace")), 500)
            if not line:
                continue
            recent = (recent + [line])[-6:]
            if header.match(line):
                if details:
                    break
                details.append(line.split(" ─", 1)[0])
            elif details and re.match(r"(?:[\w.]*Error\b|Expected|Received|Timeout\b|Test timeout)", line, re.I):
                details.append(line)
                if len(details) >= 5:
                    break
    # Equilibra el nombre del caso y la aserción dentro del límite del historial.
    if details:
        name, *error = details
        location, separator, title = name.rpartition(" › ")
        if separator and len(name) > 120:
            name = clean(location, 77) + " › " + clean(title, 40)
        excerpt = clean(name, 120) + (" · " + clean(" · ".join(error), 150) if error else "")
    else:
        excerpt = clean(" · ".join(recent), 270)
    return f"Código {code}" + (f" · {excerpt}" if excerpt else " · Sin salida")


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
