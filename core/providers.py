"""Descubrimiento de modelos locales sin modificar la configuración de ningún agente.

Fuentes, en orden: el perfil de OpenCode, los proveedores locales de Codex y los puertos
habituales de NInfer, llama.cpp, Ollama, LM Studio y vLLM. Los límites de contexto se toman
del propio servidor cuando los anuncia, de modo que un cambio en el servidor se refleja solo.
"""

import http.client
import json
import re
import time
import tomllib
from pathlib import Path
from urllib.parse import urlparse

HOME = Path.home()
OPENCODE = HOME / ".config/opencode/opencode.json"
CODEX = HOME / ".codex/config.toml"
PORTS = {18080: "NInfer", 8080: "llama.cpp", 11434: "Ollama", 1234: "LM Studio", 8000: "vLLM"}
LOCAL = re.compile(r"https?://(127\.0\.0\.1|localhost|\[::1\]):([0-9]{2,5})(/v1)?/?$")
EFFORTS = ("off", "none", "minimal", "low", "medium", "high", "xhigh")


def reasoning_levels(spec):
    """Del perfil solo se importan niveles conocidos, nunca cuerpos ni cabeceras."""
    variants = spec.get("variants")
    if isinstance(variants, dict):
        variants = variants.values()
    elif not isinstance(variants, list):
        return []
    values = [
        v["body"].get("reasoning_effort")
        for v in variants if isinstance(v, dict) and isinstance(v.get("body"), dict)
    ]
    return [level for level in EFFORTS if level in values]


def local_url(url):
    """http://127.0.0.1:puerto/v1 si la URL apunta a este equipo; None en otro caso."""
    m = LOCAL.match(str(url or "").strip())
    if not m or not 1 <= int(m[2]) <= 65535:
        return None
    return f"http://127.0.0.1:{int(m[2])}/v1"


def fetch(port, path, timeout=0.8, limit=2 * 1024 * 1024):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        conn.request("GET", path)
        r = conn.getresponse()
        if r.status != 200:
            return None
        return r.read(limit)
    except (OSError, http.client.HTTPException):
        return None
    finally:
        conn.close()


def models(endpoint, timeout=0.8):
    """Modelos anunciados por un servidor compatible con OpenAI, con su contexto si lo publica."""
    port = urlparse(endpoint).port
    raw = fetch(port, "/v1/models", timeout)
    if raw is None:
        return None
    try:
        rows = json.loads(raw).get("data") or []
    except (ValueError, AttributeError):
        return None
    out = []
    for m in rows:
        if not isinstance(m, dict) or not isinstance(m.get("id"), str):
            continue
        meta = m.get("meta") if isinstance(m.get("meta"), dict) else {}
        ctx = next(
            (
                int(v)
                for v in (
                    m.get("context_length"),
                    m.get("context_window"),
                    m.get("max_model_len"),
                    m.get("max_context_length"),
                    meta.get("n_ctx"),
                )
                if isinstance(v, (int, float)) and v > 0
            ),
            None,
        )
        arch = m.get("architecture") if isinstance(m.get("architecture"), dict) else {}
        vision = "image" in (arch.get("input_modalities") or []) or bool((m.get("modalities") or {}).get("vision"))
        out.append(dict(id=m["id"], context=ctx, vision=vision))
    return out


def _opencode():
    try:
        data = json.loads(OPENCODE.read_text())
    except (OSError, ValueError):
        return []
    if not isinstance(data, dict):
        return []
    found = []
    providers = data.get("providers") or data.get("provider") or {}
    default = data.get("model")
    for name, p in providers.items() if isinstance(providers, dict) else []:
        if not isinstance(p, dict):
            continue
        opts = p.get("settings") or p.get("options") or {}
        url = local_url(opts.get("baseURL") if isinstance(opts, dict) else None)
        if not url or not isinstance(p.get("models"), dict):
            continue
        for mid, spec in p["models"].items():
            spec = spec if isinstance(spec, dict) else {}
            limit = spec["limit"] if isinstance(spec.get("limit"), dict) else {}
            caps = spec["capabilities"] if isinstance(spec.get("capabilities"), dict) else {}
            found.append(
                dict(
                    source="OpenCode",
                    model=f"{name}/{mid}",
                    endpoint=url,
                    window=limit.get("context"),
                    output=limit.get("output"),
                    reasoning_levels=reasoning_levels(spec),
                    vision="image" in (caps.get("input") or []),
                    default=default == f"{name}/{mid}",
                )
            )
    return found


def profile_levels(model, endpoint):
    """Usa el mismo perfil solo cuando coinciden el modelo y el servidor local."""
    for item in _opencode():
        if item["model"] == model and item["endpoint"] == endpoint:
            return item["reasoning_levels"]
    return []


def _codex():
    try:
        data = tomllib.loads(CODEX.read_text())
    except (OSError, ValueError):
        return []
    found = []
    for name, p in (data.get("model_providers") or {}).items():
        url = local_url(p.get("base_url")) if isinstance(p, dict) else None
        if url:
            found.append(dict(source="Codex", provider=name, endpoint=url))
    return found


def discover(probe=True):
    """Candidatos de modelo local. Nunca escribe en los perfiles leídos."""
    seen, out = set(), []
    for c in _opencode():
        key = (c["endpoint"], c["model"].split("/", 1)[1])
        seen.add(key)
        out.append(c)
    endpoints = {c["endpoint"]: c for c in out}
    for c in _codex():
        endpoints.setdefault(c["endpoint"], dict(source="Codex", provider=c["provider"]))
    if probe:
        for port, label in PORTS.items():
            endpoints.setdefault(f"http://127.0.0.1:{port}/v1", dict(source="Puerto habitual", provider=label))
    for url, info in endpoints.items():
        listed = models(url, 0.5) if probe else None
        for m in listed or []:
            if (url, m["id"]) in seen:
                for c in out:
                    if c["endpoint"] == url and c["model"].split("/", 1)[1] == m["id"]:
                        c["server_window"] = m["context"]
                        c["online"] = True
                continue
            seen.add((url, m["id"]))
            owner = re.sub(r"[^a-z0-9._-]+", "-", (info.get("provider") or PORTS.get(urlparse(url).port) or "local").lower())
            out.append(
                dict(
                    source=info.get("source", "Servidor"),
                    model=f"{owner.strip('-') or 'local'}/{m['id']}",
                    endpoint=url,
                    window=m["context"],
                    server_window=m["context"],
                    vision=m["vision"],
                    online=True,
                    default=False,
                )
            )
    return out


class Watcher:
    """Vigila el perfil de OpenCode y relee los límites del servidor cada cierto tiempo."""

    def __init__(self, every=60):
        self.every = every
        self.stamp = None
        self.next = 0

    def changed(self):
        try:
            stamp = OPENCODE.stat().st_mtime_ns
        except OSError:
            stamp = None
        due = time.monotonic() >= self.next
        if stamp != self.stamp or due:
            first = self.stamp is None and self.next == 0
            moved = stamp != self.stamp
            self.stamp = stamp
            self.next = time.monotonic() + self.every
            return first or moved or due
        return False
