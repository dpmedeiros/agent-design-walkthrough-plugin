# Review log

*Adapted and revised for standalone use.*

## Choose a location

Use one log per work item and phase, with one writer at a time. Follow the project's established location. Otherwise, in a Git worktree, use `.feature-reviews/<item>-<design|acceptance>-review-log.md` when Git already ignores that path. Verify the path with `git check-ignore` before writing. If an ignored location is unavailable, use an authorized scratch directory outside the repository or keep the checkpoint in the conversation. Keep review notes and log paths out of tracked requirements and designs.

## Recheck current sources

On start, identify the governing sources. On resume or after compaction, compare their current identities with the saved checkpoint and recover pending decisions. Reread affected sections when a source changed or the checkpoint lacks enough evidence. For delivery acceptance, include the relevant implementation revision and current test or run evidence. Compare exact source sections, including local edits, additions, and removals. Verify a supplied log belongs to the requested item, phase, and worktree.

Keep unaffected progress and stable question IDs. Mark affected answers and coverage `needs-recheck`, rebuild the [agenda](coverage.md#scope-a-design-review), and replace obsolete actions using the [write conditions](../SKILL.md#document-synchronization-checkpoints). A saved action provides no authorization on its own. Read the active topic, its dependencies and the remaining agenda before retrieving unrelated history.

## Record and save progress

| Section | Contents |
| --- | --- |
| Context | Work item, phase, worktree, relevant local changes, and governing sources or evidence gaps. |
| Checkpoint | Active topic, next action, and time saved. |
| Questions | Stable IDs such as `Q001` and `Q001.1`, original wording, order, state, and supporting evidence. |
| Review items | Stable IDs such as `R001`, covered behavior, findings, selected decisions, open choices, and pending owner edits. |

Reread the checkpoint before writing. When resuming a structured log, retain its field names, original question wording, and unchanged approval and authorization entries as written. Mark an explicit decision as accepted or selected. Record whether the corresponding document changes are pending or synchronized.

Save new questions before investigation, and record decisions or changed coverage as they occur. Save a checkpoint before handoff. Keep partial answers, deferred topics, follow-ups and rechecks pending. Replace working notes with source pointers once the edits are synchronized and the notes are no longer needed to resume.

If the log is missing, reconstruct what the conversation and current sources support and mark the gaps open. If a write fails or the request is read-only, give the unsaved checkpoint in the reply.
