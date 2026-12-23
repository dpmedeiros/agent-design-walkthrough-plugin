# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This repository is a plugin for both Claude Code and Codex. The product is the Markdown guidance in `skills/`, backed by three Python scripts. There is no build step, linter or CI, so run the checks below locally.

## Commands

The scripts and tests need Python 3 and Git, with no packages to install. The repository has no `.gitignore`, so use `-B` to avoid leaving untracked `__pycache__` directories.

```sh
python3 -B -m unittest discover -s tests                    # all tests
python3 -B -m unittest tests/test_sync_mode.py              # one file
python3 -B -m unittest discover -s tests -k name_substring  # matching tests
claude plugin validate .                                    # Claude Code packaging
```

`claude plugin validate` warns that a root `CLAUDE.md` isn't loaded for people who install the plugin. That is expected, since this file is for maintainers.

The behavioral evals in `evals/` run paid model sessions. Get the user's approval and a budget, then follow `evals/README.md`.

## Architecture

**Two hosts, one source.** `plugin.json` is the portable manifest and holds the Codex interface metadata under `extensions`. `.claude-plugin/plugin.json` is the Claude Code manifest. Both hosts load the same `skills/`, and each skill's `agents/openai.yaml` adds Codex display metadata. Keep the skill guidance usable on both hosts.

**Linked guidance.** `design-walkthrough` runs the interactive review and links into `architectural-reduction-review`, which also runs on its own. Each `SKILL.md` holds what every run needs and points to `references/` for particular cases. These files link to each other by heading anchor, so search for the old anchor across the repository when renaming a heading.

**Scripts settle the deterministic parts.** The skill text tells the agent when to run each script and how to act on the result. All three live in `skills/design-walkthrough/scripts/`. Apart from the root `README.md`, document paths in the table are relative to `skills/design-walkthrough/`.

| Script | Role | Contract documented in |
| --- | --- | --- |
| `sync_mode.py` | Resolves when document edits happen | `SKILL.md`, root `README.md` |
| `check_sources.py` | Compares reviewed sources with the Git index and worktree on resume | `references/review-log.md` |
| `review_record.py` | Validates a retained review record and prints canonical JSON | `references/review-retention.md` |

The scripts leave the reviewed project unmodified. They exit `0` with JSON on success and `2` when the input is invalid or the result can't be trusted. Preserve that behavior, because the skill acts on exit `2`: it pauses automatic edits (`sync_mode.py`), falls back to recorded evidence (`check_sources.py`) or holds the record until its issues are fixed (`review_record.py`). When a script's behavior changes, update its tests and the documents in the table together. `evals/resume-reviewed-sources/case.yaml` also grades the `check_sources.py` command line.

`sync_mode.py` validates the project config in code and doesn't load `assets/schemas/sync-config.schema.json`. Change both when the format changes.

**Separate permissions.** Saving progress, synchronizing documents, retaining a review record, approving a design and authorizing implementation are separate decisions throughout the skills. Preserve that separation when editing.

## Changing the plugin

- Bump `version` in both `plugin.json` and `.claude-plugin/plugin.json` in the same change as any plugin edit.
- For skill text changes, run the affected scenarios in `skills/design-walkthrough/references/validation.md`.
- Users install from `dpmedeiros/agent-plugin-marketplace`, which pins a commit of this repository. A merged change reaches them only after that pin is updated.
- Keep references to private projects out of plugin content.
