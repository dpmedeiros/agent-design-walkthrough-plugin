# Review log

*Adapted and revised for standalone use.*

## Choose a location

Use one log per work item and phase, with one writer at a time. Follow the project's established location. Otherwise, in a Git worktree, use `.feature-reviews/<item>-<design|acceptance>-review-log.md` when Git already ignores that path. Verify the path with `git check-ignore` before writing. If an ignored location is unavailable, use an authorized scratch directory outside the repository or keep the checkpoint in the conversation. Keep review notes and log paths out of tracked requirements and designs.

## Recheck current sources

On start, identify the governing sources. On resume or after compaction, verify the log belongs to the requested item, phase, and worktree. Recover pending decisions and compare the current sources with the saved checkpoint. For delivery acceptance, include the relevant implementation revision and current test or run evidence.

When the checkpoint identifies a Git commit containing the reviewed versions of the local sources, run these read-only checks from the repository root. Verify that the saved commit ID resolves to a commit and set `reviewed_commit` to that ID. Substitute the relevant repository-relative paths for the example paths. Include any sources the current topic now references.

```sh
git --literal-pathspecs diff --cached --name-status "$reviewed_commit" -- docs/requirements.md docs/design.md
git --literal-pathspecs diff --name-status -- docs/requirements.md docs/design.md
git --literal-pathspecs ls-files --others --exclude-standard -- docs/requirements.md docs/design.md
```

The first result compares the reviewed revision with the current index. The second compares the index with the worktree. The third lists nonignored untracked files. Flag newly referenced or missing sources even when the commands show no change. If an ignored local file explicitly governs the review, compare it directly against its recorded evidence. Use the recorded evidence for other sources and mark the comparison unknown when that evidence is unavailable. Reread the exact affected sections and [recheck dependent coverage](coverage.md#recheck-dependent-coverage) before relying on the checkpoint.

Read the active topic, its dependencies and the remaining agenda before retrieving unrelated history. For design, [resolve current synchronization timing](../SKILL.md#resolve-the-synchronization-mode) using any explicit selection saved for this walkthrough. Recheck current project rules and permissions and replace obsolete actions using the [write conditions](../SKILL.md#document-synchronization-checkpoints).

After an interrupted or partial write, compare each intended edit with the actual current files. Record which edits landed, which still need checks, and which remain pending. Reconcile any intervening changes and retry only outstanding, authorized edits. Keep unaffected progress and stable question IDs and [recheck dependent coverage](coverage.md#recheck-dependent-coverage).

## Record and save progress

| Section | Contents |
| --- | --- |
| Context | Work item, phase, worktree, relevant local changes, and governing sources or evidence gaps. |
| Checkpoint | Active topic, next action, time saved, and any explicit synchronization mode selected for this walkthrough. |
| Questions | Stable IDs such as `Q001` and `Q001.1`, original wording, order, state, and supporting evidence. |
| Review items | Stable IDs such as `R001`, covered behavior, dependencies, findings, selected decisions, open choices, and exact sections with pending edits. |

Reread the checkpoint before writing. When resuming a structured log, retain its field names, original question wording, and unchanged approval and authorization entries as written. Record the latest explicit mode choice when the user selects one. Keep inherited defaults as context so the next resolution uses current configuration. Mark an explicit topic decision as accepted or selected. In the answer, record the selected behavior and the constraints and evidence it depends on. Record whether its document changes are pending or synchronized.

Save new questions before investigation, and record decisions or changed coverage as they occur. Save a checkpoint before handoff. Keep partial answers, deferred topics, follow-ups and rechecks pending. Replace working notes with source pointers once the edits are synchronized and the notes are no longer needed to resume.

If the log is missing, reconstruct what the conversation and current sources support and mark the gaps open. If a write fails or the request is read-only, give the unsaved checkpoint in the reply.

For an explicitly authorized record of an interim or completed design outcome, use the [retention procedure](review-retention.md) and keep the working log private.
