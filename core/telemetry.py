"""Velocidad real de inferencia: prefill y decode, del momento, media y máxima.

La velocidad del momento sale de los tiempos y recuentos acumulados que el servidor adjunta a cada
fragmento de las peticiones de Custodia. Los contadores Prometheus de /metrics dan los totales del motor
y la actividad de otras aplicaciones: llama.cpp solo suma los tokens generados al terminar cada petición,
así que no sirven para saber qué ocurre ahora. Si un servidor no expone ninguna de las dos cosas, la
telemetría lo indica en lugar de estimar.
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


KINDS = ("prefill", "decode")
# Con menos tokens, la cifra mide el coste fijo de la petición y no la velocidad.
MIN = dict(prefill=256, decode=16)
WINDOW_MS = 2000  # cómputo que cubre la velocidad del momento
WINDOW_TOKENS = 8
STALE = 3.0  # segundos sin datos para dejar de considerar viva una lectura
STALE_CAP = 60.0
SETTLE = 2.5  # segundos en los que un movimiento de /metrics se atribuye a la última petición


def rate(kind, tokens, ms):
    """Tokens por segundo de cómputo, o None si la muestra es demasiado pequeña."""
    if valid_metric(tokens) and valid_metric(ms) and ms > 0 and tokens >= MIN[kind]:
        return tokens / ms * 1000
    return None


class Speed:
    """Velocidad del momento de una sesión o de una petición. Seguro entre hilos."""

    def __init__(self):
        self.mu = threading.Lock()
        self.phase = None
        self.points = {k: collections.deque() for k in KINDS}
        self.gap = dict.fromkeys(KINDS, 0.0)
        self.moved = dict.fromkeys(KINDS)
        self.last = dict.fromkeys(KINDS)
        self.solid = False
        self.started = 0.0

    def begin(self):
        with self.mu:
            self.started = time.monotonic()
            self.phase = "prefill"
            self.solid = False
            for k in KINDS:
                self.points[k].clear()
                self.moved[k] = None
                self.gap[k] = 0.0

    def generating(self):
        """El primer fragmento útil cierra la lectura de la entrada."""
        with self.mu:
            if self.phase:
                self.phase = "decode"

    def progress(self, data):
        if not isinstance(data, dict):
            return
        done, cached, ms = data.get("processed"), data.get("cache") or 0, data.get("time_ms")
        if all(valid_metric(x) for x in (done, cached, ms)):
            with self.mu:
                if self.phase == "prefill":
                    self._add("prefill", max(0, done - cached), ms)

    def observe(self, timings):
        """Tiempos acumulados de la petición. Los de un evento de progreso no llegan aquí."""
        with self.mu:
            tokens, ms, value = _sample(timings, "predicted")
            if tokens != 0 and (tokens is not None or value is not None):
                if self.phase:
                    self.phase = "decode"
                if tokens is None:
                    self.moved["decode"] = time.monotonic()
                    self._set("decode", value)
                else:
                    self._add("decode", tokens, ms)
            if self.phase != "prefill":
                tokens, ms, value = _sample(timings, "prompt")
                self._set("prefill", value if tokens is None else rate("prefill", tokens, ms), refresh=False)

    def finish(self, stats):
        """La media de la petición queda como última lectura si es representativa."""
        with self.mu:
            self.phase = None
            for k in KINDS:
                self._set(k, stats.get(k), refresh=False)

    def _add(self, kind, tokens, ms):
        if ms is None:
            return
        points, now = self.points[kind], time.monotonic()
        if points and (tokens < points[-1][1] or ms < points[-1][0]):
            points.clear()
        if points and tokens == points[-1][1]:
            return
        if not points:
            points.append((0.0, 0))
        points.append((ms, tokens))
        if self.moved[kind] is not None:
            self.gap[kind] = now - self.moved[kind]
        self.moved[kind] = now
        # Basta conservar un punto anterior a la ventana.
        while len(points) > 2 and ms - points[1][0] >= WINDOW_MS and (
            kind == "prefill" or tokens - points[1][1] >= WINDOW_TOKENS
        ):
            points.popleft()
        if tokens < MIN[kind]:
            return
        span = ms - points[0][0]
        if span > 0:
            self.solid = kind == "decode" and span >= 1000
            self._set(kind, (tokens - points[0][1]) / span * 1000)

    def _set(self, kind, value, refresh=True):
        # Sin refresh, repetir la misma cifra de esta petición no la rejuvenece.
        last = self.last[kind]
        if valid_metric(value) and (refresh or not last or last[0] != value or last[1] < self.started):
            self.last[kind] = (value, time.monotonic())

    def read(self, now=None):
        with self.mu:
            now = time.monotonic() if now is None else now
            fresh = {
                k: self.phase == k and self.moved[k] is not None and self.last[k] is not None
                and self.last[k][1] >= self.moved[k]
                and now - self.moved[k] <= min(STALE_CAP, max(STALE, 2 * self.gap[k]))
                for k in KINDS
            }
            return dict(
                {k: self.last[k][0] if self.last[k] else None for k in KINDS},
                fresh=fresh,
                age={k: round(max(0.0, now - self.last[k][1]), 1) if self.last[k] else None for k in KINDS},
                phase=self.phase,
            )


def _sample(timings, prefix):
    """Recuento, milisegundos y velocidad de una fase. Deduce el tiempo si el servidor solo da la velocidad."""
    tokens, ms, value = (timings.get(prefix + x) for x in ("_n", "_ms", "_per_second"))
    tokens = tokens if valid_metric(tokens) else None
    value = value if valid_metric(value) else None
    if not valid_metric(ms):
        ms = tokens / value * 1000 if tokens is not None and value else None
    return tokens, ms, value


class Meter:
    """Muestrea el servidor y agrega velocidades. Seguro entre hilos."""

    def __init__(self):
        self.mu = threading.Lock()
        self.samples = collections.deque(maxlen=600)
        self.base = None
        self.port = None
        self.model = None
        self.period = 0
        self.source = None
        self.plain = None  # período cuyo servidor rechaza los campos opcionales
        self.peak = dict.fromkeys(KINDS)
        self.last = dict.fromkeys(KINDS)
        # Peticiones demasiado pequeñas: el contador las suma, pero no entran en la media.
        self.skipped = {k: [0, 0.0] for k in KINDS}
        self.requests = collections.deque(maxlen=50)
        self.streams = []
        self.flight = 0
        self.closed = None
        self.owned = False  # el contador aún puede incluir peticiones de Custodia
        self.last_byte = 0.0
        self.history = collections.deque(maxlen=900)

    # Pasarela: actividad y estadísticas por petición
    def begin(self, period=None, stream=None):
        with self.mu:
            if period is None:
                period = self.period
            if period == self.period:
                self.flight += 1
                if stream:
                    self.streams.append(stream)
            return period

    def end(self, stats, period=None, stream=None):
        with self.mu:
            if period is not None and period != self.period:
                return
            self.flight = max(0, self.flight - 1)
            if stream in self.streams:
                self.streams.remove(stream)
            self.closed = time.monotonic()
            # Solo hay que descartar un tramo si ya se leyó el contador en este período.
            self.owned = bool(self.samples)
            if stream:
                stream.speed.finish(stats or {})
            if stats:
                self.requests.append(dict(stats, at=self.closed))
                for k in KINDS:
                    if valid_metric(stats.get(k)):
                        self._note(k, stats[k])
                        if stream and stream.speed.last[k]:
                            # La entrada terminó de leerse antes que la petición.
                            self.last[k] = stream.speed.last[k]
                    elif stats.get(k + "_tokens"):
                        self.skipped[k][0] += stats[k + "_tokens"]
                        self.skipped[k][1] += stats[k + "_ms"]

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
                self.streams.clear()
                self.closed = None
                self.owned = False
                self.last_byte = 0.0
                self.source = None
                self.samples.clear()
                self.history.clear()
                self.requests.clear()
                self.base = None
                self.skipped = {k: [0, 0.0] for k in KINDS}
                self.peak = dict.fromkeys(KINDS)
                self.last = dict.fromkeys(KINDS)

    def _note(self, kind, value, peak=True):
        self.last[kind] = (value, time.monotonic())
        if peak:
            self.peak[kind] = max(self.peak[kind] or 0.0, value)

    def _live(self):
        """Suma de las lecturas vivas de Custodia, la fase en curso y si Decode cubre ya un segundo."""
        rows = [(s.speed, s.speed.read()) for s in self.streams]
        for s, r in rows:
            for k in KINDS:
                # Una lectura de la entrada puede empezar y terminar entre dos muestras.
                if s.last[k] and not r["fresh"][k] and (not self.last[k] or s.last[k][1] > self.last[k][1]):
                    self.last[k] = s.last[k]
        out = {}
        for k in KINDS:
            values = [r[k] for _, r in rows if r["fresh"][k]]
            out[k] = sum(values) if values else None
        phases = {r["phase"] for _, r in rows}
        solid = all(s.solid for s, r in rows if r["fresh"]["decode"])
        return out, next((k for k in reversed(KINDS) if k in phases), None), solid

    def sample(self):
        with self.mu:
            port, period = self.port, self.period
        if not port:
            return
        row = scrape(port)
        with self.mu:
            if period != self.period:
                return
            now = time.monotonic()
            live, _, solid = self._live()
            for k in KINDS:
                if live[k] is not None:
                    # El arranque de una ventana es ruidoso: no cuenta como pico.
                    self._note(k, live[k], k == "decode" and solid)
            self.source = "metrics" if row else None
            if row:
                row["t"] = now
                if not self.base or any(row[k] < self.samples[-1][k] for k in COUNTERS):
                    self.base = dict(row)
                    self.samples.clear()
                    self.history.clear()
                    self.peak = dict.fromkeys(KINDS)
                    self.skipped = {k: [0, 0.0] for k in KINDS}
                if self.streams or self.owned:
                    # Este tramo pertenece a peticiones que ya se miden en la pasarela.
                    self.samples.clear()
                    self.owned = bool(self.streams) or now - self.closed <= SETTLE
                self.samples.append(row)
                for k, value in self._counters().items():
                    if value is not None:
                        live[k] = value
                        self._note(k, value)
            if row or self.streams or self.requests or self.history:
                self.history.append((time.time(), *(None if live[k] is None else round(live[k], 1) for k in KINDS)))

    def _counters(self):
        """Velocidad de lo que se movió el contador desde la muestra anterior, si es representativa."""
        out = dict.fromkeys(KINDS)
        if len(self.samples) < 2:
            return out
        last = self.samples[-1]
        for k, tok, sec in (("prefill", "prompt", "prompt_s"), ("decode", "decode", "decode_s")):
            if last[tok] == self.samples[-2][tok]:
                continue
            first = next(s for s in self.samples if last["t"] - s["t"] <= SETTLE)
            first = self.samples[-2] if first is last else first
            out[k] = rate(k, last[tok] - first[tok], (last[sec] - first[sec]) * 1000)
            if out[k] is not None:
                last.setdefault("moved", {})[k] = True
        return out

    def snapshot(self):
        with self.mu:
            now = time.monotonic()
            live, phase, _ = self._live()
            data = dict(
                target=f"{self.port} {self.model}",
                source=self.source,
                flight=self.flight,
                streaming=now - self.last_byte < 3,
                phase=phase,
            )
            fresh = {k: live[k] is not None for k in KINDS}
            if not self.streams:
                # Actividad de otra aplicación: el contador se movió hace un momento.
                # Sin sesiones se muestrea cada tres segundos: la última muestra vale hasta la siguiente.
                last = self.samples[-1] if self.samples else None
                for k in KINDS:
                    fresh[k] = any(now - s["t"] <= SETTLE * (1 + (s is last)) and s.get("moved", {}).get(k) for s in self.samples)
            measured = any(self.last.values()) or any(v is not None for v in live.values())
            if measured or self.source:
                past = {k: self.last[k] or (None, None) for k in KINDS}
                data.update(
                    now={k: past[k][0] if live[k] is None else live[k] for k in KINDS},
                    fresh=fresh,
                    age={k: 0.0 if live[k] is not None else None if past[k][1] is None
                         else round(max(0.0, now - past[k][1]), 1) for k in KINDS},
                )
            if self.requests:
                data["request_count"] = len(self.requests)
            if self.source == "metrics":
                last, base = self.samples[-1], self.base
                avg = {}
                for k, tok, sec in (("prefill", "prompt", "prompt_s"), ("decode", "decode", "decode_s")):
                    tokens, ms = self.skipped[k]
                    avg[k] = rate(k, last[tok] - base[tok] - tokens, (last[sec] - base[sec]) * 1000 - ms)
                data.update(
                    elapsed_s=round(last["t"] - base["t"], 1),
                    busy=last.get("busy") if valid_metric(last.get("busy")) else None,
                    avg=avg,
                    peak=dict(self.peak),
                    tokens=dict(input=round(last["prompt"] - base["prompt"]), output=round(last["decode"] - base["decode"])),
                    busy_s=dict(
                        prefill=round(last["prompt_s"] - base["prompt_s"], 1),
                        decode=round(last["decode_s"] - base["decode_s"], 1),
                    ),
                )
            else:
                if measured:
                    data.update(
                        source="requests",
                        recent=any(x is not None and x <= 5 for x in data["age"].values()),
                        avg={k: self._average(k) for k in KINDS},
                        peak=dict(self.peak),
                    )
                if self.requests:
                    data["tokens"] = {}
                    for key, field in (("input", "prompt"), ("output", "completion")):
                        counts = [r[field] for r in self.requests if valid_metric(r.get(field))]
                        data["tokens"][key] = sum(counts) if counts else None
            data["history"] = list(self.history)[-120:]
            return data

    def _average(self, kind):
        rows = [r for r in self.requests if valid_metric(r.get(kind))]
        timed = [r for r in rows if r.get(kind + "_ms")]
        if timed:
            return sum(r[kind + "_tokens"] for r in timed) / sum(r[kind + "_ms"] for r in timed) * 1000
        return sum(r[kind] for r in rows) / len(rows) if rows else None


class Stream:
    """Analiza al vuelo la respuesta SSE de chat/completions: primer token, uso y tiempos."""

    def __init__(self, meter, observe=None, period=None, reasoning=None, *, measure=False, progress=None, writing=None):
        self.meter = meter
        self.period = meter.period if meter and period is None else period
        self.observe = observe
        self.progress = progress
        self.writing = writing
        self.speed = Speed()
        self.speed.begin()
        self.reasoning = reasoning
        self.start = time.monotonic()
        self.first = self.latest = None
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
            if useful_delta(event):
                self.latest = time.monotonic()
                if self.first is None:
                    self.first = self.latest
                    self.speed.generating()
                    if self.writing:
                        self.writing()
            self.usage = event.get("usage") or self.usage
            if event.get("prompt_progress"):
                # llama.cpp repite aquí los tiempos de una lectura sin terminar.
                self.speed.progress(event["prompt_progress"])
                if self.progress:
                    self.progress(event["prompt_progress"])
                continue
            timings = event.get("timings")
            if isinstance(timings, dict) and timings:
                self.timings = timings
                self.speed.observe(timings)
                if self.observe:
                    self.observe(timings)
        return bool(self.reasoning and self.event_complete and not self.buf and self.reasoning.check())

    def measure_fragments(self, block):
        # La medición de productividad admite eventos partidos en varias líneas y limita su memoria.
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
        measured = dict(prefill=_sample(t, "prompt"), decode=_sample(t, "predicted"))
        if all(tokens is None and value is None for tokens, _, value in measured.values()) and self.first:
            if prompt is not None:
                measured["prefill"] = prompt - cached, (self.first - self.start) * 1000, None
            if completion:
                # El primer token marca el comienzo del intervalo.
                measured["decode"] = completion - 1, (self.latest - self.first) * 1000, None
        for kind, (tokens, ms, value) in measured.items():
            out[kind] = value if tokens is None else rate(kind, tokens, ms)
            if tokens is not None and ms is not None:
                out[kind + "_tokens"], out[kind + "_ms"] = tokens, ms
        return out
