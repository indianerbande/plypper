"""Load the project settings shared by the CLI and the IDE."""

from dataclasses import dataclass
import json
from pathlib import Path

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


def load_project(file):
    file = file.resolve()
    root = file.parent
    try:
        data = _object(json.loads(file.read_text(encoding="utf-8-sig")), "project")
        version = data.get("version")
        if type(version) is not int or version != 1:
            raise ValueError("version must be 1")
        encoding = data.get("sourceEncoding", "cp437")
        if not isinstance(encoding, str) or encoding.lower() != "cp437":
            raise ValueError("sourceEncoding must be cp437")

        build = _object(data.get("build"), "build")
        warnings = build.get("warnings", False)
        if type(warnings) is not bool:
            raise ValueError("build.warnings must be a boolean")
        run = _object(data.get("run", {}), "run")
        mode = run.get("textMode", DEFAULT_TEXT_MODE)
        if not isinstance(mode, str) or mode not in TEXT_MODES:
            raise ValueError(f"run.textMode must be one of {', '.join(TEXT_MODES)}")

        return ProjectSettings(
            BuildSettings(
                working_directory=_path(root, build.get("workingDirectory", "."), "build.workingDirectory"),
                sources=_paths(root, build.get("sources"), "build.sources", required=True),
                include_directories=_paths(root, build.get("includeDirectories", []), "build.includeDirectories"),
                output=_path(root, build.get("output"), "build.output"),
                warnings=warnings,
            ),
            RunSettings(
                working_directory=_path(root, run.get("workingDirectory", "."), "run.workingDirectory"),
                text_mode=mode,
            ),
        )
    except ValueError as error:
        raise ValueError(f"{file}: {error}") from error
