"""Velocidad real de inferencia: prefill y decode, instantánea, media y máxima.

Fuente preferida: los contadores Prometheus de /metrics que publican llama.cpp y NInfer
(tokens y segundos de prefill y de decode). Alternativa: el uso y los tiempos de cada
petición que atraviesa la pasarela de Custodia. Si un servidor no expone ninguna de las
dos cosas, la telemetría lo indica en lugar de estimar.
"""

import collections
import http.client
import json
import math
import re
import threading
import time
from contextlib import contextmanager
from urllib.parse import urlparse

COUNTERS = dict(
    prompt="llamacpp:prompt_tokens_total",
    prompt_s="llamacpp:prompt_seconds_total",
    decode="llamacpp:tokens_predicted_total",
    decode_s="llamacpp:tokens_predicted_seconds_total",
)
BUSY = ("llamacpp:requests_processing",)
NS_PER_MS = 1_000_000
MAX_COUNT = 2**53 - 1
MEASURE_EVENT_LIMIT = 1024 * 1024
SSE_LINE_END = re.compile(rb"\r\n?|\n")


def valid_count(value):
    return type(value) is int and 0 <= value <= MAX_COUNT


def useful_delta(event):
    """Identifica el primer fragmento con texto o una llamada en construcción."""
    choices = event.get("choices")
    if not isinstance(choices, list):
        return False
    for choice in choices:
        delta = choice.get("delta") if isinstance(choice, dict) else None
        if not isinstance(delta, dict):
            continue
        if any(isinstance(delta.get(key), str) and delta[key] for key in ("content", "reasoning", "reasoning_content")):
            return True
        calls = delta.get("tool_calls")
        for call in calls if isinstance(calls, list) else ():
            function = call.get("function") if isinstance(call, dict) else None
            if isinstance(function, dict) and any(
                isinstance(function.get(key), str) and function[key] for key in ("name", "arguments")
            ):
                return True
    return False


class Turn:
    """Medición efímera de un turno. Activity protege las cifras de la pasarela."""

    def __init__(self, enabled):
        self.enabled = enabled
        self.start = time.monotonic_ns() if enabled else None
        self.blocks = dict(copy=0, agent=0, check=0, retry=0, git=0)
        self.attempts = self.tools = 0
        self.usage = dict(requests=0, known_in=0, known_out=0, input=0, output=0)
        self.pending = self.wait = self.generation = 0
        self.first_request = self.last_end = self.agent_start = self.agent_end = None
        self.complete = True
        self.sealed = False

    @contextmanager
    def measure(self, key):
        if not self.enabled:
            yield
            return
        start = time.monotonic_ns()
        if key == "agent":
            self.agent_start = start
        if key in ("check", "retry"):
            self.attempts += 1
        try:
            yield
        finally:
            end = time.monotonic_ns()
            self.blocks[key] += end - start
            if key == "agent":
                self.agent_end = end

    def complete_request(self, stats, interval):
        self.pending -= 1
        start, first, end = interval
        self.usage["requests"] += 1
        prompt = stats.get("prompt")
        cached = stats.get("cached", 0)
        completion = stats.get("completion")
        if valid_count(prompt) and valid_count(cached):
            self.usage["known_in"] += 1
            self.usage["input"] += max(0, prompt - cached)
        if valid_count(completion):
            self.usage["known_out"] += 1
            self.usage["output"] += completion
        if first is None or not start <= first <= end or (self.last_end is not None and start < self.last_end):
            self.complete = False
        else:
            self.wait += first - start
            self.generation += end - first
        if self.first_request is None:
            self.first_request = start
        self.last_end = end

    def close(self, end):
        if not self.enabled:
            return None
        blocks = {f"{key}_ms": value // NS_PER_MS for key, value in self.blocks.items()}
        active = (end - self.start) // NS_PER_MS
        row = dict(blocks, turns=1, active_ms=active, other_ms=active - sum(blocks.values()),
                   attempts=self.attempts, tools=self.tools,
                   split_turns=0, wait_first_ms=0, generation_ms=0, outside_ms=0, **self.usage)
        if (self.complete and not self.pending and self.usage["requests"] and self.agent_end is not None
                and self.agent_start <= self.first_request <= self.last_end <= self.agent_end):
            wait = self.wait // NS_PER_MS
            generation = self.generation // NS_PER_MS
            row.update(split_turns=1, wait_first_ms=wait, generation_ms=generation,
                       outside_ms=blocks["agent_ms"] - wait - generation)
        return row


def valid_metric(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def scrape(port, timeout=0.8):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        conn.request("GET", "/metrics")
        r = conn.getresponse()
        if r.status != 200:
            return None
        text = r.read(512 * 1024).decode(errors="replace")
    except (OSError, http.client.HTTPException):
        return None
    finally:
        conn.close()
    values = {}
    for line in text.splitlines():
        m = re.match(r"([a-zA-Z_:][a-zA-Z0-9_:]*)(?:\{[^}]*\})?\s+([0-9.eE+-]+)$", line.strip())
        if m:
            try:
                values[m[1]] = float(m[2])
            except ValueError:
                pass
    if not all(valid_metric(values.get(v)) for v in COUNTERS.values()):
        return None
    out = {k: values[v] for k, v in COUNTERS.items()}
    out["busy"] = next((values[b] for b in BUSY if b in values), None)
    return out


class Meter:
    """Muestrea el servidor y agrega velocidades. Seguro entre hilos."""

    WINDOW = 2.5

    def __init__(self):
        self.mu = threading.Lock()
        self.samples = collections.deque(maxlen=600)
        self.base = None
        self.port = None
        self.model = None
        self.period = 0
        self.source = None
        self.peak = dict(prefill=0.0, decode=0.0)
        self.requests = collections.deque(maxlen=50)
        self.flight = 0
        self.last_byte = 0.0
        self.history = collections.deque(maxlen=900)

    # Pasarela: actividad y estadísticas por petición
    def begin(self, period=None):
        with self.mu:
            if period is None:
                period = self.period
            if period == self.period:
                self.flight += 1
            return period

    def end(self, stats, period=None):
        with self.mu:
            if period is not None and period != self.period:
                return
            self.flight = max(0, self.flight - 1)
            if stats:
                self.requests.append(dict(stats, at=time.monotonic()))

    def byte(self, period):
        with self.mu:
            if period == self.period:
                self.last_byte = time.monotonic()

    def target(self, endpoint, model=None):
        port = urlparse(endpoint).port
        with self.mu:
            if (port, model) != (self.port, self.model):
                self.port, self.model = port, model
                self.period += 1
                self.flight = 0
                self.last_byte = 0.0
                self.source = None
                self.samples.clear()
                self.history.clear()
                self.requests.clear()
                self.base = None
                self.peak = dict(prefill=0.0, decode=0.0)

    def sample(self):
        with self.mu:
            port, period = self.port, self.period
        if not port:
            return
        row = scrape(port)
        now = time.monotonic()
        with self.mu:
            if period != self.period:
                return
            if row is None:
                self.source = None
                return
            self.source = "metrics"
            row["t"] = now
            if not self.samples or any(row[k] < self.samples[-1][k] for k in COUNTERS):
                self.base = dict(row)
                self.samples.clear()
                self.history.clear()
                self.peak = dict(prefill=0.0, decode=0.0)
            self.samples.append(row)
            rates = self._rates()
            for k in ("prefill", "decode"):
                self.peak[k] = max(self.peak[k], rates[k])
            self.history.append((time.time(), round(rates["prefill"], 1), round(rates["decode"], 1)))

    def _rates(self):
        """Velocidad en la última ventana: tokens procesados entre segundos de cómputo."""
        if len(self.samples) < 2:
            return dict(prefill=0.0, decode=0.0)
        last = self.samples[-1]
        first = next((s for s in self.samples if last["t"] - s["t"] <= self.WINDOW), self.samples[-2])
        if first is last:
            first = self.samples[-2]
        out = {}
        for k, tok, sec in (("prefill", "prompt", "prompt_s"), ("decode", "decode", "decode_s")):
            dt = last[sec] - first[sec]
            out[k] = (last[tok] - first[tok]) / dt if dt > 0.02 else 0.0
        return out

    def snapshot(self):
        with self.mu:
            now = time.monotonic()
            data = dict(source=self.source, flight=self.flight, streaming=now - self.last_byte < 3)
            if self.source == "metrics" and self.samples:
                last, base = self.samples[-1], self.base
                rates = self._rates()
                avg = {}
                for k, tok, sec in (("prefill", "prompt", "prompt_s"), ("decode", "decode", "decode_s")):
                    dt = last[sec] - base[sec]
                    avg[k] = (last[tok] - base[tok]) / dt if dt > 0.5 else None
                data.update(
                    elapsed_s=round(last["t"] - base["t"], 1),
                    busy=last.get("busy") if valid_metric(last.get("busy")) else None,
                    now=rates,
                    avg=avg,
                    peak=dict(self.peak),
                    tokens=dict(input=round(last["prompt"] - base["prompt"]), output=round(last["decode"] - base["decode"])),
                    busy_s=dict(
                        prefill=round(last["prompt_s"] - base["prompt_s"], 1),
                        decode=round(last["decode_s"] - base["decode_s"], 1),
                    ),
                )
            elif self.requests:
                last = self.requests[-1]
                data["request_count"] = len(self.requests)
                # El uso puede venir sin tiempos o con una sola de las dos velocidades.
                rates = {
                    k: [r[k] for r in self.requests if valid_metric(r.get(k))]
                    for k in ("prefill", "decode")
                }
                if any(rates.values()):
                    data.update(
                        source="requests",
                        recent=now - last["at"] <= 5,
                        now={k: last[k] if valid_metric(last.get(k)) else None for k in rates},
                        avg={k: sum(v) / len(v) if v else None for k, v in rates.items()},
                        peak={k: max(v, default=None) for k, v in rates.items()},
                    )
                data["tokens"] = {}
                for key, field in (("input", "prompt"), ("output", "completion")):
                    counts = [r[field] for r in self.requests if valid_metric(r.get(field))]
                    data["tokens"][key] = sum(counts) if counts else None
            data["history"] = list(self.history)[-120:] if self.source == "metrics" else []
            return data


class Stream:
    """Analiza al vuelo la respuesta SSE de chat/completions: primer token, uso y tiempos."""

    def __init__(self, meter, observe=None, period=None, reasoning=None, *, measure=False):
        self.meter = meter
        self.period = meter.period if meter and period is None else period
        self.observe = observe
        self.reasoning = reasoning
        self.start = time.monotonic()
        self.first = None
        self.measured_start = time.monotonic_ns() if measure else None
        self.first_useful = None
        self.measure_event = bytearray() if measure else None
        self.measure_line = bytearray()
        self.measure_first_line = True
        self.measure_skip_lf = False
        self.buf = b""
        self.event_complete = False
        self.done = False
        self.done_pending = False
        self.usage = None
        self.timings = None

    def feed(self, block):
        if self.meter:
            self.meter.byte(self.period)
        if self.measure_event is not None and block:
            self.measure_fragments(block)
        self.buf += block
        while b"\n" in self.buf:
            line, self.buf = self.buf.split(b"\n", 1)
            self.event_complete = line in (b"", b"\r")
            if self.event_complete and self.done_pending:
                self.done = True
                self.done_pending = False
            if not line.startswith(b"data:"):
                continue
            payload = line[5:].strip()
            if payload == b"[DONE]" or not payload:
                if self.reasoning and payload:
                    self.reasoning.finished = True
                    self.done_pending = True
                continue
            if self.first is None and (b'"content"' in payload or b'"reasoning' in payload or b'"tool_calls"' in payload):
                self.first = time.monotonic()
            if self.reasoning or b'"usage"' in payload or b'"timings"' in payload:
                try:
                    event = json.loads(payload)
                except (ValueError, RecursionError):
                    if self.reasoning:
                        self.reasoning.invalid = True
                    continue
                if self.reasoning:
                    self.reasoning.observe(event)
                if not isinstance(event, dict):
                    continue
                self.usage = event.get("usage") or self.usage
                timings = event.get("timings")
                if isinstance(timings, dict) and timings:
                    self.timings = timings
                    if self.observe:
                        self.observe(timings)
        return bool(self.reasoning and self.event_complete and not self.buf and self.reasoning.check())

    def measure_fragments(self, block):
        # La lectura de velocidades conserva su tratamiento anterior de las líneas.
        start = int(self.measure_skip_lf and block.startswith(b"\n"))
        self.measure_skip_lf = block.endswith(b"\r")
        for separator in SSE_LINE_END.finditer(block, start):
            if not self.measure_line_part(block, start, separator.start()):
                return
            start = separator.end()
            line = self.measure_line
            if self.measure_first_line:
                line = line.removeprefix(b"\xef\xbb\xbf")
                self.measure_first_line = False
            if line.startswith(b"data:"):
                self.measure_event.extend(line[5:].lstrip(b" "))
                self.measure_event.append(10)
            elif not line and self.measure_event:
                try:
                    event = json.loads(self.measure_event)
                except (ValueError, RecursionError):
                    event = None
                self.measure_event.clear()
                if isinstance(event, dict) and useful_delta(event):
                    self.first_useful = time.monotonic_ns()
                    self.measure_event = None
                    return
            self.measure_line.clear()
        self.measure_line_part(block, start, len(block))

    def measure_line_part(self, block, start, end):
        if len(self.measure_event) + len(self.measure_line) + end - start > MEASURE_EVENT_LIMIT:
            # El evento omitido podría haber sido el primero útil.
            self.measure_event = None
            self.measure_line.clear()
            return False
        self.measure_line.extend(block[start:end])
        return True

    def measured_interval(self):
        if self.measured_start is not None:
            return self.measured_start, self.first_useful, time.monotonic_ns()

    def output_limit(self, *, end=False):
        return (self.reasoning and (end or self.done) and self.event_complete and not self.buf
                and self.reasoning.output_limit() and self.reasoning.trace.stop_at_output_limit())

    def stats(self):
        end = time.monotonic()
        u = self.usage if isinstance(self.usage, dict) else {}
        t = self.timings if isinstance(self.timings, dict) else {}
        prompt = u.get("prompt_tokens")
        completion = u.get("completion_tokens", t.get("predicted_n"))
        details = u.get("prompt_tokens_details")
        cached = details.get("cached_tokens") if isinstance(details, dict) else None
        if cached is None:
            cached = t.get("cache_n") or 0
        if not valid_metric(cached):
            cached = 0
        if not valid_metric(prompt):
            prompt = t["prompt_n"] + cached if valid_metric(t.get("prompt_n")) else None
        if not valid_metric(completion):
            completion = None
        out = dict(prompt=prompt, completion=completion, cached=cached, duration=round(end - self.start, 3))
        # Primero los tiempos que mide el propio servidor; si no los da, los de la pasarela.
        if valid_metric(t.get("prompt_per_second")) or valid_metric(t.get("predicted_per_second")):
            out["prefill"] = t.get("prompt_per_second")
            out["decode"] = t.get("predicted_per_second")
        elif self.first and prompt and completion:
            ttft = self.first - self.start
            out["prefill"] = (prompt - cached) / ttft if ttft > 0.05 and prompt > cached else None
            gen = end - self.first
            out["decode"] = completion / gen if gen > 0.05 else None
        return out
