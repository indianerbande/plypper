"""Command-line interface for compiling and running plypper bytecode."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys

from .compiler import LinkError, compile_module, link
from .project import PROJECT_FILENAME, load_project
from .runner import run_program
from .runtime import BUILTIN_NAMES
from .storage import atomic_write
from .syntax import CompileError
from .terminal import DEFAULT_TEXT_MODE, TEXT_MODES


def write_program(path, program):
    contents = (json.dumps(program, indent=2) + "\n").encode("ascii")
    atomic_write(path, contents)


@contextmanager
def working_directory(directory):
    if directory is None:
        yield
        return
    previous = Path.cwd()
    os.chdir(directory)
    try:
        yield
    finally:
        os.chdir(previous)


def write_diagnostics(diagnostics, failure, diagnostics_format):
    if diagnostics_format == "json":
        entries = [
            {"file": str(item.location.path.resolve()), "line": item.location.line, "column": None,
             "severity": item.severity.lower(), "code": item.code, "message": item.message}
            for item in diagnostics
        ]
        if failure is not None:
            entries.append({"file": None, "line": None, "column": None,
                            "severity": "error", "code": None, "message": failure})
        sys.stderr.buffer.write((json.dumps(entries, ensure_ascii=False) + "\n").encode("utf-8"))
    else:
        if failure is not None:
            print(f"plypper: {failure}", file=sys.stderr)
        for item in diagnostics:
            sys.stderr.buffer.write((item.render() + "\r\n").encode("cp437", errors="replace"))


def compile_command(args):
    diagnostics = []
    routines = []
    failure = None
    status = 0
    try:
        sources, include, warnings, output = args.sources, args.include, args.warnings, args.output
        directory = None
        if args.project is not None:
            build = load_project(args.project).build
            sources = build.sources
            include = (*build.include_directories, *(path.resolve() for path in include))
            warnings = build.warnings or warnings
            output = output.resolve() if output is not None else build.output
            directory = build.working_directory
        with working_directory(directory):
            for source in sources:
                routines.extend(compile_module(source, include, diagnostics, warnings))
            program = link(routines, BUILTIN_NAMES)
            if directory is not None:
                output.parent.mkdir(parents=True, exist_ok=True)
            write_program(output, program)
    except CompileError as error:
        diagnostics.append(error.diagnostic)
        status = 2
    except (LinkError, OSError, ValueError) as error:
        failure = str(error)
        status = 1

    write_diagnostics(diagnostics, failure, args.diagnostics_format)
    return status


def run_command(args):
    if args.project is None:
        return run_program(args.program, args.text_mode or DEFAULT_TEXT_MODE, args.window, text_panel=args.text_panel)
    try:
        project = load_project(args.project)
        with working_directory(project.run.working_directory):
            return run_program(project.build.output, args.text_mode or project.run.text_mode, args.window,
                               text_panel=args.text_panel)
    except (OSError, ValueError) as error:
        print(f"plypper run: {error}", file=sys.stderr)
        return 1


def bundle_command(args):
    from .bundle import build_bundle

    try:
        artifact = build_bundle(args.program, args.output_dir, args.name, args.text_mode, args.window)
    except (OSError, ValueError) as error:
        print(f"plypper bundle: {error}", file=sys.stderr)
        return 1
    print(artifact)
    return 0


def debug_command(_args):
    from .debug_adapter import DebugAdapter

    DebugAdapter(sys.stdin.buffer, sys.stdout.buffer).serve()
    return 0


def main():
    parser = argparse.ArgumentParser(prog="plypper")
    commands = parser.add_subparsers(dest="command", required=True)
    compiler = commands.add_parser("compile", help="compile and link Clipper sources")
    compiler.add_argument("-o", "--output", type=Path, help="output bytecode file (.ply)")
    compiler.add_argument("-I", "--include", action="append", default=[], type=Path)
    compiler.add_argument("-w", "--warnings", action="store_true")
    compiler.add_argument("sources", metavar="PRG", type=Path, nargs="*")
    compiler.add_argument("--project", type=Path, nargs="?", const=Path(PROJECT_FILENAME),
                          help=f"load build settings from a project file (default: {PROJECT_FILENAME})")
    compiler.add_argument("--diagnostics-format", choices=("text", "json"), default="text",
                          help="write Clipper text or a UTF-8 JSON array to stderr")
    compiler.set_defaults(handler=compile_command)
    runtime = commands.add_parser("run", help="run a compiled plypper program")
    runtime.add_argument("program", type=Path, nargs="?", help="compiled bytecode file (.ply)")
    runtime.add_argument("--project", type=Path, nargs="?", const=Path(PROJECT_FILENAME),
                         help=f"load and run the project's build output (default: {PROJECT_FILENAME})")
    display = runtime.add_mutually_exclusive_group()
    display.add_argument("--window", action="store_true", help="open a resizable text window")
    display.add_argument("--text-panel", action="store_true", help="stream the text screen and read keys as JSON lines")
    runtime.add_argument(
        "--text-mode", choices=TEXT_MODES,
        help=f"logical columns x rows (default: project setting or {DEFAULT_TEXT_MODE})",
    )
    runtime.set_defaults(handler=run_command)
    debugger = commands.add_parser("debug-adapter", help="serve the Debug Adapter Protocol over standard IO")
    debugger.set_defaults(handler=debug_command)
    bundle = commands.add_parser("bundle", help="package bytecode as a standalone Windows EXE or macOS app")
    bundle.add_argument("program", type=Path, help="compiled bytecode file (.ply)")
    bundle.add_argument("--output-dir", type=Path, default=Path("dist"), help="destination directory (default: dist)")
    bundle.add_argument("--name", help="application name (default: bytecode filename without extension)")
    bundle.add_argument("--window", action="store_true", help="use the graphical text window on Windows (always on macOS)")
    bundle.add_argument(
        "--text-mode", choices=TEXT_MODES, default=DEFAULT_TEXT_MODE,
        help="logical columns x rows (default: %(default)s)",
    )
    bundle.set_defaults(handler=bundle_command)
    args = parser.parse_args()
    if args.command == "compile":
        if args.project is None and (not args.sources or args.output is None):
            compiler.error("specify --project or provide source files and --output")
        if args.project is not None and args.sources:
            compiler.error("source files are supplied by --project")
    elif args.command == "run" and (args.program is None) == (args.project is None):
        runtime.error("specify a bytecode file or --project")
    return args.handler(args)


if __name__ == "__main__":
    sys.exit(main())
