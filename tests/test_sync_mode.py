"""Exercise Design Walkthrough's read-only sync-mode resolver in a standalone project."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RESOLVER = Path(__file__).resolve().parents[1] / "skills/design-walkthrough/scripts/sync_mode.py"
CONFIG = ".agents/design-walkthrough.json"


class SyncModeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name)
        self.config = self.project / CONFIG
        self.config.parent.mkdir()
        self.design = self.project / "export.md"
        self.design.write_text("The export can be retried.\n", encoding="utf-8")

    def write_default(self, mode):
        self.config.write_text(json.dumps({"version": 1, "default_sync_mode": mode}), encoding="utf-8")

    def snapshot(self):
        files = {}
        for path in self.project.rglob("*"):
            if path.is_symlink():
                files[path.relative_to(self.project)] = path.readlink()
            elif path.is_dir():
                files[path.relative_to(self.project)] = None
            else:
                files[path.relative_to(self.project)] = path.read_bytes()
        return files

    def resolve(self, *options, exit_code=0, project_root=None, private_text=None, command=(str(RESOLVER),)):
        before = self.snapshot()
        root = self.project if project_root is None else project_root
        result = subprocess.run(
            [sys.executable, *command, "--project-root", str(root), *options],
            cwd=Path(__file__).resolve().parent,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(result.returncode, exit_code, result.stderr + result.stdout)
        self.assertTrue(result.stdout, result.stderr)
        if private_text is not None:
            self.assertNotIn(private_text, result.stdout)
            self.assertNotIn(private_text, result.stderr)
        return json.loads(result.stdout)

    def assert_resolved(self, result, mode, source, project_default):
        self.assertEqual(result["status"], "resolved", result)
        self.assertEqual(result["mode"], mode, result)
        self.assertEqual(result["source"], source, result)
        self.assertEqual(result["project_default"], project_default, result)

    def assert_invalid(self, result, *fields):
        self.assertEqual(result["status"], "invalid", result)
        self.assertIsNone(result.get("mode"), result)
        self.assertTrue(any(issue.get("field") in fields for issue in result["issues"]), result)

    def test_missing_project_configuration_resolves_to_builtin_topic(self):
        nested = self.project / "nested"
        nested_config = nested / CONFIG
        nested_config.parent.mkdir(parents=True)
        nested_config.write_text('{"version": 1, "default_sync_mode": "manual"}', encoding="utf-8")

        self.assert_resolved(self.resolve(), "topic", "builtin", None)
        self.config.parent.rmdir()
        self.assert_resolved(self.resolve("--saved-mode", "manual"), "manual", "saved", None)

    @unittest.skipUnless(hasattr(os, "O_DIRECTORY"), "requires directory-only opens")
    def test_without_nofollow_an_existing_configuration_directory_pauses_before_open(self):
        without_nofollow = """
import os
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

os.__dict__.pop('O_NOFOLLOW', None)
original_open = os.open

def reject_follow_capable_open(path, *args, **kwargs):
    if Path(os.fsdecode(path)).name == '.agents':
        raise AssertionError('attempted a follow-capable open of .agents')
    return original_open(path, *args, **kwargs)

sys.argv = sys.argv[1:]
with patch.object(os, 'open', reject_follow_capable_open):
    runpy.run_path(sys.argv[0], run_name='__main__')
"""
        command = ("-c", without_nofollow, str(RESOLVER))
        with self.subTest(directory="real and empty"):
            self.assert_invalid(self.resolve("--override", "manual", command=command, exit_code=2), CONFIG)

        with self.subTest(directory="symlink to an empty directory"):
            target = self.project / "target"
            self.config.parent.rename(target)
            self.config.parent.symlink_to(target, target_is_directory=True)
            self.assert_invalid(self.resolve("--override", "manual", command=command, exit_code=2), CONFIG)

        with self.subTest(directory="absent"):
            self.config.parent.unlink()
            self.assert_resolved(self.resolve(command=command), "topic", "builtin", None)

    @unittest.skipUnless(
        all(hasattr(os, flag) for flag in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"))
        and {os.open, os.stat} <= os.supports_dir_fd and os.stat in os.supports_follow_symlinks,
        "requires safe directory-relative file inspection",
    )
    def test_supported_directory_relative_inspection_works_without_advertised_lstat(self):
        without_advertised_lstat = """
import os
import runpy
import sys

os.supports_dir_fd.discard(os.lstat)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        command = ("-c", without_advertised_lstat, str(RESOLVER))
        with self.subTest(configuration="missing"):
            self.assert_resolved(self.resolve(command=command), "topic", "builtin", None)

        with self.subTest(configuration="present"):
            self.write_default("walkthrough")
            self.assert_resolved(self.resolve(command=command), "walkthrough", "project", "walkthrough")

    def test_former_root_configuration_is_ignored_even_if_malformed(self):
        former_config = self.project / ".design-walkthrough.json"
        former_config.write_text('{"version": 1, "default_sync_mode": "manual"}', encoding="utf-8")
        self.assert_resolved(self.resolve(), "topic", "builtin", None)

        former_config.write_text("{", encoding="utf-8")
        self.assert_resolved(self.resolve("--override", "manual"), "manual", "override", None)

        self.write_default("walkthrough")
        self.assert_resolved(self.resolve(), "walkthrough", "project", "walkthrough")

    def test_each_exact_project_mode_is_supported(self):
        for mode in ("topic", "walkthrough", "manual"):
            with self.subTest(mode=mode):
                self.write_default(mode)
                self.assert_resolved(self.resolve(), mode, "project", mode)

    def test_saved_selection_beats_project_default_and_explicit_override_beats_both(self):
        self.write_default("walkthrough")
        self.assert_resolved(self.resolve("--saved-mode", "manual"), "manual", "saved", "walkthrough")
        self.assert_resolved(
            self.resolve("--saved-mode", "manual", "--override", "topic"), "topic", "override", "walkthrough",
        )
        self.assert_resolved(self.resolve("--override", "manual"), "manual", "override", "walkthrough")

    def test_invalid_project_configuration_holds_automatic_sync_even_when_overridden(self):
        cases = (
            ("{", (CONFIG,)),
            ('["manual"]', (CONFIG,)),
            ('{"version": 2, "default_sync_mode": "manual"}', ("version",)),
            ('{"version": true, "default_sync_mode": "manual"}', ("version",)),
            ('{"version": "1", "default_sync_mode": "manual"}', ("version",)),
            ('{"version": 1.0, "default_sync_mode": "manual"}', ("version",)),
            ('{"default_sync_mode": "manual"}', ("version",)),
            ('{"version": 1}', ("default_sync_mode",)),
            ('{"version": 1, "default_sync_mode": "Manual"}', ("default_sync_mode",)),
            ('{"version": 1, "default_sync_mode": ["manual"]}', ("default_sync_mode",)),
            ('{"version": 1, "default_sync_mode": "topic", "enroll": true}', ("enroll", CONFIG)),
            ('{"version": 2, "version": 1, "default_sync_mode": "topic"}', ("version", CONFIG)),
        )
        for contents, fields in cases:
            with self.subTest(contents=contents):
                self.config.write_text(contents, encoding="utf-8")
                self.assert_invalid(self.resolve("--saved-mode", "walkthrough", "--override", "manual", exit_code=2), *fields)

    def test_existing_nonfile_configuration_is_an_error(self):
        self.config.mkdir()
        self.assert_invalid(self.resolve(exit_code=2), CONFIG)

    def test_valid_configuration_outside_the_project_cannot_set_the_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            outside_config = Path(directory) / self.config.name
            content = '{"version": 1, "default_sync_mode": "manual"}'
            outside_config.write_text(content, encoding="utf-8")
            self.config.symlink_to(outside_config)

            self.assert_invalid(self.resolve(exit_code=2), CONFIG)
            self.assertEqual(outside_config.read_text(encoding="utf-8"), content)

    def test_symlinked_configuration_directory_is_invalid(self):
        with tempfile.TemporaryDirectory() as directory:
            outside_config = Path(directory) / self.config.name
            content = '{"version": 1, "default_sync_mode": "manual"}'
            outside_config.write_text(content, encoding="utf-8")
            self.config.parent.rmdir()
            self.config.parent.symlink_to(directory, target_is_directory=True)

            self.assert_invalid(self.resolve(exit_code=2), CONFIG)
            self.assertEqual(outside_config.read_text(encoding="utf-8"), content)

            outside_config.unlink()
            self.assert_invalid(self.resolve("--override", "manual", exit_code=2), CONFIG)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFO support")
    def test_configuration_replaced_after_inspection_returns_without_blocking(self):
        self.write_default("manual")
        # Refresh the entry after the CLI has inspected it and before it opens it.
        # Run in a child so a blocking open can be stopped without opening the FIFO.
        replace_after_inspection = """
import os
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

script, project, config_path = sys.argv[1:]
config = Path(config_path)
original_open = os.open

def open_after_replacement(path, *args, **kwargs):
    if Path(path).name == config.name and config.is_file():
        config.unlink()
        os.mkfifo(config)
    return original_open(path, *args, **kwargs)

sys.argv = [script, '--project-root', project]
with patch.object(os, 'open', open_after_replacement):
    runpy.run_path(script, run_name='__main__')
"""
        try:
            result = subprocess.run(
                [sys.executable, "-c", replace_after_inspection, str(RESOLVER), str(self.project), str(self.config)],
                capture_output=True,
                text=True,
                timeout=2,
            )
        except subprocess.TimeoutExpired:
            self.assertTrue(self.config.is_fifo(), "the configuration was never replaced")
            self.fail("the resolver blocked after its inspected configuration was replaced by a FIFO")

        self.assertTrue(self.config.is_fifo(), "the configuration was never replaced")
        self.assertEqual(result.returncode, 2, result.stderr + result.stdout)
        self.assert_invalid(json.loads(result.stdout), CONFIG)

    def test_invalid_configuration_diagnostics_exclude_private_input(self):
        sentinel = "PRIVATE-WALKTHROUGH-8294"
        locator = json.dumps(f"private://vault/{sentinel}")
        cases = (
            ("malformed JSON", f'{{"version": 1, "default_sync_mode": {locator}'),
            ("duplicate private value", f'{{"version": 1, "default_sync_mode": {locator}, "default_sync_mode": "topic"}}'),
            ("duplicate locator as key", f'{{"version": 1, {locator}: 1, {locator}: 2}}'),
        )
        for label, content in cases:
            with self.subTest(case=label):
                self.config.write_text(content, encoding="utf-8")
                report = self.resolve(exit_code=2, private_text=sentinel)
                self.assert_invalid(report, CONFIG, "default_sync_mode")

        missing_root = self.project / sentinel
        report = self.resolve(exit_code=2, project_root=missing_root, private_text=sentinel)
        self.assert_invalid(report, CONFIG)

    def test_invalid_explicit_and_saved_modes_cannot_fall_back_to_project_default(self):
        self.write_default("topic")
        for option, field in (("--override", "override"), ("--saved-mode", "saved_mode")):
            with self.subTest(option=option):
                self.assert_invalid(self.resolve(option, "later", exit_code=2), field)


if __name__ == "__main__":
    unittest.main()
