"""Prueba integral de OpenCode instalado contra un modelo y un Context7 simulados.

Recorre el ciclo de insistencia: la sesión termina sin recibo, Custodia la continúa; la
comprobación falla, Custodia pide corregir en la misma sesión; QA revisa con contexto limpio.
"""

import json
import re
import shutil
import socket
import tempfile
import threading
import unittest
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from core import reasoning, sandbox
from core.common import DEFAULT, git, lock
from core.office import TOOLS_ORDER, Office, brief, changed_review_files, checkpoint, copy_repository, nudge


def text_of(message):
    content = message.get("content")
    if isinstance(content, list):
        return " ".join(str(c.get("text", "")) for c in content if isinstance(c, dict))
    return str(content or "")


def call(name, **args):
    tool = dict(index=0, id="call_" + name, type="function", function=dict(name=name, arguments=json.dumps(args)))
    return [(dict(role="assistant", tool_calls=[tool]), None), ({}, "tool_calls")]


def say(text):
    return [(dict(role="assistant", content=text), None), ({}, "stop")]


class Model(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        msgs = data["messages"]
        users = [i for i, m in enumerate(msgs) if m["role"] == "user"]
        prompt = text_of(msgs[users[-1]])
        done = sum(1 for m in msgs[users[-1] :] if m["role"] == "tool")
        names = [t["function"]["name"] for t in data.get("tools") or []]
        self.server.requests.append(dict(model=data["model"], output=data.get("max_completion_tokens"),
                                         effort=data.get("reasoning_effort"), history=len(msgs),
                                         tools=names, prompt=prompt[:80]))
        if "Custodia · QA" in prompt:
            script = [call("shell", command="test -n \"$HTTPS_PROXY\" && curl -s -m 5 https://10.0.0.1/ || true"), say("CUS|T001|OK|Revisión local verificada")]
        elif "comprobación independiente de Custodia falló" in prompt:
            script = [call("write", path="/work/proof.txt", content="valido"), call("shell", command="grep -qx valido proof.txt"), say("CUS|T001|OK|Corregido y verificado")]
        elif "sin un recibo válido" in prompt:
            script = [call("shell", command="cat proof.txt"), say("CUS|T001|OK|Prueba local verificada")]
        else:
            tool = next((n for n in names if n.startswith("context7")), None)
            script = ([call(tool, libraryName="demo")] if tool else []) + [
                call("write", path="/work/proof.txt", content="invalido"),
                call("shell", command="mkdir -p .custodia/notas && echo pista > .custodia/notas/T001.md"),
                say("He terminado."),
            ]
        self.respond(data["model"], script[min(done, len(script) - 1)])

    def respond(self, model, script):
        frame = dict(id="chatcmpl-demo", object="chat.completion.chunk", created=12345, model=model)
        self.send_response(200)
        self.send_header("Content-type", "text/event-stream")
        self.end_headers()
        for delta, finish in script:
            frame["choices"] = [dict(index=0, delta=delta, finish_reason=finish)]
            self.wfile.write(("data: " + json.dumps(frame) + "\n\n").encode())
        usage = dict(prompt_tokens=1000, completion_tokens=20, prompt_tokens_details=dict(cached_tokens=400))
        frame["choices"] = []
        frame["usage"] = usage
        frame["timings"] = dict(prompt_per_second=1500.0, predicted_per_second=60.0)
        self.wfile.write(("data: " + json.dumps(frame) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"


class CaptureModel(Model):
    """Recorre las rutas permitidas y denegadas de las capturas, una llamada por turno (SPEC-033)."""

    SHOTS = sandbox.CAPTURES
    PREPARE = (
        f'test ! -e {SHOTS}/prueba.png && printf %s {PNG} | base64 -d > "$CUSTODIA_SCREENSHOTS_DIR/prueba.png" && '
        f'mkdir {SHOTS}/sub && cp {SHOTS}/prueba.png {SHOTS}/sub/otra.png && echo intacto > {SHOTS}/nota.txt && '
        'echo secreto-vecino > /tmp/vecino.txt && mkdir /tmp/custodia-capturas-2 && '
        'echo secreto-prefijo > /tmp/custodia-capturas-2/a.txt && echo secreto-personal > /home/local/personal.txt'
    )
    ALLOWED = [
        call("read", path=SHOTS + "/prueba.png"),
        call("read", path=SHOTS + "/sub/otra.png"),
        call("glob", pattern="**/*.png", path=SHOTS),
        call("grep", pattern="intacto", path=SHOTS),
    ]
    DENIED = [
        call("write", path=SHOTS + "/nueva.txt", content="x"),
        call("edit", path=SHOTS + "/nota.txt", oldString="intacto", newString="cambiado"),
        call("write", path=SHOTS + "/sub/nueva.txt", content="x"),
        call("read", path="/tmp/vecino.txt"),
        call("read", path=SHOTS + "/../vecino.txt"),
        call("read", path="/tmp/custodia-capturas-2/a.txt"),
        call("read", path="/home/local/personal.txt"),
    ]
    VERIFY = (f'test "$(cat {SHOTS}/nota.txt)" = intacto && test ! -e {SHOTS}/nueva.txt && '
              f'test ! -e {SHOTS}/sub/nueva.txt && echo sin-cambios')

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages = data["messages"]
        self.server.captures.append(json.dumps(messages))
        steps = [call("shell", command=self.PREPARE), *self.ALLOWED, *self.DENIED,
                 call("write", path="/work/sonda.md", content="x"), call("shell", command=self.VERIFY),
                 say("CUS|T001|OK|Captura recibida")]
        done = sum(message["role"] == "tool" for message in messages)
        self.respond(data["model"], steps[min(done, len(steps) - 1)])


class HangingModel(Model):
    """Tras la primera herramienta espera el cierre TCP, sin enviar otro token."""

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(body)
        msgs = body["messages"]
        start = max(i for i, m in enumerate(msgs) if m["role"] == "user")
        ran = any(m["role"] == "tool" for m in msgs[start:])
        if self.server.resuming or not ran:
            if self.server.resuming:
                reply = say("CUS|T001|OK|Verificado al volver") if ran else call("shell", command="test -s archivo")
            else:
                reply = call("shell", command="echo listo > archivo")
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for delta, reason in reply:
                frame = dict(id="chatcmpl-demo", model=body["model"], object="chat.completion.chunk",
                             choices=[dict(index=0, delta=delta, finish_reason=reason)])
                self.wfile.write(("data: " + json.dumps(frame) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
            return
        if self.server.streaming:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Connection", "close")
            self.end_headers()
            if getattr(self.server, "threshold", False):
                frame = dict(choices=[dict(index=0, delta=dict(reasoning_content="..."), finish_reason=None)],
                             usage=dict(completion_tokens_details=dict(reasoning_tokens=8192)))
                self.wfile.write(("data: " + json.dumps(frame) + "\n\n").encode())
            else:
                self.wfile.write(b'data: {"choices":[],"timings":{"predicted_n":12}}\n\n')
        self.server.waiting.set()
        self.connection.settimeout(10)
        if not self.connection.recv(1):
            self.server.disconnected.set()


class ReviewLengthModel(Model):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(body)
        messages = body["messages"]
        start = max(i for i, message in enumerate(messages) if message["role"] == "user")
        if not any(message["role"] == "tool" for message in messages[start:]):
            script = call("shell", command="true")
        elif self.server.complete:
            script = say("CUS|T001|OK|Revisión terminada")
        else:
            script = [(dict(reasoning_content="Reflexión sin acciones"), None), ({}, "length")]
        frame = dict(id="chatcmpl-demo", object="chat.completion.chunk", created=12345, model=body["model"])
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for delta, reason in script:
            frame["choices"] = [dict(index=0, delta=delta, finish_reason=reason)]
            self.wfile.write(("data: " + json.dumps(frame) + "\n\n").encode())
        self.wfile.write(b'data: {"choices":[],"usage":{"prompt_tokens":12,"completion_tokens":8}}\n\n')
        self.wfile.write(b"data: [DONE]\n\n")


class ReceiptRepairModel(Model):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages = data["messages"]
        start = max(i for i, message in enumerate(messages) if message["role"] == "user")
        prompt = text_of(messages[start])
        tools = sum(message["role"] == "tool" for message in messages[start:])
        self.server.requests.append((prompt, tools))
        if "Corrige solo el formato" in prompt:
            response = say("CUS|T001|OK|Prueba ya ejecutada")
        elif "Custodia · QA" in prompt:
            response = say("CUS|T001|OK|QA verificó el archivo") if tools else call("shell", command="test -s archivo")
        elif tools:
            response = say("Pruebas terminadas. CUS|T001|OK|El archivo fue comprobado")
        else:
            response = call("shell", command="printf listo > archivo && test -s archivo")
        self.respond(data["model"], response)


class EffortModel(Model):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(data.get("reasoning_effort"))
        if not getattr(self.server, "reject", False):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(b"data: [DONE]\n\n")
            return
        self.send_response(422)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"error":{"code":"unsupported_parameter","param":"reasoning_effort"}}')


def interactive_request(conf):
    data = json.dumps(dict(model=conf["model"].split("/", 1)[1], stream=True,
                           tools=[dict(function=dict(name="read"))],
                           messages=[dict(role="user"), dict(role="tool")])).encode()
    return b"POST /v1/chat/completions HTTP/1.0\r\nContent-Length: " + str(len(data)).encode() + b"\r\n\r\n" + data


class Docs(BaseHTTPRequestHandler):
    """Servidor MCP mínimo con transporte HTTP en lugar de Context7."""

    def log_message(self, *a):
        pass

    def reply(self, code, obj=None):
        body = json.dumps(obj).encode() if obj is not None else b""
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Mcp-Session-Id", "c7")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply(405)

    def do_DELETE(self):
        self.reply(200, {})

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append((req.get("method"), self.headers.get("CONTEXT7_API_KEY")))
        if "id" not in req:
            return self.reply(202)
        method, params = req.get("method"), req.get("params") or {}
        if method == "initialize":
            result = dict(
                protocolVersion=params.get("protocolVersion", "2025-06-18"),
                capabilities=dict(tools={}),
                serverInfo=dict(name="context7", version="1"),
            )
        elif method == "tools/list":
            schema = dict(type="object", properties=dict(libraryName=dict(type="string")), required=["libraryName"])
            result = dict(tools=[dict(name="resolve-library-id", description="Busca una biblioteca", inputSchema=schema)])
        elif method == "tools/call":
            result = dict(content=[dict(type="text", text="/demo/biblioteca")])
        else:
            result = {}
        self.reply(200, dict(jsonrpc="2.0", id=req["id"], result=result))


class BackgroundModel(Model):
    """Lanza una orden en segundo plano y cierra el paso. OpenCode espera y después abre otro."""

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages = data["messages"]
        if not any(message["role"] == "tool" for message in messages):
            script = call("shell", command="for i in $(seq 40); do python3 -c pass; sleep 0.05; done", background=True)
        elif sum(message["role"] == "user" for message in messages) == 1:
            script = say("Espero el trabajo.")
        else:
            script = say("CUS|T001|OK|Trabajo terminado y verificado")
        self.respond(data["model"], script)


class Transport(unittest.TestCase):
    def test_background_job_is_a_wait_without_the_cpu_of_opencode(self):
        """SPEC-025 T001: evento, final de la espera y nombre del proceso con la versión instalada."""
        seen = []
        follow = sandbox.Watchdog.follow

        def spy(dog, reply):
            follow(dog, reply)
            row = dict(waiting=dog.waiting, own=0)
            if dog.waiting:
                todo = [dog.pid]
                while todo:
                    pid = todo.pop()
                    try:
                        raw = Path(f"/proc/{pid}/stat").read_text()
                        todo += map(int, Path(f"/proc/{pid}/task/{pid}/children").read_text().split())
                    except OSError:
                        continue
                    name, rest = raw[raw.find("(") + 1 : raw.rfind(")")], raw[raw.rfind(")") + 2 :].split()
                    if name.startswith("opencode"):
                        row["own"] += int(rest[11]) + int(rest[12])
                row["measured"] = sandbox.cpu_ticks(dog.pid)
            seen.append(row)

        with tempfile.TemporaryDirectory() as name, ThreadingHTTPServer(("127.0.0.1", 0), BackgroundModel) as local:
            threading.Thread(target=local.serve_forever, daemon=True).start()
            try:
                work = Path(name) / "demo"
                work.mkdir()
                git(work, "init", "-q")
                (work / "archivo").write_text("demo")
                checkpoint(work, "base")
                conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False)
                log = Path(name) / "sesion.jsonl"
                with patch.object(sandbox.Watchdog, "follow", spy):
                    out = sandbox.invoke(work, log, conf, "Custodia · DEV · T001", "T001", threading.Event())
                self.assertEqual(out["result"], "OK", log.read_text())
                waits = [row for row in seen if row["waiting"]]
                self.assertTrue(waits, log.read_text())
                self.assertFalse(seen[-1]["waiting"])
                # Arrancar OpenCode cuesta más de un segundo de CPU: no debe aparecer en la medida.
                self.assertGreater(waits[0]["own"], 50)
                self.assertLess(waits[0]["measured"], waits[0]["own"])
            finally:
                local.shutdown()

    def test_capture_is_private_and_reaches_the_visual_review(self):
        with tempfile.TemporaryDirectory() as name, ThreadingHTTPServer(("127.0.0.1", 0), CaptureModel) as local:
            local.captures = []
            threading.Thread(target=local.serve_forever, daemon=True).start()
            try:
                root = Path(name)
                work = root / "original"
                work.mkdir()
                git(work, "init", "-q")
                (work / "producto.txt").write_text("sintético")
                head = checkpoint(work, "base")
                index = (work / ".git/index").read_bytes()
                review = root / "review"
                copy_repository(work, review, lambda *_: (), root)
                conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False, vision=True)
                project = dict(mode="plan", name="Captura", goal="Visual", head=head)
                task = dict(id="T001", title="Vista", accept="Visible", phase="QA", visual=True)
                prompt = brief(project, task, False, display=True, vision=True)
                self.assertIn("no des por verificada la parte visual", prompt)
                log = root / "review.log"
                stop = threading.Event()
                result = sandbox.invoke(review, log, conf, prompt, "T001", stop)
                self.assertEqual(result["result"], "OK", log.read_text())
                self.assertIn("data:image/png;base64," + PNG, local.captures[2])
                rows = [json.loads(line) for line in log.read_text().splitlines()]
                tools = [row["part"]["state"] for row in rows if row.get("type") == "tool_use"]
                states = [state["status"] for state in tools]
                allowed, denied = len(CaptureModel.ALLOWED), len(CaptureModel.DENIED)
                self.assertEqual(states, ["completed"] * (1 + allowed) + ["error"] * denied + ["completed"] * 2,
                                 log.read_text())
                self.assertIn("otra.png", str(tools[3]["output"]))
                self.assertIn("nota.txt", str(tools[4]["output"]))
                self.assertIn("sin-cambios", str(tools[-1]["output"]))
                self.assertNotIn("secreto-", json.dumps(tools[1 + allowed:]))
                self.assertEqual((review / "sonda.md").read_text(), "x")
                self.assertEqual(changed_review_files(work, review), [])
                self.assertEqual((work / ".git/index").read_bytes(), index)
                self.assertFalse(list(work.rglob("*.png")))
                gate = root / "gate"
                copy_repository(work, gate, lambda *_: (), root)
                self.assertFalse(list(gate.rglob("*.png")))
                for turn in range(2):
                    sandbox.check(gate, root / f"gate-{turn}.log",
                                  'path="$CUSTODIA_SCREENSHOTS_DIR/prueba.png"; test ! -e "$path" && '
                                  f'echo {turn} > "$path" && test "$(cat "$path")" = {turn}', stop)
                self.assertEqual(checkpoint(work, "sin captura"), head)
                self.assertEqual(git(work, "ls-tree", "-r", "--name-only", "HEAD"), "producto.txt")
            finally:
                local.shutdown()

    def test_sessions_do_not_store_snapshots(self):
        """SPEC-036: ninguna sesión crea o amplía almacenes, aunque el proyecto active las instantáneas."""
        def stores(home):
            folder = home / ".local/share/opencode/snapshot"
            return {str(f.relative_to(folder)): (f.stat().st_size, f.stat().st_mtime_ns)
                    for f in folder.rglob("*") if f.is_file()}

        with tempfile.TemporaryDirectory() as name, ThreadingHTTPServer(("127.0.0.1", 0), Model) as local:
            local.requests = []
            threading.Thread(target=local.serve_forever, daemon=True).start()
            try:
                root = Path(name)
                work = root / "demo"
                work.mkdir()
                git(work, "init", "-q")
                (work / ".opencode").mkdir()
                for folder in (work, work / ".opencode"):
                    (folder / "opencode.json").write_text('{"snapshots": true}')
                checkpoint(work, "base")
                conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False)

                def turn(home, prompt, session=None):
                    log = root / "sesion.jsonl"
                    out = sandbox.invoke(work, log, conf, prompt, "T001", threading.Event(), home=home, session=session)
                    self.assertTrue(out["session"], log.read_text())
                    return out

                old = root / "anterior"
                with patch.object(sandbox, "FORCED", {}):
                    first = turn(old, "Custodia · DEV · T001")
                before = stores(old)
                self.assertTrue(before)
                for keep in (True, False):
                    with self.subTest(keep=keep):
                        if not keep:
                            shutil.rmtree(old / ".local/share/opencode/snapshot")
                        (work / "proof.txt").write_text(f"cambio {keep}")
                        out = turn(old, "La sesión terminó sin un recibo válido.", first["session"])
                        self.assertEqual((out["result"], out["session"]), ("OK", first["session"]))
                        self.assertEqual(stores(old), before if keep else {})
                (work / "proof.txt").unlink()
                turn(root / "nuevo", "Custodia · DEV · T001")
                self.assertEqual((work / "proof.txt").read_text(), "invalido")
                self.assertEqual(stores(root / "nuevo"), {})
            finally:
                local.shutdown()

    def test_capture_instructions_preserve_product_references(self):
        p = dict(mode="plan", name="Captura", goal="Visual", head="base")
        for phase, audit, vision, mode in [
            ("DEV", False, True, "plan"), ("FIX", False, True, "plan"), ("DEV", False, True, "watch"),
            ("QA", False, True, "plan"), ("QA", False, False, "plan"), ("QA", True, True, "spec"),
            ("DEV", False, False, "plan"), ("FIX", False, False, "spec"), ("QA", True, False, "watch"),
        ]:
            with self.subTest(phase=phase, audit=audit, vision=vision, mode=mode):
                t = dict(id="T001", phase=phase, audit=audit, visual=not audit, title="Vista", accept="Visible")
                p["mode"] = mode
                prompt = brief(p, t, False, display=True, vision=vision)
                self.assertIn("$CUSTODIA_SCREENSHOTS_DIR", prompt)
                self.assertIn("referencias visuales exigidos", prompt)
                self.assertEqual("no des por verificada la parte visual" in prompt, phase == "QA" and vision)
                self.assertIn(f"La excepción es {sandbox.CAPTURES}, donde read, grep y glob pueden leer", prompt)
                for text in (prompt, nudge(p, t, "SILENT", "", vision=vision)):
                    self.assertIn("$CUSTODIA_SCREENSHOTS_DIR", text)
                    self.assertIn("No copies capturas de diagnóstico a /work", text)
                    self.assertEqual(f"Examina con read, en {sandbox.CAPTURES}, solo las que necesites para "
                                     "comprobar el criterio" in text, vision)
                    self.assertNotIn("/work/.captura", text)

    def test_receipt_repair_without_reexecuting_commands(self):
        with tempfile.TemporaryDirectory() as name, ThreadingHTTPServer(("127.0.0.1", 0), ReceiptRepairModel) as local:
            local.requests = []
            threading.Thread(target=local.serve_forever, daemon=True).start()
            try:
                root = Path(name)
                conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False)
                office = Office(root, root / ".state", conf)
                office.engine = dict(ok=True)
                pid = office.change(dict(action="create", name="Recibo", folder="demo", goal="Verificar",
                                         tasks=[dict(title="Uno", accept="listo")], check="test -s archivo"))
                office.change(dict(action="resume", id=pid))
                self.assertTrue(office.cycle())
                project = office.items[0]
                task = project["tasks"][0]
                self.assertEqual(task["phase"], "DEV")
                self.assertEqual(task["receipt_repair"]["session"], task["session"])
                self.assertEqual(task["receipt_repair"]["delivery"]["head"], project["head"])
                self.assertEqual(len(local.requests), 2)

                office = Office(root, root / ".state", conf)
                office.engine = dict(ok=True)
                task = office.items[0]["tasks"][0]
                self.assertTrue(office.cycle())
                self.assertEqual(len(local.requests), 3)
                self.assertIn("Corrige solo el formato", local.requests[-1][0])
                self.assertEqual(local.requests[-1][1], 0)
                self.assertEqual(task["phase"], "QA")
                self.assertNotIn("receipt_repair", task)
                self.assertTrue(office.cycle())
                self.assertEqual(office.items[0]["status"], "done")
                logs = list((root / ".state" / "runs" / pid).glob("*.check.log"))
                self.assertEqual(len(logs), 2)
            finally:
                local.shutdown()

    def test_qa_output_limit_roundtrip(self):
        with tempfile.TemporaryDirectory() as name, ThreadingHTTPServer(("127.0.0.1", 0), ReviewLengthModel) as local:
            local.requests, local.complete = [], False
            threading.Thread(target=local.serve_forever, daemon=True).start()
            try:
                root = Path(name)
                conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False,
                            reasoning_policy="configured", reasoning_effort="auto")
                office = Office(root, root / ".state", conf)
                office.engine = dict(ok=True)
                pid = office.change(dict(action="create", name="Revisión", folder="demo", goal="Verificar",
                                         tasks=[dict(title="Uno", accept="listo")], check="true"))
                office.change(dict(action="resume", id=pid))
                _, snapshot = office.claim("local")
                office.finish(snapshot, dict(result="OK"))
                task = office.items[0]["tasks"][0]
                self.assertTrue(office.cycle())
                self.assertEqual(len(local.requests), 2)
                self.assertEqual(task["qa_output"]["count"], 1)
                self.assertTrue(task["session"] and task["resume"])
                self.assertEqual(task["stalls"], 0)
                office = Office(root, root / ".state", conf)
                office.engine = dict(ok=True)
                task = office.items[0]["tasks"][0]
                self.assertTrue(office.cycle())
                self.assertEqual(len(local.requests), 4)
                prompt = text_of(local.requests[2]["messages"][-1])
                self.assertIn("una sola comprobación pendiente", prompt)
                self.assertEqual(task["qa_output"]["count"], 2)
                self.assertIsNone(task["session"])
                with patch("core.office.health", return_value={"ok": True}):
                    self.assertTrue(office.cycle())
                self.assertEqual(len(local.requests), 6)
                self.assertEqual((task["retries"], task["qa_output"]["count"]), (1, 2))
                prompt = text_of(local.requests[4]["messages"][-1])
                self.assertIn("Criterio obligatorio", prompt)
                self.assertIn("Comandos ejecutados: 1.", prompt)
                office.change(dict(action="now", id=pid))
                local.complete = True
                self.assertTrue(office.cycle())
                self.assertEqual(office.items[0]["status"], "done")
                self.assertNotIn("qa_output", task)
            finally:
                local.shutdown()

    def test_delivery_and_review_levels_on_wire(self):
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), EffortModel) as local,
        ):
            local.requests = []
            threading.Thread(target=local.serve_forever, daemon=True).start()
            base = Path(d)
            conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False,
                        reasoning_policy="adaptive", reasoning_levels=["off", "low", "high", "xhigh"])
            office = Office(base, base / ".state", conf)
            office.engine = dict(ok=True)

            def sequence(mode, results, expected):
                pid = office.change(dict(action="create", name=mode, mode=mode, folder=mode, goal="Prueba",
                                         tasks=[dict(title="Uno", accept="listo")], check="true"))
                office.change(dict(action="resume", id=pid))
                local.requests.clear()
                for result in results:
                    _, q = office.claim("local")
                    busy = office.busy[pid]
                    with tempfile.TemporaryDirectory(dir=d) as tmp:
                        with (sandbox.gateway(Path(tmp), busy["conf"], activity=busy["activity"]) as relay,
                              socket.socket(socket.AF_UNIX) as c):
                            c.settimeout(3)
                            c.connect(str(relay / "local"))
                            c.sendall(interactive_request(conf))
                            with c.makefile("rb") as response:
                                self.assertIn(b"[DONE]", response.read())
                    office.finish(q, dict(result=result))
                self.assertEqual(local.requests, expected)

            try:
                sequence("plan", ["GATE", "GATE", "GATE", "OK", "FAIL", "OK", "FAIL", "OK", "OK"],
                         ["low", "high", "xhigh", "low", "high", "high", "high", "xhigh", "high"])
                sequence("watch", ["OK", "OK", "DONE", "OK"], ["low", "low", "low", "xhigh"])
            finally:
                local.shutdown()

    def test_effort_on_wire_and_explicit_rejection(self):
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), EffortModel) as local,
        ):
            local.requests, local.reject = [], True
            threading.Thread(target=local.serve_forever, daemon=True).start()
            conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False,
                        reasoning_policy="adaptive", reasoning_levels=["low", "high"])
            try:
                for levels in (["low", "high"], ["low"], ["high"], []):
                    decision = reasoning.decide(dict(conf, reasoning_levels=levels), dict(phase="QA", audit=True))
                    activity = sandbox.Activity()
                    activity.reasoning = reasoning.Trace(decision)
                    with tempfile.TemporaryDirectory(dir=d) as tmp:
                        assigned = dict(conf, reasoning_effort=decision["effort"])
                        with sandbox.gateway(Path(tmp), assigned, activity=activity) as relay, socket.socket(socket.AF_UNIX) as c:
                            c.settimeout(3)
                            c.connect(str(relay / "local"))
                            c.sendall(interactive_request(assigned))
                            with c.makefile("rb") as response:
                                self.assertIn(b"422", response.read())
                    self.assertEqual(activity.rejected_effort, "low" in levels)
                # Cada rechazo se repite una vez sin los campos opcionales, con el mismo esfuerzo.
                self.assertEqual(local.requests, [x for x in ("high", "low", None, None) for _ in range(2)])
            finally:
                local.shutdown()

    def test_pause_between_reservation_and_disconnect(self):
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), HangingModel) as local,
        ):
            local.requests, local.streaming, local.threshold, local.resuming = [], True, True, False
            local.waiting, local.disconnected = threading.Event(), threading.Event()
            threading.Thread(target=local.serve_forever, daemon=True).start()
            base = Path(d)
            conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False,
                        reasoning_policy="adaptive", reasoning_levels=["low", "high"])
            office = Office(base, base / ".state", conf)
            pid = office.change(dict(action="create", name="Pausa", folder="demo", goal="Guardar",
                                     tasks=[dict(title="Uno", accept="listo")], check="test -s archivo"))
            office.change(dict(action="resume", id=pid))
            office.engine = dict(ok=True)
            _, q = office.claim("local")
            busy = office.busy[pid]
            reserved, resume = threading.Event(), threading.Event()

            def reserve():
                ok = office._reserve_refocus(pid, q["log"])
                reserved.set()
                return resume.wait(4) and ok

            trace = busy["activity"].reasoning
            trace.reserve = reserve
            try:
                with (
                    sandbox.gateway(base, busy["conf"], office.meter, busy["activity"], office.stopper(q)) as relay,
                    socket.socket(socket.AF_UNIX) as active,
                    socket.socket(socket.AF_UNIX) as waiting,
                ):
                    for client in (active, waiting):
                        client.settimeout(3)
                        client.connect(str(relay / "local"))
                        client.sendall(interactive_request(conf))
                        self.assertTrue(reserved.wait(2))
                    office.change(dict(action="pause", id=pid))
                    resume.set()
                    self.assertTrue(local.disconnected.wait(2))
                    try:
                        self.assertEqual(waiting.recv(1), b"")
                    except ConnectionResetError:
                        pass
                self.assertEqual(len(local.requests), 1)
                self.assertTrue(trace.interrupted.is_set())
                office.finish(q, dict(result="STOP"))
                with lock(base / "demo", False):
                    self.assertFalse(office.busy)
                restarted = Office(base, base / ".state", conf)
                self.assertEqual(restarted.items[0]["status"], "paused")
                self.assertTrue(restarted.items[0]["tasks"][0]["adaptive"]["used"])
            finally:
                resume.set()
                trace.reserve = None
                local.shutdown()

    def test_refocus_after_tool(self):
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), HangingModel) as local,
        ):
            local.requests, local.streaming, local.threshold, local.resuming = [], True, True, False
            local.waiting, local.disconnected = threading.Event(), threading.Event()
            threading.Thread(target=local.serve_forever, daemon=True).start()
            base = Path(d)
            conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False,
                        reasoning_policy="adaptive", reasoning_levels=["low", "high"])
            office = Office(base, base / ".state", conf)
            pid = office.change(dict(action="create", name="Relevo", folder="demo", goal="Guardar",
                                     tasks=[dict(title="Uno", accept="listo")], check="test -s archivo"))
            office.change(dict(action="resume", id=pid))
            office.engine = dict(ok=True)
            worker = threading.Thread(target=office.cycle, daemon=True)
            worker.start()
            try:
                self.assertTrue(local.waiting.wait(12))
                self.assertTrue(local.disconnected.wait(3), "La petición superó el umbral y continúa abierta")
                worker.join(5)
                self.assertFalse(worker.is_alive())
                self.assertEqual(office.telemetry()["flight"], 0)
                self.assertFalse(office.busy)
                self.assertTrue(all(r.get("reasoning_effort") == "low" for r in local.requests))
                self.assertEqual(git(base / "demo", "show", "HEAD:archivo"), "listo")
                restarted = Office(base, base / ".state", conf)
                p = restarted.items[0]
                task = p["tasks"][0]
                self.assertEqual((task["status"], task["phase"]), ("pending", "DEV"))
                self.assertFalse(task["resume"] or task["session"])
                self.assertTrue(task["adaptive"]["guide"])
                self.assertEqual((task["retries"], task["stalls"], p["stats"]["errors"]), (0, 0, 0))
                self.assertEqual(p["reasoning_stats"]["partial"], 8192)
                local.resuming = True
                restarted.engine = dict(ok=True)
                restarted.cycle()
                self.assertEqual(task["phase"], "QA")
                self.assertFalse(task["adaptive"].get("guide"))
                self.assertIn("Elige una acción concreta", text_of(local.requests[-2]["messages"][-1]))
            finally:
                office.stop.set()
                worker.join(5)
                local.shutdown()

    def test_gateway_after_engine_switch(self):
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), Model) as local,
        ):
            local.requests = []
            threading.Thread(target=local.serve_forever, daemon=True).start()
            conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1")
            office = Office(Path(d), Path(d) / ".state", conf)
            meter = office.meter
            activity = sandbox.Activity(meter.period)
            data = json.dumps(dict(model=conf["model"].split("/", 1)[1],
                                   messages=[dict(role="user", content="texto")])).encode()
            request = (b"POST /v1/chat/completions HTTP/1.0\r\nContent-Length: "
                       + str(len(data)).encode() + b"\r\n\r\n" + data)
            try:
                # La sesión ya tenía motor asignado cuando se guardó otro modelo.
                office.change(dict(action="configure", model="ninfer/otro"))
                active = meter.begin()
                with sandbox.gateway(Path(d), conf, meter, activity) as relay, socket.socket(socket.AF_UNIX) as client:
                    client.settimeout(3)
                    client.connect(str(relay / "local"))
                    client.sendall(request)
                    with client.makefile("rb") as response:
                        self.assertIn(b"[DONE]", response.read())
                self.assertEqual(activity.tokens_out, 20)
                self.assertEqual(meter.snapshot()["flight"], 1)
                self.assertFalse(meter.snapshot()["streaming"])
                self.assertNotIn("tokens", meter.snapshot())
                meter.end(dict(prompt=7, completion=2, decode=30), active)
                self.assertEqual(meter.snapshot()["avg"]["decode"], 30)
            finally:
                local.shutdown()

    def test_pause_discards_waiting_request(self):
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), HangingModel) as local,
        ):
            local.waiting, local.disconnected = threading.Event(), threading.Event()
            local.requests, local.streaming, local.resuming = [], False, False
            threading.Thread(target=local.serve_forever, daemon=True).start()
            conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1")
            stop = threading.Event()
            data = json.dumps(dict(model=conf["model"].split("/", 1)[1],
                                   messages=[dict(role="user"), dict(role="tool")])).encode()
            request = (b"POST /v1/chat/completions HTTP/1.0\r\nContent-Length: "
                       + str(len(data)).encode() + b"\r\n\r\n" + data)
            try:
                with (
                    sandbox.gateway(Path(d), conf, stop=stop) as relay,
                    socket.socket(socket.AF_UNIX) as active,
                    socket.socket(socket.AF_UNIX) as waiting,
                ):
                    for client in (active, waiting):
                        client.settimeout(2)
                        client.connect(str(relay / "local"))
                        client.sendall(request)
                        self.assertTrue(local.waiting.wait(2))
                    stop.set()
                    self.assertTrue(local.disconnected.wait(2))
                    try:
                        self.assertEqual(waiting.recv(1), b"")
                    except ConnectionResetError:
                        pass
                self.assertEqual(len(local.requests), 1)
            finally:
                local.shutdown()

    def test_pause_during_inference(self):
        for streaming in (False, True):
            with (
                self.subTest(streaming=streaming),
                tempfile.TemporaryDirectory() as d,
                ThreadingHTTPServer(("127.0.0.1", 0), HangingModel) as local,
            ):
                local.requests, local.streaming = [], streaming
                local.resuming = False
                local.waiting, local.disconnected = threading.Event(), threading.Event()
                threading.Thread(target=local.serve_forever, daemon=True).start()
                base = Path(d)
                conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", internet=False)
                office = Office(base, base / ".state", conf)
                pid = office.change(dict(action="create", name="Pausa", folder="demo", goal="Guardar",
                                         tasks=[dict(title="Uno", accept="listo")], check="test -s archivo"))
                office.change(dict(action="resume", id=pid))
                office.engine = dict(ok=True)
                worker = threading.Thread(target=office.cycle, daemon=True)
                worker.start()
                try:
                    self.assertTrue(local.waiting.wait(12))
                    office.change(dict(action="pause", id=pid))
                    self.assertTrue(local.disconnected.wait(2), "El motor sigue esperando")
                    worker.join(4)
                    self.assertFalse(worker.is_alive())
                    self.assertEqual(office.telemetry()["flight"], 0)
                    self.assertEqual(office.busy, {})
                    self.assertTrue(all("reasoning_effort" not in r for r in local.requests))
                    restarted = Office(base, base / ".state", conf)
                    p = restarted.items[0]
                    task = p["tasks"][0]
                    self.assertEqual((p["status"], task["status"], task["phase"]), ("paused", "pending", "DEV"))
                    self.assertTrue(task["session"] and task["resume"])
                    self.assertEqual((task["retries"], p["stats"]["errors"]), (0, 0))
                    self.assertEqual(git(base / "demo", "show", "HEAD:archivo"), "listo")
                    for log in restarted.agent(p, "dev").glob(".local/share/opencode/log/*.log"):
                        self.assertNotIn("path=$.update kind=invalid", log.read_text(errors="replace"))
                    local.resuming = True
                    restarted.change(dict(action="configure", reasoning_effort="off"))
                    restarted.change(dict(action="resume", id=pid))
                    restarted.engine = dict(ok=True)
                    _, claimed = restarted.claim("local")
                    out = restarted.execute(claimed)
                    self.assertEqual((out["session"], out["result"]), (task["session"], "OK"))
                    self.assertEqual(local.requests[-1]["reasoning_effort"], "off")
                    restarted.finish(claimed, out)
                    self.assertEqual((task["phase"], task["status"]), ("QA", "pending"))
                finally:
                    office.stop.set()
                    worker.join(5)
                    local.shutdown()

    def test_insistence_roundtrip(self):
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), Model) as local,
            ThreadingHTTPServer(("127.0.0.1", 0), Docs) as docs,
            ExitStack() as servers,
        ):
            local.requests, docs.calls = [], []
            for s in (local, docs):
                threading.Thread(target=s.serve_forever, daemon=True).start()
                servers.callback(s.shutdown)
            self.enterContext(patch("core.net.CONTEXT7", f"http://127.0.0.1:{docs.server_port}/mcp"))
            self.enterContext(patch("core.sandbox.context7_secret", return_value={"CONTEXT7_API_KEY": "clave"}))
            # Prueba hermética: el proxy rechaza cualquier destino, también el catálogo de OpenCode.
            self.enterContext(patch("core.net.PORTS", set()))
            conf = dict(DEFAULT, endpoint=f"http://127.0.0.1:{local.server_port}/v1", output=16384,
                        internet=True, reasoning_effort="low")
            base = Path(d)
            office = Office(base, base / ".state", conf)
            office.change(
                dict(
                    action="create",
                    name="Pruebas",
                    folder="demo",
                    goal="Transporte",
                    tasks=[dict(title="Uno", accept="proof.txt contiene exactamente valido")],
                    check='test "$(cat proof.txt)" = valido',
                )
            )
            pid = office.items[0]["id"]
            office.change(dict(action="resume", id=pid))
            outcomes = []
            office.engine = dict(ok=True, detail="ok")
            for _ in range(4):
                for t in office.items[0]["tasks"]:
                    t["retry"] = 0
                p = office.claim("local")[1]
                out = office.execute(p)
                outcomes.append((p["tasks"][0]["phase"], out["result"], out["session"]))
                office.finish(p, out)
            self.assertEqual([o[:2] for o in outcomes], [("DEV", "SILENT"), ("DEV", "GATE"), ("DEV", "OK"), ("QA", "OK")])
            self.assertEqual(len({o[2] for o in outcomes[:3]}), 1, "Las tres sesiones de desarrollo continúan la misma")
            self.assertNotEqual(outcomes[3][2], outcomes[0][2], "QA usa una sesión nueva")
            self.assertEqual(office.items[0]["status"], "done")
            # Las continuaciones llevan el historial completo de la sesión.
            dev = [r for r in local.requests if "Custodia · QA" not in r["prompt"]]
            self.assertGreater(dev[-1]["history"], dev[0]["history"] + 6)
            self.assertTrue(all(r["output"] == 16384 and r["model"] == "qwen4-35b-a3b" for r in local.requests))
            self.assertTrue(all(r["effort"] == "low" for r in local.requests))
            self.assertTrue(any(n.startswith("context7") for n in local.requests[0]["tools"]))
            # Los nombres que cita el encargo (SPEC-025 T006) son los que anuncia la versión instalada.
            cited = re.search(r"\(([^)]*)\)", TOOLS_ORDER)[1].replace(" y ", ", ").split(", ") + ["shell"]
            self.assertEqual(len(cited), 6)
            self.assertLessEqual(set(cited), set(local.requests[0]["tools"]))
            self.assertIn(("tools/call", "clave"), docs.calls)
            self.assertTrue(all(key == "clave" for _, key in docs.calls))
            journal = "".join(f.read_text() for f in (base / ".state/runs").glob("*/*.net.log"))
            self.assertIn("CONNECT 10.0.0.1:443 denegado", journal)
            self.assertEqual((base / "demo/proof.txt").read_text().strip(), "valido")
            self.assertEqual(git(base / "demo", "status", "--porcelain"), "")
            self.assertTrue((base / "demo/.custodia/notas/T001.md").exists())
            # Telemetría real de la pasarela: uso y tiempos que devolvió el servidor.
            stats = office.items[0]["stats"]
            self.assertEqual((stats["sessions"], stats["tokens_out"] % 20), (4, 0))
            self.assertGreater(stats["tokens_in"], 0)
            snap = office.meter.snapshot()
            self.assertEqual((snap["now"]["prefill"], snap["now"]["decode"]), (1500.0, 60.0))
            self.assertNotIn(".custodia", git(base / "demo", "ls-files"))


if __name__ == "__main__":
    unittest.main()
