"""Exercise a source breakpoint, locals and the step-over request over DAP."""

import json
from pathlib import Path
from queue import Queue
from subprocess import PIPE, Popen
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

from plypper.debug_adapter import DebugAdapter


class DebugAdapterTest(unittest.TestCase):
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
