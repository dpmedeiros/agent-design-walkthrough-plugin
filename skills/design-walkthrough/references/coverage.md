# Walkthrough coverage

*Adapted and revised for standalone use.*

## Build the agenda

Start with the current requirements, governing design, acceptance criteria and provisional decisions. For each applicable requirement or source section, choose a concrete scenario and track its outcome in the [review log](review-log.md#record-and-save-progress). Internal changes can use local requirements and checks when there is no product requirements document.

Cover who acts, what they select, which defaults apply, who can make the change, and the exact result. Include relevant storage or retention effects, empty results, errors and recovery. For stateful work, cover retries, concurrent changes, cancellation and uncertain completion where they can affect the result. Match each required behavior to an observable check and identify requirements with missing criteria or delivery owners. Scope changes can invalidate coverage in dependent work.

## Choose a design review tier

Follow the project's review rules. When they leave the tier open, classify the change by what it affects and the cost of recovery.

- **Tier 1 · Low impact.** An isolated, easy-to-reverse change that preserves persistence, permissions, public contracts and shared-state guarantees. Review an affected scenario and its checks using the existing sources.
- **Tier 2 · High impact.** The change affects persisted data or migrations, authorization, public contracts, shared-state guarantees or ownership across components, or has costly recovery. Use Tier 2 when the impact is unclear. Prepare a compact design with the changed contracts, failure behavior, decisions and affected acceptance criteria.

When an authorized Tier 1 change has been tested, walk through the affected scenario using the candidate and its results. Show the observed behavior, the guarantees the change needs to preserve, and the checks that support each claim. For example, review a settings button label using the rendered text and a test that opens the settings from that button. Identify any behavior that still needs verification.

Reassess the tier if the scope or known impact changes.

## Scope a design review

Open a consequential review with a concise description of how the affected system works today. Identify the components, dependencies and effective defaults. Include unchanged mechanisms the design relies on or affects. Trace relevant external consumers, integrations and exemptions to the rules that govern them.

Check package inventories and applicable host rules when a proposal leaves current behavior implicit. Use evidence such as configuration, observed behavior or a Git baseline. Support material claims with source references and identify the revisions, versions or local snapshots they cover. Flag anything you could not verify.

When starting from an early idea, confirm the intended outcome with the user. Use the first scenario to uncover open choices, affected interfaces and failure behavior. Mark proposed details and expand the design as those choices are settled.

When a prior review exists, compare the current sources with the scope previously reviewed. In Git, include staged and unstaged changes. Explain each behavior change with its scenario, source and affected criteria. Carry forward unchanged coverage when its evidence and dependencies remain valid. Review new, changed, and unknown prior scope. Summarize meaningful editorial changes at the approval handoff.

For a material design choice, follow the project's reduction procedure or use [Architectural reduction review](../../architectural-reduction-review/SKILL.md) to find the smallest design that meets the requirements. Include retained mechanisms and their relevant dependencies in that review. Record the findings in the walkthrough log and apply edits at the authorized write checkpoint. For work with independently acceptable outcomes, explain the proposed split, prerequisites and delivery order. Leave the scope decision with the user.

When the review needs an upfront design or independent critique, bring a changed success or failure scenario and the affected criteria. Sketch the interface or data change and add a diagram when it clarifies the flow. Keep provisional material in the conversation or ignored log until an [authorized write checkpoint](../SKILL.md#document-synchronization-checkpoints).

When drafting a new Tier 2 design, use the template the user specifies, then the project default if available, then the [bundled Tier 2 template](../assets/templates/tier-2-design.md). Preserve the selected template's section formats and apply the project's formatting rules.

## Recheck dependent coverage

When a decision or a current source changes, trace the affected requirements and artifacts through earlier topics, examples, and acceptance checks. Mark affected answers and coverage `needs-recheck` and return them to the agenda. Preserve stable IDs, independently supported coverage, and unresolved questions. Verify the changed behavior against the current sources and repeat checks whose inputs changed.

## Close the review

In every design synchronization mode, reconcile the entire in-scope design before requesting approval. Compare the current governing documents, examples, and acceptance criteria with all settled decisions and current coverage. Apply remaining edits under the [checkpoint rules](../SKILL.md#document-synchronization-checkpoints). In manual mode, report remaining edits and wait for an explicit request to apply them. If required edits, dependent rechecks, or blocking choices remain, keep approval pending. Resolve jargon, duplicated rules and stale links at the source. Return new choices to the user.

For design, confirm each applicable requirement and criterion was reviewed or validly carried forward and that material choices and approval prerequisites are settled. Apply the [independent critique rules](#independent-design-critique) before requesting or recording approval. Identify remaining implementation checks as planned work.

Before asking for design approval, walk through a use case the user recognizes. Explain in everyday language what they enter or select, how the system responds, and what they see on success or material failure. Say which decisions they still need to make. Identify consequential items the design retains or changes, adds or removes. If an invented example helps, introduce it as hypothetical. Cite the sources and say what is planned, what was observed and what any test verified. Scale the walkthrough to the review tier and the consequences of the choices.

For plugins, address these points where they affect the decision.

- Which skills, tools and hooks ship and which files matter to the user. Name the agents that ship and explain why each exists.
- What runs automatically or on request. Include optional features and their triggers and the effective defaults.
- Which permissions and dependencies the plugin needs. Explain its use of external services and models and the expected costs.
- How a user installs, uses, upgrades and removes the plugin independently. Show what works with the plugin alone and what changes when a relevant companion plugin is installed separately.

For delivery acceptance, match the current implementation and verification evidence to the reviewed requirements and call out any missing or stale results. An empty question queue still leaves uncovered behavior open.

Show the exact governing sections and current evidence before asking for the decision. The person with approval authority decides whether to approve the design or accept delivery.

### Independent design critique

Apply the project's independent review policy. By default, Tier 2 requires an authorized read-only review agent independent of the design author. Give the reviewer the synchronized design, governing requirements, affected acceptance criteria and relevant evidence. Ask them to identify contradictions with requirements, missing coverage and material risks, including failure and recovery. Reuse an independent critique where it still covers the current sources. Have the reviewer recheck scope affected by material changes.

For each material finding, identify the exact source or contract, the triggering condition, the consequence for users or data, and the correction, test or decision needed to resolve it.

Follow the applicable critique limit. Escalate unresolved material findings to the approver with approval pending when the limit is reached. Security reviews retain their own completion criteria. If a required critique cannot be obtained within the authorized scope, report the missing review and keep approval pending. If approval comes in early, present the completed critique and verify that the approval covers the reviewed scope before recording it.

Follow the project's rules for waiving critique. Where the project has no independent review policy, the approver may explicitly waive the default Tier 2 critique.
