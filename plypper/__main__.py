"""Command-line interface for compiling and running plypper bytecode."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys

from .compiler import LinkError, compile_module, link
from .project import PROJECT_FILENAME, load_artifact_run_settings, load_clp_project, load_project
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
        if args.clp is not None or args.project is not None:
            project = load_clp_project(args.clp) if args.clp is not None else load_project(args.project)
            build = project.build
            sources = build.sources
            include = (*build.include_directories, *(path.resolve() for path in include))
            warnings = build.warnings or warnings
            output = output.resolve() if output is not None else build.output
            directory = build.working_directory
        dio_sources, dio_profile = next(
            ((path.resolve(), profile) for path, profile in (
                (args.dioclip5_sources, "dioclip5"),
                (args.diolib52_sources, "diolib52"),
                (args.dio52_sources, "dio4cl52"),
                (args.dio_sources, "dio4cl53"),
            ) if path is not None),
            (None, None),
        )
        with working_directory(directory):
            for source in sources:
                routines.extend(compile_module(source, include, diagnostics, warnings, dio_dialect=bool(dio_sources)))
            if dio_sources:
                from .dio_link import link_sources
                program = link_sources(routines, BUILTIN_NAMES, dio_sources, include,
                                       profile=dio_profile)
            else:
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
    if args.program is not None:
        return run_program(args.program, args.text_mode or DEFAULT_TEXT_MODE, args.window, text_panel=args.text_panel)
    try:
        if args.artifact is not None:
            program = args.artifact.resolve()
            settings = load_artifact_run_settings(program)
        else:
            project = load_clp_project(args.clp) if args.clp is not None else load_project(args.project)
            program, settings = project.build.output, project.run
        with working_directory(settings.working_directory):
            return run_program(program, args.text_mode or settings.text_mode, args.window,
                               text_panel=args.text_panel, arguments=settings.arguments)
    except (CompileError, OSError, ValueError) as error:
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


def objectdb_log_command(args):
    from decimal import Decimal

    from .dates import ClipperDate
    from .objectdb_native_log import read_native_log

    def encode(value):
        if isinstance(value, Decimal):
            return {"number": str(value)}
        if isinstance(value, ClipperDate):
            date = value.unwrap()
            return {"date": date.isoformat() if date is not None else None}
        raise TypeError(f"Unsupported ObjectDB value: {type(value).__name__}")

    try:
        log = read_native_log(args.log)
        entries = [{"table": entry.table, "record": entry.record, "before": entry.before, "after": entry.after}
                   for entry in log]
        if args.dbf_dir is not None:
            from .objectdb_log_check import check_images, log_basename
            from .storage import data_path

            aliases = {}
            for mapping in args.table:
                name, separator, filename = mapping.partition("=")
                name = log_basename(name).upper()
                if not separator or not filename or name in aliases:
                    raise ValueError("Each --table must name a unique ALIAS=FILE")
                file = args.dbf_dir / filename
                if file.suffix.upper() != ".DBF":
                    raise ValueError(f"ObjectDB table must name a .DBF file: {filename}")
                aliases[name] = data_path(file, "")
            for entry, result in zip(entries, check_images(log, args.dbf_dir, aliases)):
                entry["check"] = result
        elif args.table:
            raise ValueError("--table requires --dbf-dir")
    except (OSError, ValueError) as error:
        print(f"plypper objectdb-log: {error}", file=sys.stderr)
        return 1
    print(json.dumps(entries, default=encode, indent=2))
    return 0


def main():
    parser = argparse.ArgumentParser(prog="plypper")
    commands = parser.add_subparsers(dest="command", required=True)
    compiler = commands.add_parser("compile", help="compile and link Clipper sources")
    compiler.add_argument("-o", "--output", type=Path, help="output bytecode file (.ply)")
    compiler.add_argument("-I", "--include", action="append", default=[], type=Path)
    dio = compiler.add_mutually_exclusive_group()
    dio.add_argument("--dioclip5-sources", type=Path, help="link WCL 3.0 DIO PRG sources for DIOCLIP5")
    dio.add_argument("--diolib52-sources", type=Path, help="link the original WCL 3.0 DIOLIB52 PRG directory")
    dio.add_argument("--dio52-sources", type=Path, help="link the original DIO4CL52 PRC source directory")
    dio.add_argument("--dio-sources", type=Path, help="link the original DIO4CL53 PRC source directory")
    compiler.add_argument("-w", "--warnings", action="store_true")
    compiler.add_argument("sources", metavar="PRG", type=Path, nargs="*")
    compiler_target = compiler.add_mutually_exclusive_group()
    compiler_target.add_argument("--project", type=Path, nargs="?", const=Path(PROJECT_FILENAME),
                                 help=f"load build settings from a project file (default: {PROJECT_FILENAME})")
    compiler_target.add_argument("--clp", type=Path, help="compile and link sources in a Clipper compilation list")
    compiler.add_argument("--diagnostics-format", choices=("text", "json"), default="text",
                          help="write Clipper text or a UTF-8 JSON array to stderr")
    compiler.set_defaults(handler=compile_command)
    runtime = commands.add_parser("run", help="run a compiled plypper program")
    runtime_target = runtime.add_mutually_exclusive_group(required=True)
    runtime_target.add_argument("program", type=Path, nargs="?", help="compiled bytecode file (.ply)")
    runtime_target.add_argument("--project", type=Path, nargs="?", const=Path(PROJECT_FILENAME),
                                help=f"load and run the project's build output (default: {PROJECT_FILENAME})")
    runtime_target.add_argument("--clp", type=Path, help="run the compiled output of a Clipper compilation list")
    runtime_target.add_argument("--artifact", type=Path, help="run an existing .ply with its associated runtime settings")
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
    native_log = commands.add_parser("objectdb-log", help="inspect a DOS ObjectDB transaction log as JSON")
    native_log.add_argument("log", type=Path, help="transaction log (.LOG) with its adjacent .ODB")
    native_log.add_argument("--dbf-dir", type=Path, help="preview the rollback against DBF records in this directory")
    native_log.add_argument("--table", action="append", default=[], metavar="ALIAS=FILE",
                            help="map a log table name to a DBF file relative to --dbf-dir")
    native_log.set_defaults(handler=objectdb_log_command)
    args = parser.parse_args()
    if args.command == "compile":
        has_target = args.project is not None or args.clp is not None
        if not has_target and (not args.sources or args.output is None):
            compiler.error("specify --project, --clp, or provide source files and --output")
        if has_target and args.sources:
            compiler.error("source files are supplied by --project or --clp")
    return args.handler(args)


if __name__ == "__main__":
    sys.exit(main())
