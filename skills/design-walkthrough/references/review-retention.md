# Retain a design review outcome

Follow the project's retention rules and check current authority for the record, destination, and intended readers before writing. A private working log supports resumption. Document synchronization applies settled decisions under its own write permissions. Retain a review outcome only under authority that covers formal retention, whether during the review or at closeout.

## Select the outcome and destination

Use the project's existing work record or evidence store when it can preserve the exact reviewed revisions and a stable version of the outcome. If no convention exists and project rules permit repository storage, propose a versioned JSON file beside the design, such as `docs/export.review.1.json` for `docs/export.md`. Write the fallback file only with authorization for that path and content.

Record enough for another reviewer to reconstruct the scope and outstanding work from the outcome and its references. Use stable IDs and resolvable revision and section references for requirements, design, and any required critique. Capture the material decisions and their rationale, risk dispositions, and planned verification tied to requirements. Link existing evidence when it carries the necessary facts. Keep underlying reports where project rules require them or where they alone support a necessary fact. Keep private logs, full conversations, and restricted details out of shared records. Check that the intended readers can resolve the permitted references under the project's access and retention rules.

- Use `interim` for authorized retention before closeout. Keep unresolved questions with their blocking status and mark uncovered scenarios, stale coverage, and required rechecks as `open`. Name evidence gaps in the outstanding questions and mark any missing prerequisite as blocking.
- Use `completed` after [closeout checks](coverage.md#close-the-review) establish current coverage, reconciliation, and required critique for the recorded scope. Preserve any nonblocking questions and planned implementation verification. Open scenarios or blocking questions keep the outcome interim.

Preserve earlier retained revisions and issue a new version when the outcome or its reviewed scope changes. If the required evidence is inaccessible or the authorized write fails, report the gap and which retention step remains pending. Read back the exact version after an authorized write.

## Validate the JSON fallback

Use a UTF-8 JSON object with `v` set to the integer `1`, nonblank `project`, `work`, and `id` identifiers, and an `at` timestamp such as `2026-12-10T09:00:00Z` or a timestamp with an explicit numeric offset. Set `state` to `interim` or `completed`. Include each array below. Each entry has a nonblank `id` that is unique within its array. The first three arrays require at least one entry. Use empty arrays for the others when they are inapplicable.

| Array | Fields in addition to `id` |
| --- | --- |
| `requirements` | `revision` for the reviewed requirement and section |
| `design` | `revision` for the reviewed design and section |
| `scenarios` | `result` set to `reviewed` or `open` |
| `decisions` | `decision` and `rationale` |
| `risks` | `disposition` |
| `questions` | `question` and a JSON boolean `blocking` |
| `verification` | Set `requirement` to the exact `id` of an entry in this record's `requirements` array. |
| `critique` | `source` for the applicable critique revision |

All entry fields other than `blocking` are nonblank strings. Run the bundled validator on a candidate JSON record before retaining it. Use absolute paths for the script and candidate.

```sh
python3 -B "/path/to/design-walkthrough/scripts/review_record.py" "/path/to/candidate-review.json"
```

Exit `0` prints the canonical record to standard output with sorted object keys and preserved array order and values. Exit `2` for invalid input prints a JSON diagnostic with `status: invalid` and `issues` containing field paths and messages. The command is read-only. Keep the source available for correction if validation fails. Resolve issues before retaining the candidate. Verify coverage, references, authority, and access through the project process.

## Record the human decision

Use the project's existing approval process. The authorized person records the decision outside the review outcome and cites the exact completed review revision. Review completion establishes the scope and outcome of the review. Approval is the human decision on that scope. Obtain explicit implementation authorization for the agreed scope before starting implementation.
