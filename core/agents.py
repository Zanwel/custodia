"""Agentes de documentación y supervisión: Claude Code y Codex dentro de Bubblewrap.

Usan su propia sesión iniciada (~/.claude o ~/.codex), sus herramientas nativas y su
configuración, que se monta en solo lectura. Trabajan en /work con salida a Internet por el
proxy de Custodia. No ven el resto del HOME ni otros proyectos.
"""

import contextlib
import json
import shutil
import tempfile
from pathlib import Path

from . import net, sandbox
from .common import Fault
from .stream import clean

CLOUD = ("claude", "codex")
LABEL = dict(claude="Claude Code", codex="Codex", opencode="OpenCode (modelo local)")


def available():
    return {a: bool(shutil.which(a)) and (Path.home() / (".claude" if a == "claude" else ".codex")).is_dir() for a in CLOUD}


class CloudReply:
    """Lee el flujo JSON de Claude Code (stream-json) o de Codex (exec --json)."""

    def __init__(self, agent):
        self.agent = agent
        self.session = None
        self.text = ""
        self.ok = None
        self.error = ""
        self.actions = 0
        self.previous = None
        self.fresh = False
        self.tokens_in = 0
        self.tokens_out = 0
        self.limit = False
        self.reset = 0

    def progress(self):
        fresh, self.fresh = self.fresh, False
        return fresh

    def act(self, stamp):
        self.actions += 1
        self.fresh = stamp != self.previous
        self.previous = stamp

    def feed(self, line):
        try:
            e = json.loads(line)
        except ValueError:
            return
        if not isinstance(e, dict):
            return
        kind = e.get("type")
        if self.agent == "claude":
            self.session = e.get("session_id") or self.session
            if kind == "assistant":
                for part in (e.get("message") or {}).get("content") or []:
                    if part.get("type") == "tool_use":
                        self.act(json.dumps(part.get("input"), sort_keys=True)[:400])
                    elif part.get("type") == "text":
                        self.text = str(part.get("text") or "")[-4000:]
            elif kind == "result":
                self.ok = e.get("subtype") == "success" and not e.get("is_error")
                self.text = str(e.get("result") or self.text)[-4000:]
                u = e.get("usage") or {}
                self.tokens_in = (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
                self.tokens_out = u.get("output_tokens") or 0
                if not self.ok:
                    self.error = clean(e.get("result") or e.get("subtype") or "error", 300)
            elif kind == "rate_limit_event" or "rate_limit" in str(kind):
                info = e.get("rate_limit_info") or {}
                if info.get("status") == "rejected":
                    self.limit = True
                    at = info.get("resetsAt") or 0
                    self.reset = int(at * 1000 if at < 1e11 else at) if isinstance(at, (int, float)) else 0
        else:
            if kind == "thread.started":
                self.session = e.get("thread_id") or self.session
            item = e.get("item") or {}
            if kind == "item.started" and item.get("type") in ("command_execution", "file_change", "mcp_tool_call", "web_search"):
                self.act(json.dumps(item.get("command") or item.get("changes") or item.get("query") or item, sort_keys=True)[:400])
            if kind == "item.completed" and item.get("type") == "agent_message":
                self.text = str(item.get("text") or "")[-4000:]
            if kind == "item.completed" and item.get("type") == "image_generation":
                self.act("image")
            if kind == "turn.completed":
                self.ok = True
                u = e.get("usage") or {}
                self.tokens_in += (u.get("input_tokens") or 0) - (u.get("cached_input_tokens") or 0)
                self.tokens_out += u.get("output_tokens") or 0
            if kind in ("turn.failed", "error"):
                self.ok = False
                err = e.get("error") or {}
                self.error = clean(err.get("message") if isinstance(err, dict) else e.get("message") or "error", 300)
                if any(w in self.error.lower() for w in ("usage limit", "rate limit", "quota")):
                    self.limit = True
                    self.reset = reset_time(self.error)


def reset_time(text, now=None):
    """Hora de reinicio de cuota en avisos como «try again at Dec 13th, 2026 1:24 AM» (hora local)."""
    import datetime as dt
    import re

    m = re.search(r"try again at ([A-Z][a-z]{2}) (\d{1,2})(?:st|nd|rd|th)?, (\d{4}) (\d{1,2}):(\d{2}) ?([AP]M)", text or "")
    if not m:
        return 0
    month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(m[1]) + 1 if m[1] in "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec" else 0
    if not month:
        return 0
    hour = int(m[4]) % 12 + (12 if m[6] == "PM" else 0)
    try:
        return int(dt.datetime(int(m[3]), month, int(m[2]), hour, int(m[5])).timestamp() * 1000)
    except ValueError:
        return 0


def command(agent, prompt, session=None, images=False):
    if agent == "claude":
        args = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--dangerously-skip-permissions"]
        if session:
            args += ["--resume", session]
        return args + [prompt]
    # Codex conserva su propio aislamiento (workspace-write) dentro de Bubblewrap.
    base = ["codex", "exec", "--json", "--skip-git-repo-check", "-s", "workspace-write"]
    if images:
        base += ["--enable", "image_generation"]
    if session:
        return base + ["resume", session, prompt]
    return base + [prompt]


def run(agent, work, log, prompt, stop, home, session=None, images=False, display=False, idle=1500):
    """Una sesión de un agente de la nube. Devuelve result OK, RETRY, LIMIT o STOP."""
    if agent not in CLOUD:
        raise Fault("Agente no admitido.")
    reply = CloudReply(agent)
    with tempfile.TemporaryDirectory(prefix="cus-cloud-") as name, contextlib.ExitStack() as stack:
        temp = Path(name)
        relay = temp / "relay"
        relay.mkdir()
        stack.enter_context(net.services(relay, log.with_suffix(".net.log"), {}))
        args = command(agent, prompt, session, images)
        try:
            sandbox.run(
                sandbox.isolated(work, temp, args, home=home, agent=agent, display=display),
                log,
                stop,
                reply,
                idle=idle,
                stagnant=3600,
                failure=f"{LABEL[agent]} terminó con un error.",
            )
            result = "OK" if reply.ok else "RETRY"
            note = reply.text if reply.ok else (reply.error or "Sin resultado final.")
        except sandbox.Stop:
            result, note = "STOP", "Sesión pausada"
        except Fault as e:
            result, note = "RETRY", str(e) + (" · " + reply.error if reply.error else "")
        if reply.limit:
            result, note = "LIMIT", "Límite de uso de " + LABEL[agent] + ". Se reintentará más tarde."
    return dict(
        reset=reply.reset,
        result=result,
        note=clean(note, 1500),
        session=reply.session,
        tokens_in=reply.tokens_in,
        tokens_out=reply.tokens_out,
        actions=reply.actions,
    )


def escalation_prompt(p, t, notes, error):
    return f"""Eres el supervisor técnico de Custodia. Un modelo local implementa el proyecto "{p["name"]}" y está
atascado en la tarea {t["id"]} · {t["title"]}. NO implementes la tarea: diagnostica el bloqueo y deja una guía.

Criterio de aceptación de la tarea:
{t["accept"]}

Comando de comprobación: {t.get("check") or p["check"]}
Último error registrado: {error}

Notas del implementador:
{notes or "(sin notas)"}

Qué debes hacer en /work:
1. Lee lo imprescindible del código y de spec/ para entender la causa raíz.
2. Si la especificación es incorrecta, ambigua o la tarea es demasiado grande, corrige la especificación
   en spec/ (y spec/custodia.json manteniendo el contrato) o divide la tarea en pasos claros.
3. Escribe en /work/.custodia/notas/{t["id"]}.md una sección "## Guía del supervisor" con el diagnóstico,
   el enfoque recomendado paso a paso, archivos y funciones concretas y errores que evitar.
No hagas commits. Termina con un resumen de una línea."""
