"""Load the project settings shared by the CLI and the IDE."""

from dataclasses import dataclass
import json
from pathlib import Path

from .storage import FilePaths, data_path
from .syntax import CompileError, Location
from .terminal import DEFAULT_TEXT_MODE, TEXT_MODES


PROJECT_FILENAME = "plypper.project.json"


@dataclass(frozen=True)
class BuildSettings:
    working_directory: Path
    sources: tuple[Path, ...]
    include_directories: tuple[Path, ...]
    output: Path
    warnings: bool


@dataclass(frozen=True)
class RunSettings:
    working_directory: Path
    text_mode: str
    arguments: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProjectSettings:
    build: BuildSettings
    run: RunSettings


def _object(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def _path(root, value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty path")
    return (root / value).resolve()


def _paths(root, value, name, *, required=False):
    if not isinstance(value, list) or (required and not value):
        raise ValueError(f"{name} must be {'a non-empty' if required else 'an'} array of paths")
    return tuple(_path(root, item, f"{name}[{index}]") for index, item in enumerate(value))


def _clp_sources(file):
    sources = []
    content = file.read_bytes().partition(b"\x1a")[0].decode("cp437")
    for number, line in enumerate(content.split("\n"), start=1):
        name = line.strip()
        if not name:
            continue
        location = Location(file, number)
        if name.startswith('"') and name.endswith('"'):
            name = name[1:-1]
        if not name or '"' in name or "\x00" in name:
            raise CompileError(location, "Expected a source filename", "CLP001")
        try:
            path = FilePaths.native(str(file.parent / name.replace("\\", "/")))
            if not path.is_file():
                path = data_path(path, ".prg")
            if not path.is_file():
                raise ValueError(f"Source file not found: {name}")
        except (OSError, ValueError) as error:
            raise CompileError(location, str(error), "CLP001") from error
        sources.append(path.resolve())
    if not sources:
        raise CompileError(Location(file, 1), "No source files in compilation list", "CLP001")
    return tuple(sources)


def load_clp_project(file):
    file = file.resolve()
    manifest = file.parent / PROJECT_FILENAME
    if manifest.exists():
        return load_project(manifest, compilation_list=file)
    return ProjectSettings(
        BuildSettings(file.parent, _clp_sources(file), (), _clp_output(file), False),
        RunSettings(file.parent, DEFAULT_TEXT_MODE),
    )


def _clp_output(file):
    return file.parent / "build" / file.with_suffix(".ply").name


def _read_project(file):
    data = _object(json.loads(file.read_text(encoding="utf-8-sig")), "project")
    version = data.get("version")
    if type(version) is not int or version != 1:
        raise ValueError("version must be 1")
    encoding = data.get("sourceEncoding", "cp437")
    if not isinstance(encoding, str) or encoding.lower() != "cp437":
        raise ValueError("sourceEncoding must be cp437")
    return data


def _build_target(root, build, compilation_list=None):
    configured_list = None
    if "clp" in build:
        configured_list = _path(root, build["clp"], "build.clp")
        if configured_list.suffix.lower() != ".clp" or "sources" in build:
            raise ValueError("build.clp must be a .CLP path and replaces build.sources")
    clp = compilation_list or configured_list
    if clp is not None and (clp != configured_list or "output" not in build):
        return clp, _clp_output(clp)
    return clp, _path(root, build.get("output"), "build.output")


def _run_settings(root, data):
    run = _object(data.get("run", {}), "run")
    mode = run.get("textMode", DEFAULT_TEXT_MODE)
    if not isinstance(mode, str) or mode not in TEXT_MODES:
        raise ValueError(f"run.textMode must be one of {', '.join(TEXT_MODES)}")
    arguments = run.get("arguments", [])
    if not isinstance(arguments, list) or not all(isinstance(value, str) for value in arguments):
        raise ValueError("run.arguments must be an array of strings")
    return RunSettings(_path(root, run.get("workingDirectory", "."), "run.workingDirectory"),
                       mode, tuple(arguments))


def load_artifact_run_settings(program):
    """Find runtime settings for built bytecode without loading its sources."""
    list_directory = None
    if program.parent.name == "build":
        candidate = program.parent.parent / program.with_suffix(".clp").name
        if data_path(candidate, "").is_file():
            list_directory = candidate.parent

    for root in program.parents:
        manifest = root / PROJECT_FILENAME
        if not manifest.is_file():
            continue
        try:
            data = _read_project(manifest)
            if root != list_directory:
                _, output = _build_target(root, _object(data.get("build"), "build"))
                if output != program:
                    continue
        except (OSError, ValueError) as error:
            if root == list_directory:
                raise ValueError(f"{manifest}: {error}") from error
            continue
        try:
            return _run_settings(root, data)
        except ValueError as error:
            raise ValueError(f"{manifest}: {error}") from error
    return RunSettings(list_directory or program.parent, DEFAULT_TEXT_MODE)


def load_project(file, *, compilation_list=None):
    file = file.resolve()
    root = file.parent
    try:
        data = _read_project(file)
        build = _object(data.get("build"), "build")
        clp, output = _build_target(root, build, compilation_list)
        sources = _clp_sources(clp) if clp is not None else _paths(
            root, build.get("sources"), "build.sources", required=True,
        )
        warnings = build.get("warnings", False)
        if type(warnings) is not bool:
            raise ValueError("build.warnings must be a boolean")
        return ProjectSettings(
            BuildSettings(
                working_directory=_path(root, build.get("workingDirectory", "."), "build.workingDirectory"),
                sources=sources,
                include_directories=_paths(root, build.get("includeDirectories", []), "build.includeDirectories"),
                output=output,
                warnings=warnings,
            ),
            _run_settings(root, data),
        )
    except ValueError as error:
        raise ValueError(f"{file}: {error}") from error
