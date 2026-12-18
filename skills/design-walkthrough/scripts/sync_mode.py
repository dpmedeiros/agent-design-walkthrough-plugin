"""Resolve a Design Walkthrough's document synchronization mode without writing files."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import stat


CONFIG_DIRECTORY = ".agents"
CONFIG_NAME = "design-walkthrough.json"
CONFIG_PATH = f"{CONFIG_DIRECTORY}/{CONFIG_NAME}"
MODES = ("topic", "walkthrough", "manual")
MODE_MESSAGE = "Expected one of: topic, walkthrough, manual."


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field.")
        result[key] = value
    return result


def open_config_directory(path: Path) -> int | None:
    try:
        if hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY"):
            return os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY)
        entry = path.lstat()
    except FileNotFoundError:
        return None

    if not stat.S_ISDIR(entry.st_mode):
        raise NotADirectoryError("The project configuration directory must be a directory.")
    if not hasattr(os, "O_DIRECTORY"):
        raise NotImplementedError

    # Confirm the path still names the opened directory, even if a link could lead to it.
    directory_fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        opened = os.fstat(directory_fd)
        if not os.path.samestat(entry, opened) or not os.path.samestat(opened, path.lstat()):
            raise OSError("The project configuration directory changed while opening it.")
    except BaseException:
        os.close(directory_fd)
        raise
    return directory_fd


def read_config_file(directory_fd: int) -> dict[str, object] | None:
    if os.lstat not in os.supports_dir_fd:
        raise NotImplementedError

    try:
        entry = os.lstat(CONFIG_NAME, dir_fd=directory_fd)
    except FileNotFoundError:
        return None

    if not stat.S_ISREG(entry.st_mode):
        raise OSError("The project configuration must be a regular file.")
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_NONBLOCK"):
        raise NotImplementedError

    # A link or named pipe could replace the inspected file before open.
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    file_fd = os.open(CONFIG_NAME, flags, dir_fd=directory_fd)
    try:
        opened = os.fstat(file_fd)
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(entry, opened):
            raise OSError("The project configuration changed while opening it.")

        with open(file_fd, encoding="utf-8", closefd=False) as source:
            config = json.load(source, object_pairs_hook=unique_object)
    finally:
        os.close(file_fd)

    if not isinstance(config, dict):
        raise ValueError("The project configuration must be a JSON object.")
    return config


def read_config(project_root: Path) -> dict[str, object] | None:
    if not project_root.is_dir():
        raise NotADirectoryError("The project root must be an accessible directory.")

    directory_fd = open_config_directory(project_root / CONFIG_DIRECTORY)
    if directory_fd is None:
        return None

    try:
        return read_config_file(directory_fd)
    finally:
        os.close(directory_fd)


def config_issues(config: dict[str, object]) -> list[dict[str, str]]:
    issues = []
    version = config.get("version")
    if type(version) is not int or version != 1:
        issues.append({"field": "version", "message": "Expected the JSON integer 1."})
    if config.get("default_sync_mode") not in MODES:
        issues.append({"field": "default_sync_mode", "message": MODE_MESSAGE})
    if config.keys() - {"version", "default_sync_mode"}:
        issues.append({"field": CONFIG_PATH, "message": "Only version and default_sync_mode are supported."})
    return issues


def resolve_mode(project_root: Path, saved_mode: str | None, override: str | None) -> dict[str, object]:
    config = None
    project_default = None
    issues = []
    try:
        config = read_config(project_root)
    except NotImplementedError:
        issues.append({"field": CONFIG_PATH, "message": "This platform cannot safely open the project configuration."})
    except OSError:
        issues.append({
            "field": CONFIG_PATH,
            "message": f"Use a readable regular file at {CONFIG_PATH}. Symbolic links are unsupported.",
        })
    except (ValueError, RecursionError):
        issues.append({"field": CONFIG_PATH, "message": "Expected a UTF-8 JSON object with unique fields."})

    if config is not None:
        issues = config_issues(config)
        if not issues:
            project_default = config["default_sync_mode"]

    for field, selection in (("override", override), ("saved_mode", saved_mode)):
        if selection is not None and selection not in MODES:
            issues.append({"field": field, "message": MODE_MESSAGE})

    if issues:
        return {
            "status": "invalid",
            "mode": None,
            "source": None,
            "project_default": project_default,
            "issues": issues,
        }

    choices = (("override", override), ("saved", saved_mode), ("project", project_default), ("builtin", "topic"))
    source, mode = next((source, mode) for source, mode in choices if mode is not None)
    return {"status": "resolved", "mode": mode, "source": source, "project_default": project_default}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project-root", required=True, type=Path, help="root of the project under review")
    parser.add_argument("--saved-mode", help="explicit mode saved in the working review log")
    parser.add_argument("--override", help="explicit mode requested for this walkthrough")
    args = parser.parse_args()

    result = resolve_mode(args.project_root, args.saved_mode, args.override)
    print(json.dumps(result))
    return 0 if result["status"] == "resolved" else 2


if __name__ == "__main__":
    raise SystemExit(main())
