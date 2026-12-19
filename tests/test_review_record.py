"""Exercise validation and canonical output for a Design Walkthrough record."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


VALIDATOR = Path(__file__).resolve().parents[1] / "skills/design-walkthrough/scripts/review_record.py"


class ReviewRecordTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "pending.json"
        self.record = {
            "v": 1,
            "project": "example/export",
            "work": "EX-42",
            "id": "review/design@3",
            "at": "2026-12-10T09:00:00Z",
            "state": "interim",
            "requirements": [{"id": "R7", "revision": "requirements@5#R7"}],
            "design": [{"id": "export-retry", "revision": "design@3#retry"}],
            "scenarios": [{"id": "retry-lost-reply", "result": "reviewed"}, {"id": "failed-lookup", "result": "open"}],
            "decisions": [{"id": "retry-id", "decision": "Reuse the export identifier", "rationale": "A new identifier duplicates the export"}],
            "risks": [{"id": "DUP-2", "disposition": "Look up completed exports"}],
            "questions": [{"id": "Q1", "question": "What happens when lookup fails?", "blocking": True}],
            "verification": [{"id": "retry_lost_reply", "requirement": "R7"}],
            "critique": [{"id": "critique-13", "source": "review/critique@13"}],
        }

    def invoke_validator(self, path, *, exit_code, private_text=None):
        result = subprocess.run(
            [sys.executable, str(VALIDATOR), str(path)],
            cwd=path.parent,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, exit_code, result.stderr + result.stdout)
        self.assertTrue(result.stdout, result.stderr)
        if private_text is not None:
            self.assertNotIn(private_text, result.stdout)
            self.assertNotIn(private_text, result.stderr)
        return result.stdout

    def run_record(self, *, raw=None, exit_code=0, private_text=None):
        contents = json.dumps(self.record) if raw is None else raw
        self.path.write_text(contents, encoding="utf-8")
        output = self.invoke_validator(self.path, exit_code=exit_code, private_text=private_text)
        self.assertEqual(self.path.read_text(encoding="utf-8"), contents)
        self.assertEqual(set(self.path.parent.iterdir()), {self.path})
        return output

    def assert_invalid_report(self, report, *fields):
        self.assertEqual(report["status"], "invalid", report)
        self.assertTrue(
            any(
                issue.get("field") == field or issue.get("field", "").startswith(f"{field}.")
                for issue in report["issues"]
                for field in fields
            ),
            report,
        )

    def assert_invalid(self, *fields, raw=None, private_text=None):
        report = json.loads(self.run_record(raw=raw, exit_code=2, private_text=private_text))
        self.assert_invalid_report(report, *fields)

    def test_interim_record_preserves_open_scenarios_and_blocking_questions(self):
        canonical = self.run_record()
        self.assertEqual(json.loads(canonical), self.record)
        self.assertEqual(self.run_record(raw=json.dumps(self.record, sort_keys=True)), canonical)

    def test_completed_record_can_retain_a_nonblocking_question(self):
        self.record["state"] = "completed"
        self.record["scenarios"][1]["result"] = "reviewed"
        self.record["questions"][0]["blocking"] = False
        self.assertEqual(json.loads(self.run_record()), self.record)

    def test_completed_verification_must_reference_a_declared_requirement(self):
        self.record["state"] = "completed"
        self.record["scenarios"][1]["result"] = "reviewed"
        self.record["questions"][0]["blocking"] = False
        self.record["verification"].append({"id": "lookup_unavailable", "requirement": "R8"})
        self.assert_invalid("verification.1.requirement")

        self.record["requirements"].append({"id": "R8", "revision": "requirements@5#R8"})
        self.assertEqual(json.loads(self.run_record()), self.record)

    def test_completed_record_can_omit_inapplicable_evidence_entries(self):
        self.record["state"] = "completed"
        self.record["scenarios"][1]["result"] = "reviewed"
        for collection in ("questions", "decisions", "risks", "verification", "critique"):
            self.record[collection] = []
        self.assertEqual(json.loads(self.run_record()), self.record)

    def test_completed_record_rejects_open_scenarios_and_blocking_questions_independently(self):
        self.record["state"] = "completed"
        self.record["questions"][0]["blocking"] = False
        self.assert_invalid("scenarios")

        self.record["scenarios"][1]["result"] = "reviewed"
        self.record["questions"][0]["blocking"] = True
        self.assert_invalid("questions")

    def test_unknown_fields_cannot_inject_approval_or_implementation_authority(self):
        self.record["approval"] = {"decision": "approve", "by": "owner-name"}
        self.assert_invalid("approval")

        del self.record["approval"]
        self.record["decisions"][0]["authorized_to_implement"] = True
        self.assert_invalid("decisions.0.authorized_to_implement")

    def test_duplicate_identifiers_and_duplicate_json_fields_are_invalid(self):
        self.record["design"].append({"id": "export-retry", "revision": "design@4#retry"})
        self.assert_invalid("design")

        self.record["design"].pop()
        duplicate_version = json.dumps(self.record).replace('"v": 1', '"v": 2, "v": 1', 1)
        self.assert_invalid("record", "v", raw=duplicate_version)

    def test_malformed_records_receive_a_diagnostic(self):
        for bad_json in ("{", "[]"):
            with self.subTest(raw=bad_json):
                self.assert_invalid("record", raw=bad_json)

    def test_missing_record_diagnostic_excludes_the_private_path(self):
        sentinel = "PRIVATE-REVIEW-PATH-8295"
        missing = self.path.with_name(f"{sentinel}.json")
        output = self.invoke_validator(missing, exit_code=2, private_text=sentinel)
        self.assert_invalid_report(json.loads(output), "record")
        self.assertEqual(list(self.path.parent.iterdir()), [])

    def test_diagnostics_exclude_private_locators_used_as_json_keys(self):
        sentinel = "PRIVATE-REVIEW-KEY-8296"
        locator = f"private://vault/{sentinel}"
        encoded = json.dumps(locator)
        self.assert_invalid("record", raw=f"{{{encoded}: 1, {encoded}: 2}}", private_text=sentinel)

    def test_unknown_record_fields_cannot_echo_private_locators(self):
        sentinel = "PRIVATE-REVIEW-KEY-8296"
        locator = f"private://vault/{sentinel}"
        with self.subTest(location="record"):
            raw = json.dumps({**self.record, locator: "unsupported"})
            self.assert_invalid("record", raw=raw, private_text=sentinel)
        with self.subTest(location="decision"):
            self.record["decisions"][0][locator] = "unsupported"
            self.assert_invalid("record", "decisions.0", private_text=sentinel)

    def test_required_identity_and_closed_formats_are_validated(self):
        cases = (
            ("v", True),
            ("v", "1"),
            ("v", 2),
            ("project", " "),
            ("id", []),
            ("state", "accepted"),
            ("requirements", []),
            ("design", []),
            ("scenarios", []),
            ("at", "2026-02-30T09:00:00Z"),
            ("at", "2026-12-10T09:00:00"),
        )
        for field, value in cases:
            with self.subTest(field=field, value=value):
                self.assert_invalid(field, raw=json.dumps({**self.record, field: value}))

        broken = deepcopy(self.record)
        del broken["design"][0]["revision"]
        self.assert_invalid("design.0.revision", raw=json.dumps(broken))

        self.record["questions"][0]["blocking"] = "false"
        self.assert_invalid("questions.0.blocking")


if __name__ == "__main__":
    unittest.main()
