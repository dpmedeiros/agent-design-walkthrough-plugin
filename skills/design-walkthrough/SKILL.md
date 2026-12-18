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

Lead with the purpose and the first concrete scenario. On resume, recap the active topic and continue from the verified checkpoint. Then show the work item, phase, log path if available, and actions. Define unfamiliar terms, give complete commands with sample results when relevant, and label proposed or unspecified behavior. Run demonstrations within the user's authorized data and write scope.

## Discuss one topic at a time

Walk through a scenario and pause for questions before discussing its findings. Quote and answer the current question directly. Preserve the user's order, settle follow-ups first, and answer one question per turn by default. When asked to batch, group independent questions in order and resolve prerequisites before dependent choices. Give a recap on request using the available evidence.

Trace requirements through the affected interfaces, owners, consumers, and failure paths before proposing a change. Resolve details already determined by the sources. For an open choice, give a recommendation, its consequence, and the exact source it would change. Pursue substantial independent investigation with a read-only reviewer when delegation is authorized and available. Give the reviewer the exact question, relevant sources and settled decisions, and reuse their findings while the evidence stays current.

Update the [log](references/review-log.md#record-and-save-progress) when the discussion changes a decision, question or coverage, or before handing off. Record rejections immediately and remove unsupported dependents from the active proposal. Save an unresolved question before investigation could interrupt the review. After follow-ups, show the remaining questions and uncovered behavior, saying when either is empty. Keep a settled decision distinct from the document edit it may require.

## Document synchronization checkpoints

Follow the project's checkpoint procedure where it defines when or how to synchronize documents. During design, keep decisions, evidence, sketches, and proposed edits in the review log. By default, reconcile the governing documents together after all in-scope behavior has been reviewed and material choices are settled, before asking for whole-design approval. Flag affected approval as soon as reviewed scope changes. Apply the project's invalidation rules within the authorized scope.

Synchronize early when the user explicitly asks for document edits or authorizes work that will consume the changed contract. For dependent work, reconcile the governing documents before use. “Yes,” “Next,” “Resume,” topic completion, and a handoff alone keep the review in the log. A topic decision leaves document edits, design approval, and implementation authorization pending until authorized. Honor explicit read-only scope throughout.

Draft or update the design with the settled decisions when the write checkpoint authorizes that document. At each write checkpoint, update the owner of each affected rule and trace affected consumers. For a rejected proposal, follow the project's procedure or apply [transitive architectural removal](../architectural-reduction-review/SKILL.md#transitive-architectural-removal). Preserve open decisions. Check the authorized changes together and rerun checks when their inputs change. Keep working notes out of governing documents.

## Handoff and closeout

For handoff, save the log and give its path, the worktree and branch where applicable, relevant local changes, pending edits, and the next question or coverage item. Include a copyable request that names this walkthrough, work item, and phase. The receiving conversation rechecks what it can read.

Use [closeout](references/coverage.md#close-the-review) before requesting design approval or delivery acceptance. Report the exact changed sections, decisions, remaining blockers, and unverified behavior. Record explicit decisions using the project's process. Verify explicit implementation authorization before starting implementation.
