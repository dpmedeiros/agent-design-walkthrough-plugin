"""Compare selected files in a Git worktree with a reviewed commit without writing files."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


DIFF_OPTIONS = (
    "--name-status", "-z", "--no-renames", "--no-ext-diff", "--no-textconv", "--ignore-submodules=dirty",
)


def git_output(root: Path, *args: str, exit_codes: tuple[int, ...] = (0,)) -> bytes:
    # Local Git environment overrides can point commands at a different worktree or index.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env["GIT_NO_LAZY_FETCH"] = "1"
    result = subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", "--literal-pathspecs", "-c", "core.fsmonitor=false",
         *args],
        cwd=root,
        env=env,
        capture_output=True,
    )
    if result.returncode not in exit_codes or result.stderr:
        detail = os.fsdecode(result.stderr).strip()
        raise ValueError(f"Git {args[0]} could not complete the check ({detail!r}).")
    return result.stdout


def validate_existing_source(root: Path, path: str) -> None:
    parts = path.split("/")
    if Path(path).anchor or any(part.casefold() in ("", ".", "..", ".git") for part in parts):
        raise ValueError(f"Expected a repository-relative file path, got {path!r}.")
    if os.name == "nt" and ("\\" in path or ":" in path or any(part.endswith((" ", ".")) for part in parts)):
        raise ValueError(f"Use literal repository-relative paths with forward slashes, got {path!r}.")

    current = root
    for part in parts[:-1]:
        current = current / part
        if not stat.S_ISDIR(current.lstat().st_mode):
            raise ValueError(f"Source path crosses a non-directory or symbolic link: {path!r}.")

    mode = (current / parts[-1]).lstat().st_mode
    if not (stat.S_ISREG(mode) or stat.S_ISLNK(mode)):
        raise ValueError(f"Expected a regular file or symbolic link at {path!r}.")


def missing_sources(root: Path, paths: list[str]) -> list[str]:
    missing = []
    for path in paths:
        try:
            validate_existing_source(root, path)
        except FileNotFoundError:
            missing.append(path)
    return missing


def nul_fields(output: bytes) -> list[str]:
    if not output:
        return []
    if not output.endswith(b"\0"):
        raise ValueError("Git returned an incomplete path listing.")
    return [os.fsdecode(field) for field in output[:-1].split(b"\0")]


def require_read_only_filters(root: Path, paths: list[str]) -> None:
    # Git can execute a clean filter even in a name-only worktree diff.
    attributes = nul_fields(git_output(root, "check-attr", "-z", "filter", "--", *paths))
    if len(attributes) != len(paths) * 3:
        raise ValueError("Git returned an unexpected filter listing.")

    for driver in dict.fromkeys(attributes[2::3]):
        clean = git_output(root, "config", "--null", "--get", f"filter.{driver}.clean", exit_codes=(0, 1))
        process = git_output(root, "config", "--null", "--get", f"filter.{driver}.process", exit_codes=(0, 1))
        if clean.strip(b"\0") or process.strip(b"\0"):
            raise ValueError(f"A selected source uses the external Git filter {driver!r}.")


def selected_paths(reported: list[str], paths: list[str]) -> list[str]:
    if set(reported).difference(paths):
        raise ValueError("A selected path matched entries other than the requested file.")
    return reported


def change_entries(output: bytes, paths: list[str]) -> list[dict[str, str]]:
    fields = nul_fields(output)
    statuses = fields[::2]
    reported = selected_paths(fields[1::2], paths)
    if len(statuses) != len(reported) or set(statuses).difference("ADMTU"):
        raise ValueError("Git returned an unsupported change listing.")
    return [{"status": status, "path": path} for status, path in zip(statuses, reported)]


def compare_sources(root: Path, reviewed_commit: str, paths: list[str]) -> dict[str, object]:
    if git_output(root, "rev-parse", "--is-inside-work-tree", "--show-prefix") != b"true\n\n":
        raise ValueError("Expected the root of a Git worktree.")
    commit = git_output(root, "rev-parse", "--verify", "--end-of-options", f"{reviewed_commit}^{{commit}}")
    commit = commit.decode("ascii").strip()
    paths = list(dict.fromkeys(paths))
    missing = missing_sources(root, paths)
    require_read_only_filters(root, paths)

    staged = git_output(root, "diff", "--cached", *DIFF_OPTIONS, commit, "--", *paths)
    unstaged = git_output(root, "diff", *DIFF_OPTIONS, "--", *paths)
    untracked = git_output(root, "ls-files", "-z", "--others", "--exclude-standard", "--", *paths)
    ignored = git_output(root, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--", *paths)
    return {
        "reviewed_commit": commit,
        "staged": change_entries(staged, paths),
        "unstaged": change_entries(unstaged, paths),
        "untracked": selected_paths(nul_fields(untracked), paths),
        "ignored": selected_paths(nul_fields(ignored), paths),
        "missing": missing,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project-root", required=True, type=Path, help="root of the Git worktree under review")
    parser.add_argument("--reviewed-commit", required=True, help="Git revision saved in the checkpoint")
    parser.add_argument("paths", nargs="+", help="repository-relative paths of selected source files")
    args = parser.parse_args()

    try:
        report = compare_sources(args.project_root, args.reviewed_commit, args.paths)
    except (OSError, ValueError) as error:
        print(f"Could not compare review sources. {error}", file=sys.stderr)
        return 2

    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
