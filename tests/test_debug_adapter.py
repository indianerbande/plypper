"""Exercise a source breakpoint, locals and the step-over request over DAP."""

import json
from pathlib import Path
from queue import Queue
from subprocess import PIPE, Popen
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread
import unittest

from plypper.debug_adapter import DebugAdapter
from plypper.compiler import compile_module, link
from plypper.debugger import Debugger, DebugStopped
from plypper.runtime import BUILTIN_NAMES, Runtime


class DebugAdapterTest(unittest.TestCase):
    def test_classy_inspection_uses_access_and_internal_declarations(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "MAIN.PRG"
            source.write_text(
                '#include "CLASS(Y).CH"\n'
                'PROCEDURE Main\n'
                'LOCAL o := Sample():New()\n'
                'o:name := "Widget"\n'
                'RETURN\n'
                'CREATE CLASS Sample\n'
                '   VAR secret INTERNAL\n'
                'EXPORT:\n'
                '   VAR name\n'
                '   MESSAGE asString METHOD CsyNameStr\n'
                '   METHOD title ACCESS\n'
                '   METHOD needsKey ACCESS\n'
                '   METHOD ordinary\n'
                'END CLASS\n'
                'METHOD title\n'
                'RETURN ::name\n'
                'METHOD needsKey\n'
                'RETURN Inkey(0)\n'
                'METHOD ordinary\n'
                'RETURN "ordinary"\n',
                encoding="ascii",
            )
            program = link(compile_module(source, [], [], False), BUILTIN_NAMES, debug=True)
            stopped = Event()
            debugger = Debugger(program, lambda reason: stopped.set())
            runtime = Runtime(program, debugger=debugger)
            debugger.inspect_message = runtime.inspect_class_message
            debugger.set_breakpoints(source, [{"line": 5}, {"line": 16}])

            def execute():
                try:
                    runtime.run()
                except DebugStopped:
                    pass

            worker = Thread(target=execute, daemon=True)
            worker.start()
            try:
                self.assertTrue(stopped.wait(5))
                frame, = debugger.stack_trace(0, 0)["stackFrames"]
                self.assertEqual(frame["line"], 5)
                scope, = debugger.scopes(frame["id"])
                variable, = debugger.variables(scope["variablesReference"], 0, 0)
                self.assertEqual(variable["value"], "Sample object: Widget")
                fields = {item["name"]: item for item in debugger.variables(variable["variablesReference"], 0, 0)}
                self.assertEqual(set(fields), {"NAME", "TITLE", "NEEDSKEY"})
                self.assertEqual(fields["TITLE"]["value"], '"Widget"')
                self.assertEqual(fields["NEEDSKEY"]["type"], "Error")
                self.assertIn("keyboard input", fields["NEEDSKEY"]["value"])
            finally:
                debugger.stop()
                worker.join(5)
            self.assertFalse(worker.is_alive())

    def test_breakpoint_and_step_show_updated_locals(self):
        with TemporaryDirectory() as directory:
            project = Path(directory)
            source = project / "MAIN.PRG"
            source.write_text(
                'PROCEDURE Main\nLOCAL nValue := 2\nnValue += 5\n'
                '@ 0, 0 SAY "Debugger"\nINKEY(0)\nRETURN\n', encoding="ascii",
            )
            manifest = project / "plypper.project.json"
            manifest.write_text(json.dumps({
                "version": 1, "build": {"sources": [source.name], "output": "main.ply"},
            }), encoding="ascii")
            with Popen([sys.executable, "-m", "plypper", "debug-adapter"], stdin=PIPE, stdout=PIPE, stderr=PIPE) as adapter:
                results = Queue()
                receiver = DebugAdapter(adapter.stdout, None)

                def receive():
                    while (message := receiver.receive()) is not None:
                        results.put(message)
                    results.put(None)

                thread = Thread(target=receive, daemon=True)
                thread.start()
                sequence = 0

                def expect(field, value):
                    while message := results.get(timeout=10):
                        if message.get(field) == value:
                            return message
                    self.fail(f"Adapter closed while waiting for {field}={value}")

                def request(command, **arguments):
                    nonlocal sequence
                    sequence += 1
                    data = json.dumps({"seq": sequence, "type": "request", "command": command,
                                       "arguments": arguments}).encode("ascii")
                    adapter.stdin.write(f"Content-Length: {len(data)}\r\n\r\n".encode("ascii") + data)
                    adapter.stdin.flush()
                    response = expect("request_seq", sequence)
                    self.assertTrue(response["success"], response)
                    return response.get("body", {})

                def check_frame(line, local_value):
                    frame = request("stackTrace", threadId=1)["stackFrames"][0]
                    self.assertEqual((Path(frame["source"]["path"]), frame["line"]), (source.resolve(), line))
                    scope, = request("scopes", frameId=frame["id"])["scopes"]
                    variables = request("variables", variablesReference=scope["variablesReference"])["variables"]
                    self.assertEqual({item["name"]: item["value"] for item in variables}, {"NVALUE": local_value})

                try:
                    request("initialize")
                    request("launch", project=str(manifest))
                    expect("event", "initialized")
                    response = request("setBreakpoints", source={"path": str(source)}, breakpoints=[{"line": 3}])
                    self.assertEqual(response["breakpoints"], [{"verified": True, "line": 3}])
                    request("configurationDone")
                    self.assertEqual(expect("event", "stopped")["body"]["reason"], "breakpoint")
                    check_frame(3, "2")
                    request("next", threadId=1)
                    self.assertEqual(expect("event", "stopped")["body"]["reason"], "step")
                    check_frame(4, "7")
                    request("plypperTextMode", mode="132x43")
                    request("continue", threadId=1)
                    while (screen := expect("event", "plypperScreen")["body"])["columns"] != 132:
                        pass
                    self.assertEqual(len(screen["lines"]), 43)
                    self.assertTrue(screen["lines"][0].startswith("Debugger"))
                    request("plypperKey", key="enter")
                    self.assertEqual(expect("event", "exited")["body"]["exitCode"], 0)
                    request("disconnect")
                    self.assertEqual(adapter.wait(timeout=10), 0)
                finally:
                    if adapter.poll() is None:
                        adapter.kill()
                    adapter.wait(timeout=10)
                    thread.join(timeout=10)
