# Design Walkthrough

Walk through a software design or delivered behavior one scenario at a time. The walkthrough tracks questions, decisions and acceptance evidence so you can resume a review without reopening settled topics.

## Install in Claude Code

Add this repository as a Claude Code marketplace and install the plugin.

```sh
claude plugin marketplace add dpmedeiros/agent-design-walkthrough-plugin
claude plugin install design-walkthrough@design-walkthrough
```

You can also add the marketplace from a local clone with `claude plugin marketplace add .`. Start a new session in the project you want to review and run `/design-walkthrough:design-walkthrough` with the design or work item.

## Install in Codex

Add this repository as a Codex marketplace and install the plugin.

```sh
codex plugin marketplace add dpmedeiros/agent-design-walkthrough-plugin
codex plugin add design-walkthrough@design-walkthrough
```

You can also add the marketplace from a local clone with `codex plugin marketplace add .`. Open a new Codex conversation in the project you want to review, select the Design Walkthrough skill, and give it the design or work item.

## Start or resume a review

> Walk me through the proposed export design. Start with what happens when the output path already exists, and pause for questions.

To resume, name the work item and include the log path if you have it. Say “status” for a read-only recap, “next” to continue, or “handoff” to prepare another conversation. To review delivered behavior, ask for a delivery acceptance walkthrough and point to the implementation and checks.

The walkthrough follows your project's review rules. During design, it keeps working decisions in a review log. Ask it to apply a settled decision when you want to update the governing documents before closeout.

When changing the skill, run the [affected walkthrough scenarios](skills/design-walkthrough/references/validation.md).

## License

This repository is distributed under the [Apache License 2.0](LICENSE).
