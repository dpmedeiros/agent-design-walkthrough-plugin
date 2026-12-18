# Design Walkthrough

Develop a software design from an early idea, review an existing design, or walk through delivered behavior for acceptance. Work through one scenario at a time and save questions, decisions, and evidence so you can resume where you stopped.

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

> I want admins to set a default format for team exports. Help me design it one scenario at a time, and pause for questions.

To resume, name the work item and include the log path if you have it. Say “status” for a read-only recap, “next” to continue, or “handoff” to prepare another conversation. To review delivered behavior, ask for a delivery acceptance walkthrough and point to the implementation and checks.

The walkthrough follows your project's review rules. During design, it keeps working decisions in a review log. Ask it to apply settled decisions when you're ready to write or update the design. For a new Tier 2 design, use your project's template or start from the [bundled template](skills/design-walkthrough/assets/templates/tier-2-design.md).

When changing the skill, run the [affected walkthrough scenarios](skills/design-walkthrough/references/validation.md).

## Run an architectural reduction review

Use [Architectural reduction review](skills/architectural-reduction-review/SKILL.md) to find the smallest design that meets current requirements. When you reject a proposal, the skill traces its dependencies and identifies which parts of the design can be removed. Use it during a design walkthrough or on its own, including when repeated fixes warrant reopening an existing design.

In Codex, use `$design-walkthrough:architectural-reduction-review`. In Claude Code, run `/design-walkthrough:architectural-reduction-review`.

## License

This repository is distributed under the [Apache License 2.0](LICENSE).
