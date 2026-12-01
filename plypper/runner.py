"""Run bytecode from the CLI or a bundled application."""

import json
import os
from queue import Empty, Queue
import sys
from threading import Thread

from .runtime import Runtime, RuntimeFault
from .terminal import TEXT_MODES, Terminal


def run_program(path, text_mode, window, *, text_panel=False, arguments=()):
    try:
        program = json.loads(path.read_bytes())
        mode = TEXT_MODES[text_mode]
        options = {"program_path": path, "program_arguments": arguments}
        if window:
            return run_window(program, mode, **options)
        if text_panel:
            return run_text_panel(program, mode, **options)
        return Runtime(program, Terminal(mode), **options).run()
    except (RuntimeFault, OSError, ValueError, TypeError, LookupError, AttributeError, RecursionError, ArithmeticError) as error:
        if sys.stderr is None:
            raise
        print(f"plypper runtime: {error}", file=sys.stderr)
        return 1


def run_window(program, mode, **options):
    try:
        from .window import WindowClosed, WindowTerminal
    except ImportError as error:
        raise RuntimeFault("Window mode requires Python with Tkinter") from error

    terminal = WindowTerminal(mode)
    try:
        result = Runtime(program, terminal, **options).run()
        terminal.wait()
        return result
    except WindowClosed:
        return 0
    finally:
        terminal.destroy()


def run_text_panel(program, mode, **options):
    from .text_panel import NO_KEY, TextPanelClosed, TextPanelTerminal

    lines = Queue()

    def read_input():
        pending = b""
        try:
            while data := os.read(sys.stdin.fileno(), 4096):
                *complete, pending = (pending + data).split(b"\n")
                for line in complete:
                    lines.put(line)
            if pending:
                lines.put(pending)
        finally:
            lines.put(None)

    Thread(target=read_input, daemon=True).start()

    def read_key(block=True):
        try:
            line = lines.get(block=block)
        except Empty:
            return NO_KEY
        return json.loads(line) if line is not None else None

    def show_screen(frame):
        sys.stdout.buffer.write(json.dumps(frame, separators=(",", ":")).encode("ascii") + b"\n")
        sys.stdout.buffer.flush()

    terminal = TextPanelTerminal(mode, read_key, show_screen, lambda: read_key(False))
    runtime = Runtime(program, terminal, **options)
    try:
        return runtime.run()
    except TextPanelClosed:
        return 0
    finally:
        terminal.present(immediate=True, finished=True)
