---
name: design-walkthrough
description: Run or resume an interactive design or acceptance walkthrough. Use for scenario-by-scenario discussion, decisions and handoff. For a requested written assessment, deliver the assessment directly.
---

# Design walkthrough

Use the project's review and approval rules. Honor the requested format or an explicit waiver those rules allow. Deliver a written assessment directly when requested.

## Open or resume a review

Support `start`, `resume`, `next`, `status`, `handoff`, and `help` in plain language. Bare actions use the active work item and phase. A supplied log can identify both. With no phase specified, use the sole saved phase or start with design if there is no saved review. Ask which phase to open when both are saved. `status` and `help` are read-only, and help needs no work item.

Read the project's governing requirements, design, interfaces and acceptance criteria. For design, [choose the review tier](references/coverage.md#choose-a-design-review-tier). For delivery acceptance, inspect the implementation revision and its verification. Use [coverage](references/coverage.md) to build the agenda.

On resume, [verify the saved checkpoint](references/review-log.md#recheck-current-sources) against current sources. Keep coverage that still applies. Reopen affected topics and keep approval pending for changed scope until rechecked under the project's rules.

On design start, resume or mode change, [resolve synchronization mode](#resolve-the-synchronization-mode) and report its value and source or validation issue. Accept `sync=topic`, `sync=walkthrough`, `sync=manual` or equivalent wording.

Start with a familiar task and walk through the first concrete scenario. In consequential design reviews, first show the [affected system as it works today](references/coverage.md#scope-a-design-review). Label hypotheticals before their details. On resume, recap the active topic and continue from verified progress. Show the work item, phase, log path if available and next actions. Explain unfamiliar terms, give complete commands with sample results where helpful, and label proposed or unspecified behavior. Keep demonstrations within the authorized scope.

## Discuss one topic at a time

Walk through one scenario, then pause for questions before discussing findings. Quote and answer the current question directly. Keep the user's order and settle follow-ups first. When asked to batch, resolve prerequisites before dependent choices and group independent questions. Recap on request.

Trace requirements through the affected interfaces, owners, consumers, and failure paths before proposing a change. Resolve details already determined by the sources. For an open choice, give a recommendation, its consequence, and the exact source it would change. Pursue substantial independent investigation with a read-only reviewer when delegation is authorized and available. Give the reviewer the exact question, relevant sources and settled decisions, and reuse their findings while the evidence stays current.

[Record progress](references/review-log.md#record-and-save-progress) when decisions, questions or coverage change. Record rejections immediately, remove unsupported dependents, and save unresolved questions before investigating. After follow-ups, show which questions and scenarios remain open. Record document synchronization separately from the decision.

## Document synchronization checkpoints

Document synchronization applies settled design decisions to the documents that govern the work. Use the effective mode where project rules leave timing open.

| Mode | When to synchronize |
| --- | --- |
| `topic` (built-in default) | After a completed major topic. |
| `walkthrough` | At the end of the walkthrough, during final reconciliation. |
| `manual` | When explicitly requested, within the requested scope. |

A major topic is a named agenda item. It is complete when its agreed scenarios are covered and the choices needed for that item are settled. Record deferred questions and the scope they leave open. Interpret a bare “Yes” within the exact question it answers. Assent to a topic settles only that choice. “Next,” “Resume,” and handoff leave open choices pending. Topic completion can trigger a checkpoint under existing write authorization.

At each checkpoint, verify that the current user or project authorization covers the edit. Record settled decisions and keep edits pending when authorization is absent or read-only. Hold dependent work until governing contracts are reconciled. Honor required project checkpoints in every mode. Apply one-time edit requests within their scope while preserving the synchronization mode.

At an authorized checkpoint, apply settled decisions to the governing sections and trace changes through affected requirements, interfaces, examples, and acceptance criteria. For a rejected proposal, follow the project's procedure or apply [transitive architectural removal](../architectural-reduction-review/SKILL.md#transitive-architectural-removal). Preserve open decisions and keep working notes in the log. Verify the actual changes together, [recheck affected coverage](references/coverage.md#recheck-dependent-coverage), and report what changed and what remains pending. Flag affected approval as soon as reviewed scope changes and apply the project's invalidation rules within the authorized scope.

### Resolve the synchronization mode

Run the bundled read-only resolver with Python 3. Use absolute paths for the bundled script and the reviewed project root.

```sh
python3 -B "/path/to/design-walkthrough/scripts/sync_mode.py" --project-root "/path/to/project"
```

Add `--override MODE` for the current explicit selection and `--saved-mode MODE` for the explicit selection in this walkthrough's verified log, omitting each option when absent. The resolver checks `.agents/design-walkthrough.json` under the reviewed project root even when either option is supplied. The order is current override, saved selection, project default, then built-in `topic`. A resolved result reports `mode`, `source`, and `project_default`. Save the explicit review selection in [working progress](references/review-log.md#record-and-save-progress).

Rerun the resolver with current inputs before automatic synchronization. An invalid result (exit 2) identifies the issue and leaves the mode unresolved. If validation fails or the resolver is unavailable, report the reason and suspend automatic document edits. Continue discussion within the current scope and report any required checkpoint that remains pending. Mode resolution establishes timing only.

## Handoff and closeout

For handoff, save the log and give its path, the worktree and branch where applicable, relevant local changes, pending edits, and the next question or coverage item. Include a copyable request that names this walkthrough, work item, and phase. The receiving conversation rechecks what it can read.

Use [closeout](references/coverage.md#close-the-review) before requesting design approval or delivery acceptance. Report the exact changed sections, decisions, remaining blockers, and unverified behavior. When the project requires or the user requests a retained design outcome, follow the [retention procedure](references/review-retention.md) for an interim or completed review. Record approval or acceptance as an explicit decision using the project's process. Where a design outcome was retained, the human approval decision cites the exact completed review revision. Require explicit implementation authorization for the agreed scope. A bare “Yes” is insufficient to authorize implementation.
