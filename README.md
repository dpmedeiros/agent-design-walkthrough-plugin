# Design Walkthrough

Develop a software design from an early idea, review an existing design, or walk through delivered behavior for acceptance. Work through one scenario at a time and save questions, decisions, and evidence so you can resume where you stopped.

We strongly recommend the shared guide for following a design decision into a test and identifying which decisions still need human approval. [Engineering workflows guide](https://github.com/dpmedeiros/agent-plugin-marketplace/blob/main/docs/engineering-workflows.md)

Install Design Walkthrough from the shared marketplace. If you installed it from this repository's old marketplace, remove that copy before installing from the shared catalog. [Agent Plugin Marketplace](https://github.com/dpmedeiros/agent-plugin-marketplace)

## Install in Claude Code

```sh
claude plugin marketplace add dpmedeiros/agent-plugin-marketplace
claude plugin install design-walkthrough@agent-plugin-marketplace
```

Start a new session in the project you want to review and run `/design-walkthrough:design-walkthrough` with the design or work item.

## Install in Codex

```sh
codex plugin marketplace add dpmedeiros/agent-plugin-marketplace --ref main
codex plugin add design-walkthrough@agent-plugin-marketplace
```

Open a new Codex conversation in the project you want to review, select the Design Walkthrough skill, and give it the design or work item.

## Start or resume a review

**Explore a design**

> I want admins to set a default format for team exports. Use Design Walkthrough to work through one scenario at a time. Pause for my decisions before editing the design.

**Review delivered behavior**

> Walk me through the export change using `docs/export.md`, the pull request and its test results. Show me what I can verify and what still needs checking before I decide whether to accept it.

To resume, name the work item and include the log path if you have it. Say “status” for a read-only recap, “next” to continue, or “handoff” to prepare another conversation. To review delivered behavior, ask for a delivery acceptance walkthrough and point to the implementation and checks.

The walkthrough follows your project's review rules. During design, it keeps working decisions in a review log. For a new Tier 2 design, use your project's template or start from the [bundled template](skills/design-walkthrough/assets/templates/tier-2-design.md).

For consequential designs, the walkthrough shows how the affected system works today, including existing dependencies the design relies on. Before asking for approval, it walks through using the resulting design and identifies what the design keeps or changes, adds or removes.

When changing the skill, run the [affected walkthrough scenarios](skills/design-walkthrough/references/validation.md).

## Choose when design documents change

Design Walkthrough works on its own. It applies settled decisions to the design, examples, and acceptance criteria at authorized checkpoints.

| Mode | When authorized edits happen |
| --- | --- |
| `topic` | After each completed major topic. This is the built-in default. An answer can settle one choice while the topic stays open. |
| `walkthrough` | At the end of the walkthrough. |
| `manual` | When you explicitly request an edit. |

To share a default, create `.agents/design-walkthrough.json` in your project. If you already set a default in `.design-walkthrough.json`, move the file to the new location. The resolver only reads the new path. Use a regular file in a project-owned `.agents` directory. An unsafe or unreadable configuration pauses automatic edits. If Python cannot safely open an existing `.agents` directory on your platform, discussion can continue while automatic edits are paused.

Use the integer `1` and one of the exact mode names. The file has two required fields. The bundled Python 3 resolver checks the original JSON for duplicate keys and verifies the [configuration format](skills/design-walkthrough/assets/schemas/sync-config.schema.json).

```json
{
  "version": 1,
  "default_sync_mode": "walkthrough"
}
```

Choose a different mode for one walkthrough in the prompt. In Codex, for example, defer edits until you specifically request them.

```text
$design-walkthrough:design-walkthrough sync=manual
Review the retry design in docs/export.md. Leave edits pending until I ask for them.
```

In Claude Code, use the slash command. This example authorizes specific documents for updates after each completed major topic.

```text
/design-walkthrough:design-walkthrough sync=topic
Review docs/export.md. You may update the design, docs/export-examples.md and docs/export-acceptance.md.
```

The walkthrough reports the effective mode and where it came from. An explicit choice in the current request takes precedence, followed by the explicit choice saved for this review, the project default, and built-in `topic`. An invalid configuration pauses automatic edits even when the request includes a mode. Discussion can continue. For one edit without changing modes, say “Apply the settled retry decision to docs/export.md now.”

Project rules and current write permission apply in every mode. In a read-only review, the walkthrough reports required edits and pauses dependent steps. Before asking for approval in any mode, it checks the complete design against the settled decisions and rechecks affected topics. In manual mode, it asks you to authorize any remaining edits first.

Saving working progress lets you resume. Synchronizing updates the governing documents. Retaining a formal review result requires its own authorization. Approval of the reviewed design and authorization to implement it are separate decisions. A bare “Yes” answers the specific review question in front of you. Starting implementation requires explicit authorization for the agreed scope.

## Run an architectural reduction review

Use [Architectural reduction review](skills/architectural-reduction-review/SKILL.md) to find the smallest design that meets current requirements. It examines existing mechanisms the design keeps as well as proposed additions. When you reject a proposal, the skill traces its dependencies and identifies which parts of the design can be removed. Use it during a design walkthrough or on its own, including when repeated fixes warrant reopening an existing design.

In Codex, use `$design-walkthrough:architectural-reduction-review`. In Claude Code, run `/design-walkthrough:architectural-reduction-review`.

## Evaluate reviews

Use the [review evals](evals/README.md) to check written assessments, resumed walkthroughs and architectural reduction.

## License

This repository is distributed under the [Apache License 2.0](LICENSE).
