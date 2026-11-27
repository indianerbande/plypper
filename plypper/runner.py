"""Run bytecode from the CLI or a bundled application."""

import json
import sys

from .runtime import Runtime, RuntimeFault
from .terminal import TEXT_MODES, Terminal


def run_program(path, text_mode, window, *, text_panel=False):
    try:
        program = json.loads(path.read_bytes())
        mode = TEXT_MODES[text_mode]
        if window:
            return run_window(program, mode)
        if text_panel:
            return run_text_panel(program, mode)
        return Runtime(program, Terminal(mode)).run()
    except (RuntimeFault, OSError, ValueError, TypeError, LookupError, AttributeError, RecursionError, ArithmeticError) as error:
        if sys.stderr is None:
            raise
        print(f"plypper runtime: {error}", file=sys.stderr)
        return 1


def run_window(program, mode):
    try:
        from .window import WindowClosed, WindowTerminal
    except ImportError as error:
        raise RuntimeFault("Window mode requires Python with Tkinter") from error

    terminal = WindowTerminal(mode)
    try:
        result = Runtime(program, terminal).run()
        terminal.wait()
        return result
    except WindowClosed:
        return 0
    finally:
        terminal.destroy()


def run_text_panel(program, mode):
    from .text_panel import TextPanelClosed, TextPanelTerminal

    def read_key():
        line = sys.stdin.buffer.readline()
        return json.loads(line) if line else None

    def show_screen(frame):
        sys.stdout.buffer.write(json.dumps(frame, separators=(",", ":")).encode("ascii") + b"\n")
        sys.stdout.buffer.flush()

    terminal = TextPanelTerminal(mode, read_key, show_screen)
    runtime = Runtime(program, terminal)
    try:
        return runtime.run()
    except TextPanelClosed:
        return 0
    finally:
        terminal.present(immediate=True, finished=True)
