"""Build standalone Windows executables and macOS application bundles."""

from importlib.util import find_spec
import json
from pathlib import Path, PureWindowsPath
import re
from subprocess import CalledProcessError, run
import sys
from tempfile import TemporaryDirectory

from .runtime import Runtime, RuntimeFault


LAUNCHER = """\
import os
from pathlib import Path
import sys

from plypper.runner import run_program

if sys.platform == "darwin" and Path.cwd() == Path("/"):
    data_dir = Path.home() / "Library" / "Application Support" / {name!r}
    data_dir.mkdir(parents=True, exist_ok=True)
    os.chdir(data_dir)

program = Path(__file__).resolve().with_name("program.ply")
raise SystemExit(run_program(program, {text_mode!r}, {window!r}))
"""


def build_bundle(program, output_dir, name, text_mode, window):
    macos = sys.platform == "darwin"
    if not macos and sys.platform != "win32":
        raise ValueError("build an EXE on Windows or an app on macOS")

    name = program.stem if name is None else name
    if not re.fullmatch(r"\w(?:[\w .-]*[\w-])?", name) or PureWindowsPath(name).is_reserved():
        raise ValueError("invalid application name; use letters, digits, spaces, dots, underscores or hyphens")
    artifact = output_dir.resolve() / (name + (".app" if macos else ".exe"))
    if artifact.exists() or artifact.is_symlink():
        raise FileExistsError(f"destination already exists: {artifact}")

    bytecode = program.read_bytes()
    try:
        Runtime(json.loads(bytecode))
    except (RuntimeFault, ValueError, KeyError) as error:
        raise ValueError(f"invalid bytecode in {program}: {error}") from error
    if find_spec("PyInstaller") is None:
        raise ValueError('install the build dependency with pip install "plypper[bundle]"')

    window = window or macos
    if window and find_spec("_tkinter") is None:
        raise ValueError("the build Python needs Tkinter for the graphical text window")

    artifact.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".plypper-bundle-", dir=artifact.parent) as directory:
        work = Path(directory)
        launcher = work / "launch.py"
        launcher.write_text(LAUNCHER.format(name=name, text_mode=text_mode, window=window), encoding="utf-8")
        (work / "program.ply").write_bytes(bytecode)

        command = [
            sys.executable, "-m", "PyInstaller", "--name", name,
            "--onedir" if macos else "--onefile",
            "--windowed" if window else "--console",
            "--distpath", "dist", "--workpath", "work", "--specpath", ".",
            "--paths", str(Path(__file__).resolve().parent.parent),
            "--add-data", "program.ply:.", "--log-level", "WARN",
        ]
        if macos:
            identifier = re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-") or "app"
            command.extend(("--osx-bundle-identifier", f"org.plypper.{identifier}"))
        if not window:
            command.extend(("--exclude-module", "tkinter"))
        command.append(launcher.name)
        try:
            run(command, cwd=work, check=True)
        except CalledProcessError as error:
            raise ValueError(f"PyInstaller failed with exit code {error.returncode}") from error

        (work / "dist" / artifact.name).rename(artifact)

    return artifact
