"""Compare selected files in a Git worktree with a reviewed commit without writing files."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


DIFF_OPTIONS = (
    "--name-status", "-z", "--no-renames", "--no-ext-diff", "--no-textconv", "--ignore-submodules=dirty",
)


def git_output(*args: str, exit_codes: tuple[int, ...] = (0,)) -> bytes:
    # Local Git environment overrides can point commands at a different worktree or index.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env["GIT_NO_LAZY_FETCH"] = "1"
    result = subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", "--literal-pathspecs", "-c", "core.fsmonitor=false",
         *args],
        env=env,
        capture_output=True,
    )
    if result.returncode not in exit_codes or result.stderr:
        detail = os.fsdecode(result.stderr).strip()
        raise ValueError(f"Git {args[0]} could not complete the check ({detail!r}).")
    return result.stdout


def source_parts(path: str) -> list[str]:
    parts = path.split("/")
    if Path(path).anchor or any(part.casefold() in ("", ".", "..", ".git") for part in parts):
        raise ValueError(f"Expected a repository-relative file path, got {path!r}.")
    return parts


def nul_fields(output: bytes) -> list[str]:
    if not output:
        return []
    if not output.endswith(b"\0"):
        raise ValueError("Git returned an incomplete path listing.")
    return [os.fsdecode(field) for field in output[:-1].split(b"\0")]


def reject_external_filters(paths: list[str]) -> None:
    attributes = nul_fields(git_output("check-attr", "-z", "filter", "--", *paths))
    if len(attributes) != len(paths) * 3:
        raise ValueError("Git returned an unexpected filter listing.")

    for driver in dict.fromkeys(attributes[2::3]):
        clean = git_output("config", "--null", "--get", f"filter.{driver}.clean", exit_codes=(0, 1))
        process = git_output("config", "--null", "--get", f"filter.{driver}.process", exit_codes=(0, 1))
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


def reject_reviewed_gitlinks(commit: str, paths: set[str]) -> None:
    for record in nul_fields(git_output("ls-tree", "-r", "-z", commit)):
        metadata, path = record.split("\t", 1)
        mode, _, _ = metadata.split()
        if path in paths and mode == "160000":
            raise ValueError(f"Check sources in the submodule's own worktree: {path!r}.")


def index_entries(sources: dict[str, list[str]], parents: set[str]) -> dict[str, tuple[str, str]]:
    entries = {}
    for record in nul_fields(git_output("ls-files", "--stage", "-z")):
        metadata, path = record.split("\t", 1)
        if path not in sources and path not in parents:
            continue
        mode, oid, stage = metadata.split()
        if mode == "160000":
            raise ValueError(f"Check sources in the submodule's own worktree: {path!r}.")
        if path in parents or stage != "0" or path in entries or mode not in ("100644", "100755", "120000"):
            raise ValueError(f"Source has an unsupported or ambiguous Git index entry: {path!r}.")
        entries[path] = mode, oid
    return entries


def file_version(info: os.stat_result) -> tuple[int, ...]:
    return info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def index_path() -> Path:
    output = git_output("rev-parse", "--path-format=absolute", "--git-path", "index")
    path = Path(os.fsdecode(output[:-1]))
    if not output.endswith(b"\n") or not path.is_absolute():
        raise ValueError("Git did not return an absolute index path.")
    return path


def index_version(path: Path) -> tuple[int, ...] | None:
    try:
        info = path.lstat()
    except FileNotFoundError:
        info = None
    if info is not None and not stat.S_ISREG(info.st_mode):
        raise ValueError("Expected a regular Git index file.")

    # Even a read-only Git command can refresh a split index's shared file.
    with os.scandir(path.parent) as metadata:
        if any(entry.name.startswith("sharedindex.") for entry in metadata):
            raise ValueError("Shared index files are present beside the Git index.")
    return file_version(info) if info is not None else None


def check_worktree_source(
    root_fd: int, parts: list[str], entry: tuple[str, str] | None, object_format: str, trust_filemode: bool,
) -> tuple[bool, str | None]:
    path = "/".join(parts)
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as directories:
        ancestors = []
        parent_fd = root_fd
        try:
            for part in parts[:-1]:
                directory = os.open(part, directory_flags, dir_fd=parent_fd)
                directories.callback(os.close, directory)
                ancestors.append((parent_fd, part, os.fstat(directory)))
                parent_fd = directory
            name = parts[-1]
            before = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            return False, "D" if entry else None

        def verify_path() -> None:
            for parent, part, original in ancestors:
                current = os.stat(part, dir_fd=parent, follow_symlinks=False)
                if not os.path.samestat(current, original):
                    raise ValueError(f"Source directory changed during the check: {path!r}.")
            current = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
            if file_version(current) != file_version(before):
                raise ValueError(f"Source changed during the check: {path!r}.")

        link = stat.S_ISLNK(before.st_mode)
        if not (link or stat.S_ISREG(before.st_mode)):
            raise ValueError(f"Expected a regular file or symbolic link at {path!r}.")

        verify_path()
        if entry is None:
            return True, None
        mode, oid = entry
        if link != (mode == "120000"):
            return True, "T"
        if not link and trust_filemode and bool(before.st_mode & stat.S_IXUSR) != (mode == "100755"):
            return True, "M"

        # Git blob IDs include a header with the byte length. Hash raw bytes so
        # worktree attributes cannot invoke a clean or process filter.
        if link:
            target = os.fsencode(os.readlink(name, dir_fd=parent_fd))
            digest = hashlib.new(object_format, f"blob {len(target)}\0".encode("ascii"))
            digest.update(target)
        else:
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(name, flags, dir_fd=parent_fd), "rb") as source:
                if file_version(os.fstat(source.fileno())) != file_version(before):
                    raise ValueError(f"Source changed before it could be read: {path!r}.")
                verify_path()
                digest = hashlib.new(object_format, f"blob {before.st_size}\0".encode("ascii"))
                for chunk in iter(lambda: source.read(65536), b""):
                    digest.update(chunk)
                if file_version(os.fstat(source.fileno())) != file_version(before):
                    raise ValueError(f"Source changed while it was being read: {path!r}.")
        verify_path()
        return True, "M" if digest.hexdigest() != oid else None


def compare_sources(reviewed_commit: str, paths: list[str]) -> dict[str, object]:
    if git_output("rev-parse", "--is-inside-work-tree", "--show-prefix") != b"true\n\n":
        raise ValueError("Expected the root of a Git worktree.")
    index = index_path()
    before = index_version(index)

    commit = git_output("rev-parse", "--verify", "--end-of-options", f"{reviewed_commit}^{{commit}}")
    commit = commit.decode("ascii").strip()
    sources = {path: source_parts(path) for path in dict.fromkeys(paths)}
    paths = list(sources)
    # A pathspec below a gitlink does not report that gitlink.
    parents = {"/".join(parts[:depth]) for parts in sources.values() for depth in range(1, len(parts))}
    reject_reviewed_gitlinks(commit, sources.keys() | parents)
    entries = index_entries(sources, parents)
    reject_external_filters(paths)

    object_format = git_output("rev-parse", "--show-object-format").decode("ascii").strip()
    if object_format not in ("sha1", "sha256"):
        raise ValueError(f"Unsupported Git object format: {object_format!r}.")
    trust_filemode = git_output("config", "--type=bool", "--default=true", "--get", "core.filemode") == b"true\n"
    staged = git_output("diff", "--cached", "--ita-invisible-in-index", *DIFF_OPTIONS, commit, "--", *paths)
    empty_oid = hashlib.new(object_format, b"blob 0\0").hexdigest()
    if any(oid == empty_oid for _, oid in entries.values()):
        # ls-files --stage represents intent-to-add with an empty blob.
        visible = git_output("diff", "--cached", "--ita-visible-in-index", *DIFF_OPTIONS, commit, "--", *paths)
        if visible != staged:
            raise ValueError("A selected source has an intent-to-add index entry.")

    missing = []
    unstaged = []
    with ExitStack() as directory:
        root_fd = os.open(".", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        directory.callback(os.close, root_fd)
        for path, parts in sources.items():
            present, status = check_worktree_source(root_fd, parts, entries.get(path), object_format, trust_filemode)
            if not present:
                missing.append(path)
            if status:
                unstaged.append({"status": status, "path": path})

    untracked = nul_fields(git_output("ls-files", "-z", "--others", "--exclude-standard", "--", *paths))
    ignored = nul_fields(git_output("ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--", *paths))
    if index_path() != index or index_version(index) != before:
        raise ValueError("The Git index changed during the comparison.")
    selected_paths(untracked, paths)
    selected_paths(ignored, paths)
    if sources.keys() - entries.keys() - set(untracked) - set(ignored) - set(missing):
        raise ValueError("Git could not classify all selected worktree sources.")
    return {
        "reviewed_commit": commit,
        "staged": change_entries(staged, paths),
        "unstaged": unstaged,
        "untracked": untracked,
        "ignored": ignored,
        "missing": missing,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--project-root", required=True, type=Path, help="root of the Git worktree under review")
    parser.add_argument("--reviewed-commit", required=True, help="Git revision saved in the checkpoint")
    parser.add_argument("paths", nargs="+", help="repository-relative paths of selected source files")
    args = parser.parse_args()

    try:
        if (
            os.name == "nt"
            or not all(hasattr(os, flag) for flag in ("O_NOFOLLOW", "O_DIRECTORY", "O_NONBLOCK"))
            or not {os.open, os.stat, os.readlink} <= os.supports_dir_fd
            or os.stat not in os.supports_follow_symlinks
        ):
            raise ValueError("This platform lacks the descriptor-relative file access required for a safe comparison.")
        # Keep Git and local reads anchored to the same directory if its original path is replaced.
        os.chdir(args.project_root)
        report = compare_sources(args.reviewed_commit, args.paths)
    except (OSError, ValueError) as error:
        print(f"Could not compare review sources. {error}", file=sys.stderr)
        return 2

    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
