"""Política local de razonamiento por intento. Los contadores de calidad son independientes de la recuperación."""

import json
import re
import threading

LIMITS = {"low": 8192, "high": 16384, "xhigh": 16384}
GUIDANCE = (
    "Elige una acción concreta para comprobar tu hipótesis. "
    "Si estás bloqueado, indica el impedimento y la evidencia."
)


def profile(conf):
    return [conf["model"], conf["endpoint"]]


def reset(task, *, keep_budget=False):
    previous = task.pop("adaptive", {})
    if keep_budget and previous.get("used"):
        task["adaptive"] = {"used": True}


def decide(conf, task, rejected=False):
    """La configuración guardada es global. Esta decisión solo pertenece a la invocación reservada."""
    policy = conf.get("reasoning_policy", "configured")
    manual = conf.get("reasoning_effort", "auto")
    levels = conf.get("reasoning_levels") or []

    def choice(effort, reason):
        return dict(policy=policy, effort=effort, reason=reason)

    if policy != "adaptive":
        return choice(manual, "default" if manual == "auto" else "manual")
    if rejected:
        return choice("auto", "rejected")
    if task is None:
        return choice(manual if not levels or manual in levels else "auto", "docs")
    if "low" not in levels:
        return choice("auto", "unknown")

    def target(level, reason):
        if level in levels:
            return choice(level, reason)
        if level == "xhigh" and "high" in levels:
            return choice("high", "fallback")
        return choice("low", "fallback" if "xhigh" in levels else "limited")

    weight = task.get("weight", 1)
    if task["phase"] == "QA":
        if task.get("audit"):
            return target("xhigh", "audit")
        return target("xhigh", "complex") if weight >= 5 else target("high", "review")

    state = task.get("adaptive", {})
    if state.get("guide"):
        return choice("low", "refocus")
    if state.get("rejections", 0) >= 2:
        return target("xhigh", "rejections")
    if state.get("failures", 0) >= 2:
        return target("xhigh", "failures")
    if weight >= 5:
        return target("xhigh", "complex")
    if state.get("rejections"):
        return target("high", "rejection")
    if state.get("failures"):
        return target("high", "failure")
    if task.get("visual"):
        return target("high", "visual")
    if weight >= 3:
        return target("high", "intermediate")
    return choice("low", "routine")


def quality(task, decision, result):
    """Aplicar una única vez, con la fase original y el resultado de la comprobación independiente."""
    if decision["policy"] != "adaptive" or decision["effort"] == "auto":
        return
    if result not in ("OK", "DONE", "FAIL", "GATE", "NOCHANGE"):
        return
    state = task.setdefault("adaptive", {})
    if task["phase"] == "QA":
        if result == "FAIL":
            state["failures"] = 0
            state["rejections"] = min(2, state.get("rejections", 0) + 1)
    elif state.get("rejections", 0) >= 2 or state.get("failures", 0) >= 2:
        # El relevo guiado a Bajo no consume la subida pendiente.
        if decision["reason"] == "refocus":
            return
        state.update(failures=0, rejections=0)
    elif result in ("OK", "DONE"):
        state["failures"] = 0
    else:
        state["failures"] = min(2, state.get("failures", 0) + 1)


def intervene(task):
    """Reservar el único relevo de la versión actual. La orientación se entrega al próximo turno."""
    task["adaptive"] = dict(task.get("adaptive", {}), used=True, guide=True)


def rejected_parameter(status, raw):
    """Solo una negativa explícita al parámetro. No conservar el cuerpo de error."""
    if status not in (400, 422):
        return False
    try:
        body = json.loads(raw)
    except (ValueError, RecursionError):
        return False
    error = body.get("error") if isinstance(body, dict) else None
    if not isinstance(error, dict):
        return False
    param = error.get("param")
    message = str(error.get("message", "")).lower()
    if param not in (None, "reasoning_effort"):
        return False
    if param == "reasoning_effort" and error.get("code") in ("unsupported_parameter", "unknown_parameter"):
        return True
    refusal = r"\b(?:unsupported|not supported|does not support|unknown|unrecognized|not permitted|unexpected)\b"
    if param:
        return bool(re.search(refusal, message))
    name = r"\breasoning_effort\b"
    return bool(re.search(rf"{refusal}(?: parameter| field| argument)?\W+{name}|{name}\W+(?:is )?{refusal}", message))


def agent_request(body):
    """Solo generación interactiva con herramientas. Las peticiones auxiliares quedan excluidas."""
    tools = body.get("tools")
    msgs = body.get("messages")
    return (
        body.get("stream") is True
        and body.get("n", 1) == 1
        and body.get("tool_choice") != "none"
        and isinstance(msgs, list)
        and any(isinstance(m, dict) and m.get("role") == "user" for m in msgs)
        and isinstance(tools, list)
        and any(isinstance(t, dict) and isinstance(t.get("function"), dict)
                and t["function"].get("name") in ("read", "write", "edit", "shell", "bash", "apply_patch")
                for t in tools)
    )


def valid_count(value):
    return type(value) is int and 0 <= value <= 2**63 - 1


# Coste por nivel solicitado en trabajo adaptativo local. No confirma el nivel interno del motor.
EFFORT_KEYS = ("low", "high", "xhigh", "auto")
EFFORT_FIELDS = ("turns", "active_ms", "generated", "requests", "measured", "rejections", "approved")


def valid_effort_row(row):
    return (isinstance(row, dict) and set(row) == set(EFFORT_FIELDS)
            and all(valid_count(row[k]) for k in EFFORT_FIELDS)
            and row["turns"] > 0 and row["measured"] <= row["requests"] and row["rejections"] <= row["turns"])


def effort_stats(data):
    """El mapa validado o None. Un mapa corrupto se ignora entero."""
    if (isinstance(data, dict) and all(k in EFFORT_KEYS for k in data)
            and all(valid_effort_row(row) for row in data.values())):
        return data
    return None


def effort_level(decision):
    """Nivel solicitado que se contabiliza, o None para manual, documentación y nube."""
    if not isinstance(decision, dict) or decision.get("policy") != "adaptive" or decision.get("reason") == "docs":
        return None
    return decision.get("effort") if decision.get("effort") in EFFORT_KEYS else None


def record_effort(stats, level, *, active_ms, generated, requests, measured, rejected):
    """Suma un intento cerrado al nivel solicitado. Un mapa corrupto empieza limpio."""
    data = dict(effort_stats(stats.get("adaptive_effort")) or {})
    row = dict(data.get(level) or dict.fromkeys(EFFORT_FIELDS, 0))
    row.update(turns=row["turns"] + 1, active_ms=row["active_ms"] + active_ms, generated=row["generated"] + generated,
               requests=row["requests"] + requests, measured=row["measured"] + measured,
               rejections=row["rejections"] + int(rejected))
    if valid_effort_row(row):
        data[level] = row
    stats["adaptive_effort"] = data


def approve_effort(stats, level, weight):
    data = effort_stats(stats.get("adaptive_effort"))
    if data and level in data:
        row = dict(data[level], approved=data[level]["approved"] + weight)
        if valid_effort_row(row):
            stats["adaptive_effort"] = dict(data, **{level: row})


class Request:
    """Una respuesta SSE. Solo se retienen señales de presencia y contadores acumulados."""

    def __init__(self, trace):
        self.trace = trace
        self.count = None
        self.finished = False
        self.finish_reason = None
        self.action = False
        self.invalid = False
        self.generating = False
        self.checked = False

    def observe(self, event):
        if not isinstance(event, dict) or event.get("error"):
            self.invalid = True
            return
        usage = event.get("usage")
        detail = usage.get("completion_tokens_details") if isinstance(usage, dict) else None
        if isinstance(detail, dict) and "reasoning_tokens" in detail:
            count = detail["reasoning_tokens"]
            if not valid_count(count) or (self.count is not None and count < self.count):
                self.invalid = True
            else:
                self.count = count
        choices = event.get("choices")
        if choices == [] and usage is not None:
            # La muestra de uso al cierre no demuestra que la generación siga activa.
            self.finished = True
            return
        if not isinstance(choices, list) or len(choices) != 1 or not isinstance(choices[0], dict):
            self.invalid = True
            return
        item = choices[0]
        reason = item.get("finish_reason")
        if reason is not None:
            if not isinstance(reason, str) or self.finish_reason not in (None, reason):
                self.invalid = True
            self.finish_reason = reason
            self.finished = True
        delta = item.get("delta")
        if not isinstance(delta, dict) or item.get("index", 0) != 0:
            self.invalid = True
            return
        if delta.get("content") or delta.get("tool_calls") or delta.get("function_call") or delta.get("refusal"):
            self.action = True
        # Un evento de uso al cierre puede preceder a [DONE]. Exigir generación en la muestra activa.
        self.generating = any(isinstance(delta.get(k), str) and delta[k] for k in ("reasoning_content", "reasoning"))

    def check(self):
        """Evaluar después de procesar el bloque entero, incluida cualquier herramienta o cierre."""
        with self.trace.mu:
            self.trace.pending = None if self.invalid or self.finished else self.count
        if self.checked or self.invalid or self.action or self.finished or not self.generating:
            return False
        if self.count is None or not self.trace.limit or self.count < self.trace.limit:
            return False
        self.checked = True
        return self.trace.threshold()

    def close(self):
        self.trace.close_request(self.count if not self.invalid else None, self.finished, self.action or self.invalid)

    def output_limit(self):
        return not self.invalid and not self.action and self.finish_reason == "length"


class Trace:
    """Relaciona los pasos de OpenCode y las peticiones del turno sin duplicar la medición."""

    def __init__(self, decision, reserve=None):
        self.limit = LIMITS.get(decision["effort"]) if decision["policy"] == "adaptive" else None
        self.reserve = reserve
        self.interrupted = threading.Event()
        self.reserve_output = None
        self.output_interrupted = threading.Event()
        self.output_result = None
        self.observed = False
        self.mu = threading.Lock()
        self.steps = []
        self.ids = set()
        self.requests = []
        self.pending = None
        self.action = False
        self.auxiliary = False

    def threshold(self):
        self.observed = True
        # La reserva toma el bloqueo del registro. No llamarla con el de la telemetría.
        reserve = self.reserve
        if reserve and not self.interrupted.is_set() and reserve():
            self.interrupted.set()
            return True
        return False

    def stop_at_output_limit(self):
        reserve = self.reserve_output
        if reserve and not self.output_interrupted.is_set():
            self.output_result = reserve()
        if self.output_result:
            self.output_interrupted.set()
            return True
        return False

    def close_request(self, count, finished, action):
        with self.mu:
            self.pending = None
            self.requests.append((count, finished, action))

    def event(self, row):
        kind = row["type"]
        with self.mu:
            if kind == "step_start":
                self.action = False
            elif kind in ("tool_use", "text", "text-delta", "message"):
                self.action = True
            elif kind == "step_finish":
                key = row.get("step_id")
                if key and key in self.ids:
                    return
                if key:
                    self.ids.add(key)
                value = row.get("reasoning")
                self.steps.append((value if valid_count(value) else None, self.action, row["reason"] == "stop"))

    def late(self):
        """Solo al cerrar sin recibo. Una acción útil de ese paso invalida la orientación."""
        with self.mu:
            if not self.limit or not self.steps or self.interrupted.is_set() or self.auxiliary:
                return False
            count, action, stopped = self.steps[-1]
            if action or self.action or not stopped:
                return False
            if self.requests:
                if len(self.steps) != len(self.requests):
                    return False
                sample, finished, acted = self.requests[-1]
                if acted or not finished:
                    return False
                if count is None:
                    count = sample
            return count is not None and count >= self.limit

    def summary(self):
        with self.mu:
            counts = [step[0] for step in self.steps]
            reported = sum(value is not None for value in counts)
            matched = not self.auxiliary and len(self.requests) == len(counts)
            if matched:
                for i, (count, finished, _) in enumerate(self.requests):
                    if counts[i] is None and finished:
                        counts[i] = count
            measured = sum(value is not None for value in counts)
            partial = [value for i, (value, finished, _) in enumerate(self.requests)
                       if not finished and value is not None and not (matched and counts[i] is not None)]
            if self.pending is not None:
                partial.append(self.pending)
            return dict(steps=len(counts), measured=measured, opencode=reported, gateway=measured - reported,
                        tokens=sum(value for value in counts if value is not None),
                        partial=sum(partial), partial_requests=len(partial))
