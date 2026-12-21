"""Exercise checkpoint comparisons in a temporary Git worktree."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECKER = Path(__file__).resolve().parents[1] / "skills/design-walkthrough/scripts/check_sources.py"
SUPPORTS_DESCRIPTOR_ACCESS = (
    os.name != "nt"
    and all(hasattr(os, flag) for flag in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"))
    and {os.open, os.stat, os.readlink} <= os.supports_dir_fd
    and os.stat in os.supports_follow_symlinks
)


@unittest.skipUnless(SUPPORTS_DESCRIPTOR_ACCESS, "requires descriptor-relative file access")
class CheckSourcesTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name) / "review project"
        self.project.mkdir()
        self.git("init", "--quiet", "--template=")
        self.git("config", "user.name", "Review Test")
        self.git("config", "user.email", "review-test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "diff.renames", "true")
        (self.project / "docs").mkdir()
        self.write(".gitignore", "/docs/local.md\n")
        for path in (
            "docs/design [x].md",
            "docs/design x.md",
            "docs/older name.md",
            "docs/scope.md",
            "docs/unchanged.md",
        ):
            self.write(path, "Reviewed content\n")
        self.git("add", "--", ".")
        self.git("commit", "--quiet", "-m", "Record reviewed sources")
        self.reviewed_commit = self.git("rev-parse", "HEAD")

    def git(self, *args, cwd=None):
        return subprocess.run(
            ["git", *args],
            cwd=cwd or self.project,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout.strip()

    def write(self, path, content):
        (self.project / path).write_text(content, encoding="utf-8")

    def snapshot(self):
        files = {}
        for path in self.project.rglob("*"):
            relative = path.relative_to(self.project)
            if path.is_symlink():
                files[relative] = (path.readlink(), path.lstat().st_mtime_ns)
            elif path.is_file():
                files[relative] = (path.read_bytes(), path.stat().st_mtime_ns)
        return files

    def run_checker(
        self, *paths, project_root=None, reviewed_commit=None, driver=(), expected_snapshot=None, env=None,
    ):
        if expected_snapshot is None:
            expected_snapshot = self.snapshot()
        result = subprocess.run(
            [
                sys.executable, "-B", *driver, str(CHECKER),
                "--project-root", str(project_root or self.project),
                "--reviewed-commit", reviewed_commit or self.reviewed_commit,
                "--", *paths,
            ],
            cwd=self.project.parent,
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
        )
        actual_snapshot = self.snapshot()
        self.assertEqual(actual_snapshot.keys(), expected_snapshot.keys())
        for path, expected in expected_snapshot.items():
            self.assertEqual(actual_snapshot[path], expected, f"Unexpected change to {path}")
        return result

    def check_sources(self, *paths, exit_code=0, **options):
        result = self.run_checker(*paths, **options)
        self.assertEqual(result.returncode, exit_code, result.stderr + result.stdout)
        if exit_code == 0:
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr)

    def test_global_trace2_destinations_are_not_written(self):
        config_home = self.project.parent / "config"
        config = config_home / "git/config"
        config.parent.mkdir(parents=True)
        channels = ("normal", "event", "perf")
        destinations = [self.project / ".git" / f"trace-{channel}" for channel in channels]
        for channel, destination in zip(channels, destinations):
            self.git("config", "--file", str(config), f"trace2.{channel}Target", str(destination))
        env = {**os.environ, "XDG_CONFIG_HOME": str(config_home)}

        self.check_sources("docs/unchanged.md", env=env)

        self.assertTrue(all(not destination.exists() for destination in destinations))

    def test_compares_selected_paths_with_the_saved_commit_and_index(self):
        self.write("docs/scope.md", "Committed after review\n")
        self.git("add", "--", "docs/scope.md")
        self.git("commit", "--quiet", "-m", "Update scope after review")
        self.write("docs/scope.md", "Reviewed content\n")

        self.write("docs/design [x].md", "Staged design\n")
        self.write("docs/design x.md", "Unselected staged design\n")
        self.git("--literal-pathspecs", "add", "--", "docs/design [x].md", "docs/design x.md")
        self.write("docs/design [x].md", "Unstaged design\n")
        self.write("docs/design x.md", "Unselected unstaged design\n")
        self.git("mv", "--", "docs/older name.md", "docs/new name.md")
        self.write("docs/new source.md", "Untracked source\n")
        self.write("docs/local.md", "Ignored source\n")
        self.write("docs/unselected.md", "Unselected untracked source\n")

        report = self.check_sources(
            "docs/design [x].md", "docs/scope.md", "docs/unchanged.md",
            "docs/older name.md", "docs/new name.md", "docs/new source.md",
            "docs/local.md", "docs/missing.md", reviewed_commit=self.reviewed_commit[:12],
        )

        self.assertEqual(report["reviewed_commit"], self.reviewed_commit)
        self.assertCountEqual(report["staged"], [
            {"status": "M", "path": "docs/design [x].md"},
            {"status": "M", "path": "docs/scope.md"},
            {"status": "D", "path": "docs/older name.md"},
            {"status": "A", "path": "docs/new name.md"},
        ])
        self.assertCountEqual(report["unstaged"], [
            {"status": "M", "path": "docs/design [x].md"},
            {"status": "M", "path": "docs/scope.md"},
        ])
        self.assertEqual(report["untracked"], ["docs/new source.md"])
        self.assertEqual(report["ignored"], ["docs/local.md"])
        self.assertCountEqual(report["missing"], ["docs/older name.md", "docs/missing.md"])

    def test_unchanged_source_has_empty_change_lists(self):
        report = self.check_sources("docs/unchanged.md", reviewed_commit="HEAD")
        self.assertEqual(report["reviewed_commit"], self.reviewed_commit)
        for field in ("staged", "unstaged", "untracked", "ignored", "missing"):
            self.assertEqual(report[field], [], field)

    def test_unrelated_subtrees_do_not_increase_metadata_output(self):
        statistics = self.project.parent / "git-metadata-bytes.json"
        measure_metadata_output = """
import json
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

statistics = Path(sys.argv[1])
run = subprocess.run
output_bytes = {"ls-tree": 0, "ls-files": 0}

def run_and_measure(command, *args, **kwargs):
    result = run(command, *args, **kwargs)
    for operation in output_bytes:
        if operation in command:
            output_bytes[operation] += len(result.stdout)
    return result

sys.argv = sys.argv[2:]
try:
    with patch.object(subprocess, "run", side_effect=run_and_measure):
        runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    statistics.write_text(json.dumps(output_bytes), encoding="utf-8")
"""
        driver = ("-c", measure_metadata_output, str(statistics))
        path = "docs/unchanged.md"
        baseline = self.check_sources(path, reviewed_commit="HEAD", driver=driver)
        baseline_bytes = json.loads(statistics.read_text(encoding="utf-8"))
        self.assertGreater(sum(baseline_bytes.values()), 0)

        for subtree in ("extras", "docs/extras"):
            (self.project / subtree).mkdir()
            for number in range(20):
                self.write(f"{subtree}/source-{number}.md", "Unrelated source\n")
        self.git("add", "--", "extras", "docs/extras")
        self.git("commit", "--quiet", "-m", "Add unrelated source trees")

        report = self.check_sources(path, reviewed_commit="HEAD", driver=driver)
        self.assertEqual(report.pop("reviewed_commit"), self.git("rev-parse", "HEAD"))
        self.assertEqual(baseline.pop("reviewed_commit"), self.reviewed_commit)
        self.assertEqual(report, baseline)
        self.assertEqual(json.loads(statistics.read_text(encoding="utf-8")), baseline_bytes)

    def test_submodule_source_cannot_be_checked_from_the_parent_worktree(self):
        dependency = self.project.parent / "dependency-origin"
        dependency.mkdir()
        self.git("init", "--quiet", "--template=", cwd=dependency)
        (dependency / "requirements.md").write_text("Dependency requirement\n", encoding="utf-8")
        self.git("add", "--", "requirements.md", cwd=dependency)
        self.git(
            "-c", "user.name=Review Test", "-c", "user.email=review-test@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "Record requirement", cwd=dependency,
        )
        self.git("-c", "protocol.file.allow=always", "submodule", "add", "--quiet", str(dependency), "dependency")
        self.git("commit", "--quiet", "-m", "Add dependency")
        path = "dependency/requirements.md"
        self.write(path, "Changed dependency requirement\n")

        self.check_sources(path, reviewed_commit="HEAD", exit_code=2)

    def test_gitlink_in_reviewed_commit_blocks_a_selected_child_of_its_replacement(self):
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.reviewed_commit},dependency")
        tree = self.git("write-tree")
        reviewed_commit = self.git("commit-tree", tree, "-m", "Review with dependency gitlink")
        self.assertEqual(self.git("ls-tree", reviewed_commit, "dependency").split()[0], "160000")
        self.git("update-index", "--force-remove", "--", "dependency")
        (self.project / "dependency").mkdir()
        path = "dependency/requirements.md"
        self.write(path, "Requirement in the replacement directory\n")
        self.git("add", "--", path)

        self.check_sources(path, reviewed_commit=reviewed_commit, exit_code=2)

    def test_split_index_is_rejected_without_refreshing_shared_index(self):
        self.git("update-index", "--split-index")
        shared_indexes = list((self.project / ".git").glob("sharedindex.*"))
        self.assertTrue(shared_indexes)
        for shared_index in shared_indexes:
            os.utime(shared_index, (1_000_000_000, 1_000_000_000))

        self.check_sources("docs/unchanged.md", exit_code=2)

    def test_activating_split_index_during_check_does_not_refresh_shared_index(self):
        metadata = self.project / ".git"
        index = metadata / "index"
        normal_index = index.read_bytes()
        pending = self.project.parent / "pending-split-index"
        pending.mkdir()
        self.git("update-index", "--split-index")
        shared_indexes = sorted(metadata.glob("sharedindex.*"))
        self.assertTrue(shared_indexes)
        for path in [index, *shared_indexes]:
            path.replace(pending / path.name)
        for path in shared_indexes:
            os.utime(pending / path.name, (1_000_000_000, 1_000_000_000))
        index.write_bytes(normal_index)
        expected_snapshot = self.snapshot()
        for path in pending.iterdir():
            expected_snapshot[(metadata / path.name).relative_to(self.project)] = (
                path.read_bytes(), path.stat().st_mtime_ns,
            )
        activate_before_index_listing = """
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

pending = Path(sys.argv[1])
metadata = Path(sys.argv[2])
run = subprocess.run

def run_with_split_index(command, *args, **kwargs):
    if "ls-files" in command and "--stage" in command:
        for path in sorted(pending.iterdir(), key=lambda entry: entry.name == "index"):
            path.replace(metadata / path.name)
    return run(command, *args, **kwargs)

sys.argv = sys.argv[3:]
with patch.object(subprocess, "run", side_effect=run_with_split_index):
    runpy.run_path(sys.argv[0], run_name="__main__")
"""

        self.check_sources(
            "docs/unchanged.md", exit_code=2,
            driver=("-c", activate_before_index_listing, str(pending), str(metadata)),
            expected_snapshot=expected_snapshot,
        )

        self.assertEqual(list(pending.iterdir()), [], "fixture did not activate the split index")

    def test_files_appearing_between_presence_and_git_listing_are_rejected(self):
        paths = ("docs/appearing.md", "docs/local.md")
        pending = self.project.parent / "appearing-sources"
        pending.mkdir()
        expected_snapshot = self.snapshot()
        for path in map(Path, paths):
            source = pending / path.name
            source.write_text("Source created during comparison\n", encoding="utf-8")
            expected_snapshot[path] = (source.read_bytes(), source.stat().st_mtime_ns)
        create_before_git_listing = """
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

pending = Path(sys.argv[1])
docs = Path(sys.argv[2])
run = subprocess.run

def run_with_new_sources(command, *args, **kwargs):
    if "ls-files" in command and "--others" in command:
        for path in pending.iterdir():
            path.replace(docs / path.name)
    return run(command, *args, **kwargs)

sys.argv = sys.argv[3:]
with patch.object(subprocess, "run", side_effect=run_with_new_sources):
    runpy.run_path(sys.argv[0], run_name="__main__")
"""

        self.check_sources(
            *paths, exit_code=2,
            driver=("-c", create_before_git_listing, str(pending), str(self.project / "docs")),
            expected_snapshot=expected_snapshot,
        )

        self.assertEqual(list(pending.iterdir()), [], "fixture did not create the selected files")

    def test_replacing_index_between_git_reads_cannot_hide_a_change(self):
        path = "docs/scope.md"
        index = self.project / ".git/index"
        replacement = self.project.parent / "replacement-index"
        replacement.write_bytes(index.read_bytes())
        self.write(path, "Changed and staged since review\n")
        self.git("add", "--", path)
        expected_snapshot = self.snapshot()
        expected_snapshot[index.relative_to(self.project)] = (
            replacement.read_bytes(), replacement.stat().st_mtime_ns,
        )
        replace_before_cached_diff = """
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

replacement = Path(sys.argv[1])
index = Path(sys.argv[2])
run = subprocess.run

def run_with_replacement(command, *args, **kwargs):
    if "diff" in command and "--cached" in command and replacement.exists():
        replacement.replace(index)
    return run(command, *args, **kwargs)

sys.argv = sys.argv[3:]
with patch.object(subprocess, "run", side_effect=run_with_replacement):
    runpy.run_path(sys.argv[0], run_name="__main__")
"""
        result = self.run_checker(
            path, driver=("-c", replace_before_cached_diff, str(replacement), str(index)),
            expected_snapshot=expected_snapshot,
        )

        self.assertFalse(replacement.exists(), "fixture did not replace the index")
        self.assertIn(result.returncode, (0, 2), result.stderr)
        if result.returncode == 2:
            self.assertEqual(result.stdout, "")
            self.assertTrue(result.stderr)
        else:
            report = json.loads(result.stdout)
            change = {"status": "M", "path": path}
            self.assertIn((report["staged"], report["unstaged"]), [([change], []), ([], [change])])

    def test_index_flags_cannot_hide_changed_sources(self):
        cases = (
            ("--assume-unchanged", "h", "docs/scope.md"),
            ("--skip-worktree", "S", "docs/unchanged.md"),
        )
        for flag, tag, path in cases:
            with self.subTest(flag=flag):
                self.git("update-index", flag, "--", path)
                self.assertEqual(self.git("ls-files", "-v", "--", path), f"{tag} {path}")
                self.write(path, "Changed since review\n")

                result = self.run_checker(path)

                self.assertEqual(self.git("ls-files", "-v", "--", path), f"{tag} {path}")
                self.assertIn(result.returncode, (0, 2), result.stderr)
                if result.returncode == 2:
                    self.assertEqual(result.stdout, "")
                    self.assertTrue(result.stderr)
                else:
                    self.assertEqual(json.loads(result.stdout)["unstaged"], [{"status": "M", "path": path}])

    def test_external_clean_filter_is_rejected_without_running_it(self):
        path = "docs/unchanged.md"
        self.git("config", "filter.test-marker.clean", ": > filter-ran && cat")
        self.write(".gitattributes", f"{path} filter=test-marker\n")
        self.write(path, "Changed since review\n")

        self.check_sources(path, exit_code=2)
        self.assertFalse((self.project / "filter-ran").exists())

    def test_a_symlink_is_compared_without_following_its_target(self):
        path = "docs/review source.md"
        source = self.project / path
        try:
            source.symlink_to("unchanged.md")
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"requires symlink creation: {error}")
        self.git("config", "core.symlinks", "true")
        self.git("add", "--", path)
        self.git("commit", "--quiet", "-m", "Record linked source")
        self.write("docs/unchanged.md", "Changed target contents\n")

        report = self.check_sources(path, reviewed_commit="HEAD")
        self.assertEqual(report["unstaged"], [])
        self.assertEqual(report["missing"], [])

        source.unlink()
        source.symlink_to("absent.md")
        self.assertFalse(source.exists())
        report = self.check_sources(path, reviewed_commit="HEAD")
        self.assertEqual(report["unstaged"], [{"status": "M", "path": path}])
        self.assertEqual(report["missing"], [])

    def test_a_selected_path_cannot_traverse_an_intermediate_symlink(self):
        path = "docs/unchanged.md"
        report = self.check_sources(path)
        self.assertEqual(report["unstaged"], [])

        docs = self.project / "docs"
        outside = self.project.parent / "docs outside the worktree"
        docs.rename(outside)
        try:
            docs.symlink_to(outside, target_is_directory=True)
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"requires directory symlink creation: {error}")
        target = outside / "unchanged.md"
        link_info, target_info = docs.lstat(), target.stat()
        outside_contents = target.read_bytes()

        self.check_sources(path, exit_code=2)

        self.assertTrue(os.path.samestat(docs.lstat(), link_info))
        self.assertEqual(docs.readlink(), outside)
        self.assertTrue(os.path.samestat(target.stat(), target_info))
        self.assertEqual(target.read_bytes(), outside_contents)

    def test_rejects_non_worktrees_invalid_revisions_and_unsafe_paths(self):
        with self.subTest(project="outside a worktree"):
            self.check_sources("docs/unchanged.md", project_root=self.project.parent, exit_code=2)
        with self.subTest(project="Git metadata directory"):
            self.check_sources("docs/unchanged.md", project_root=self.project / ".git", exit_code=2)
        for revision in ("absent-checkpoint", "HEAD:docs/unchanged.md"):
            with self.subTest(revision=revision):
                self.check_sources("docs/unchanged.md", reviewed_commit=revision, exit_code=2)
        for path in (str(self.project / "docs/unchanged.md"), "docs/../docs/unchanged.md"):
            with self.subTest(path=path):
                self.check_sources(path, exit_code=2)


@unittest.skipUnless(os.name == "nt", "requires native Windows")
class WindowsCheckSourcesTests(unittest.TestCase):
    def test_reports_unavailable_descriptor_access_before_comparing_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [
                    sys.executable, "-B", str(CHECKER), "--project-root", directory,
                    "--reviewed-commit", "HEAD", "--", "docs/unchanged.md",
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )

        self.assertEqual(result.returncode, 2, result.stderr + result.stdout)
        self.assertEqual(result.stdout, "")
        self.assertIn("descriptor-relative", result.stderr)


if __name__ == "__main__":
    unittest.main()
