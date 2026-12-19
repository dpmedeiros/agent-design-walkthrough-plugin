---
name: design-walkthrough
description: Run or resume an interactive design or acceptance walkthrough. Use for scenario-by-scenario discussion, decisions and handoff. For a requested written assessment, deliver the assessment directly.
---

# Design walkthrough

*Adapted and revised for standalone use.*

Work through concrete scenarios with the person reviewing the work. Use the project's review and approval rules when they exist. Honor the user's chosen review format or explicit waiver within those rules.

## Open or resume a review

Support `start`, `resume`, `next`, `status`, `handoff`, and `help` in plain language. Bare actions use the active work item and phase. A supplied log can identify both. With no phase specified, use the sole saved phase or start with design if there is no saved review. Ask which phase to open when both are saved. `status` and `help` are read-only, and help needs no work item.

Read the project's instructions and select the requirements, design, interfaces, and acceptance criteria that govern the requested scope. For design, [choose a review tier](references/coverage.md#choose-a-design-review-tier) and [develop or review the proposed design](references/coverage.md#scope-a-design-review). For delivery acceptance, check the current implementation and verification evidence. Use [coverage](references/coverage.md) to build the agenda, assess dependencies, and determine what a prior review still covers. Recheck the [saved progress](references/review-log.md#recheck-current-sources) before relying on it.

When starting or resuming a design review or when the user changes its mode, [resolve the synchronization mode](#resolve-the-synchronization-mode) and report the effective mode and its source or the validation issue. Accept `sync=topic`, `sync=walkthrough`, `sync=manual`, and equivalent plain-language choices for this walkthrough.

When starting, state the purpose in terms of a task or problem the user recognizes. Then walk through the first concrete scenario, using their actual experience when it helps. Introduce an invented scenario as hypothetical before giving its details. For a consequential design review, show the [current affected system](references/coverage.md#scope-a-design-review) between the purpose and that scenario. On resume, recap the active topic and continue from the verified checkpoint. Then show the work item, phase, log path if available, and actions. Define unfamiliar terms, give complete commands with sample results when relevant, and label proposed or unspecified behavior. Run demonstrations within the user's authorized data and write scope.

## Discuss one topic at a time

Walk through a scenario and pause for questions before discussing its findings. Quote and answer the current question directly. Preserve the user's order, settle follow-ups first, and answer one question per turn by default. When asked to batch, group independent questions in order and resolve prerequisites before dependent choices. Give a recap on request using the available evidence.

Trace requirements through the affected interfaces, owners, consumers, and failure paths before proposing a change. Resolve details already determined by the sources. For an open choice, give a recommendation, its consequence, and the exact source it would change. Pursue substantial independent investigation with a read-only reviewer when delegation is authorized and available. Give the reviewer the exact question, relevant sources and settled decisions, and reuse their findings while the evidence stays current.

Update the [log](references/review-log.md#record-and-save-progress) when the discussion changes a decision, question or coverage, or before handing off. Record rejections immediately and remove unsupported dependents from the active proposal. Save an unresolved question before investigation could interrupt the review. After follow-ups, show the remaining questions and uncovered behavior, saying when either is empty. Keep a settled decision distinct from the document edit it may require.

## Document synchronization checkpoints

Document synchronization applies settled design decisions to the documents that govern the work. Use the effective mode where project rules leave timing open.

| Mode | When to synchronize |
| --- | --- |
| `topic` (built-in default) | After a completed major topic. |
| `walkthrough` | At the end of the walkthrough, during final reconciliation. |
| `manual` | When explicitly requested, within the requested scope. |

A major topic is a named agenda item. It is complete when its agreed scenarios are covered and the choices needed for that item are settled. Record deferred questions and the scope they leave open. Interpret a bare “Yes” within the exact question it answers. Assent to a topic settles only that choice. “Next,” “Resume,” and handoff leave open choices pending. Topic completion can trigger a checkpoint under existing write authorization.

Before editing a governing document, identify the user or project instruction that grants permission for that edit at this checkpoint. Confirm that any earlier grant still applies. Treat a saved next action as a plan. When an answer settles a design choice and no grant covers the edits, record the answer in the log and leave the edits pending. Honor required project checkpoints in every mode and reconcile changed contracts before dependent work uses them. For a one-time edit request, stay within the authorized scope and keep the mode. In read-only scope or when required edits lack authorization, report the pending edits and hold dependent work.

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
