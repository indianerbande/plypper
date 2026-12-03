"""Debug Adapter Protocol endpoint for a Clipper project."""

import json
import os
from pathlib import Path
from queue import Empty, Queue
from threading import Lock, Thread

from .compiler import LinkError, compile_module, link
from .debugger import Debugger, DebugStopped
from .project import load_project
from .runtime import BUILTIN_NAMES, Runtime
from .syntax import CompileError
from .terminal import TEXT_MODES
from .text_panel import NO_KEY, TextPanelClosed, TextPanelTerminal


STEP_REQUESTS = {"continue", "next", "stepIn", "stepOut"}


class DebugAdapter:
    def __init__(self, reader, writer):
        self.reader = reader
        self.writer = writer
        self.output_lock = Lock()
        self.sequence = 0
        self.keys = Queue()
        self.debugger = None
        self.worker = None
        self.program = None
        self.run_settings = None

    def receive(self):
        headers = {}
        for line in iter(self.reader.readline, b""):
            if not line.strip():
                length = int(headers[b"content-length"])
                payload = self.reader.read(length)
                if len(payload) != length:
                    raise EOFError("Incomplete debug protocol message")
                return json.loads(payload)
            name, value = line.split(b":", 1)
            headers[name.lower()] = value.strip()
        return None

    def send(self, message):
        with self.output_lock:
            self.sequence += 1
            data = json.dumps({"seq": self.sequence, **message}, separators=(",", ":")).encode("ascii")
            self.writer.write(f"Content-Length: {len(data)}\r\n\r\n".encode("ascii") + data)
            self.writer.flush()

    def event(self, name, body=None):
        self.send({"type": "event", "event": name, "body": body or {}})

    def respond(self, request, *, body=None, error=None):
        response = {"type": "response", "request_seq": request["seq"], "command": request["command"],
                    "success": error is None}
        if error is not None:
            response["message"] = error
        if body is not None:
            response["body"] = body
        self.send(response)

    def serve(self):
        try:
            while (message := self.receive()) is not None:
                if message.get("type") != "request":
                    continue
                command = message["command"]
                try:
                    body = self.request(command, message.get("arguments") or {})
                except (KeyError, TypeError, ValueError, OSError, LinkError, CompileError) as error:
                    if isinstance(error, CompileError):
                        self.diagnostic(error.diagnostic)
                    self.respond(message, error=str(error))
                    continue
                self.respond(message, body=body)
                if command == "launch":
                    self.event("initialized")
                elif command == "configurationDone":
                    self.worker = Thread(target=self.run, daemon=True)
                    self.worker.start()
                elif command in STEP_REQUESTS:
                    self.event("continued", {"threadId": 1, "allThreadsContinued": True})
                    self.debugger.resume(command)
                elif command == "disconnect":
                    break
        finally:
            if self.debugger:
                self.debugger.stop()
            if self.worker:
                self.worker.join(timeout=1)

    def request(self, command, args):
        if command == "initialize":
            return {"supportsConfigurationDoneRequest": True, "supportsTerminateRequest": True}
        if command == "launch":
            self.launch(args)
            return None
        if command == "disconnect":
            return None
        if not self.debugger:
            raise ValueError("Launch a Plypper project first.")
        if command == "setBreakpoints":
            return {"breakpoints": self.debugger.set_breakpoints(args["source"]["path"], args.get("breakpoints", []))}
        if command == "setExceptionBreakpoints":
            return {"breakpoints": []}
        if command == "configurationDone":
            if self.worker:
                raise ValueError("The program has already started.")
            return None
        if command == "threads":
            return {"threads": [{"id": 1, "name": "Clipper"}]}
        if command == "stackTrace":
            return self.debugger.stack_trace(args.get("startFrame", 0), args.get("levels", 0))
        if command == "scopes":
            return {"scopes": self.debugger.scopes(args["frameId"])}
        if command == "variables":
            return {"variables": self.debugger.variables(args["variablesReference"], args.get("start", 0), args.get("count", 0))}
        if command in STEP_REQUESTS:
            if not self.debugger.paused:
                raise ValueError("The program is running.")
            return {"allThreadsContinued": True} if command == "continue" else None
        if command == "pause":
            self.debugger.request_pause()
            return None
        if command == "plypperKey":
            key = args["key"]
            if isinstance(key, str) and len(key) <= 16 and not self.debugger.paused:
                self.keys.put(key)
            return None
        if command == "plypperPointer":
            pointer = args.get("pointer")
            if isinstance(pointer, dict) and not self.debugger.paused:
                self.keys.put({"pointer": pointer})
            return None
        if command == "plypperTextMode":
            mode = args.get("mode")
            if not isinstance(mode, str) or mode not in TEXT_MODES:
                raise ValueError("Unsupported Clipper text mode.")
            self.keys.put({"textMode": mode})
            return None
        if command == "terminate":
            self.debugger.stop()
            return None
        raise ValueError(f"Unsupported debug request: {command}")

    def launch(self, args):
        if self.program is not None:
            raise ValueError("This adapter already has a project.")
        if not isinstance(args.get("project"), str) or not args["project"]:
            raise ValueError("Set project to the path of plypper.project.json.")
        project = load_project(Path(args["project"]))
        build = project.build
        os.chdir(build.working_directory)
        diagnostics, routines = [], []
        for path in build.sources:
            routines.extend(compile_module(path, build.include_directories, diagnostics, build.warnings))
        program = link(routines, BUILTIN_NAMES, debug=True)
        for item in diagnostics:
            self.diagnostic(item)
        self.debugger = Debugger(program, self.on_stop, stop_on_entry=args.get("stopOnEntry", False),
                                 enabled=not args.get("noDebug", False))
        self.program = program
        self.program_path = build.output
        self.run_settings = project.run

    def diagnostic(self, item):
        self.event("output", {"category": "stderr", "output": item.render() + "\n", "line": item.location.line,
                              "source": {"path": str(item.location.path), "name": item.location.path.name}})

    def on_stop(self, reason):
        if self.terminal:
            self.terminal.present(immediate=True)
        self.event("stopped", {"reason": reason, "threadId": 1, "allThreadsStopped": True})

    def read_key(self):
        while not self.debugger.closed.is_set():
            self.debugger.check_waiting()
            try:
                return self.keys.get(timeout=0.05)
            except Empty:
                pass
        return None

    def poll_key(self):
        self.debugger.check_waiting()
        try:
            return self.keys.get_nowait()
        except Empty:
            return NO_KEY

    def run(self):
        self.terminal = None
        status = 1
        try:
            os.chdir(self.run_settings.working_directory)
            self.terminal = TextPanelTerminal(TEXT_MODES[self.run_settings.text_mode], self.read_key,
                                              lambda frame: self.event("plypperScreen", frame), self.poll_key)
            runtime = Runtime(self.program, self.terminal, debugger=self.debugger, program_path=self.program_path,
                              program_arguments=self.run_settings.arguments)
            self.debugger.inspect_message = runtime.inspect_class_message
            status = runtime.run()
        except (DebugStopped, TextPanelClosed):
            status = 0
        except Exception as error:
            self.event("output", {"category": "stderr", "output": f"plypper runtime: {error}\n"})
        finally:
            if self.terminal:
                self.terminal.present(immediate=True, finished=True)
            self.event("exited", {"exitCode": status})
            self.event("terminated")
