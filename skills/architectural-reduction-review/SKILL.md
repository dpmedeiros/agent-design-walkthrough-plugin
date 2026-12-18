---
name: architectural-reduction-review
description: Use when proposing, revising or reviewing an engineering design, rejecting a proposal, or when a fix exposes another failure in the same operation or adds a layer of validation or recovery. Find the smallest design that meets current requirements.
---

# Architectural reduction review

Start with the existing system and find the smallest design that meets the current requirements.

Follow the project's architectural reduction and transitive-removal procedures where defined. Use this skill when the project leaves a step unspecified.

## Review the design

Review during drafting and when evaluating a supplied design. Assess the proposal independently against the problem, constraints and existing system. Explain where you disagree and recommend an approach supported by the evidence. Recheck affected conclusions after substantive changes.

Apply the project's required critique and reduction criteria before requesting approval or handing the design to implementation.

Apply these criteria directly during ordinary drafting. Obtain an independent read-only critique for consequential designs or when the project requires it. Give the reviewer the requirements, proposal and evidence for the current system, with the relevant source revisions or versions. One qualified critique can cover both reduction and design when its candidate, scope and criteria match. If required independent review is unavailable, keep that gate pending.

- Trace each requirement to the behavior and mechanisms that satisfy it. Trace each material mechanism back to a current requirement or demonstrated constraint, including retained components, abstractions, state stores and execution paths. Check the defaults, external consumers and exemptions that affect how they work. Identify what justifies each consequential default or exemption, including any the design retains. A prior approval or explicit maintainer decision can justify retaining it when the decision specifically covers that behavior and still applies.
- Test whether existing behavior, reuse or a direct change can meet the need. Compare model calls and agent roles with deterministic tooling where the result is defined. For each material mechanism the design keeps or adds, record why it belongs, who owns it and how it must behave on failure. Explain why a simpler approach falls short where that choice is material.
- Recommend removing, merging, simplifying or deferring mechanisms with insufficient justification. Defer additions justified only by speculative future needs. Carry unresolved choices into the design review. Include consequential defaults or exemptions that lack their own justification and dependencies that may be affected by removing an existing mechanism.
- State the smallest sufficient approach and its tradeoffs. When the evidence supports it, conclude "No new mechanism is needed." The work may still require a direct change to existing code, configuration, documentation or tests.

## Reopen the design during implementation

When a fix exposes another failure in the same operation, or keeping that operation requires a new layer of validation or recovery, read [Reopen the design](references/reopen-during-implementation.md) before assigning another fix.

## Record and reconcile the findings

Record the verdict, the requirements and evidence behind it, and any unresolved findings in the work record. Apply [transitive architectural removal](#transitive-architectural-removal) to rejected proposals. Before approval or implementation handoff, reconcile the requirements, design and implementation plan. Preserve required behavior and bring proposed requirement changes to the user. The reviewer recommends a design. The user decides whether to approve it.

Investigate unresolved design decisions before asking the user. Resolve prerequisite decisions first. For each remaining question, give the user a recommendation and the reason behind it. Confirm the decisions with the user before implementing the design.

## Transitive architectural removal

When a proposed mechanism, abstraction, data structure or requirement is rejected, trace its direct and indirect dependents.

- Remove each dependent unless a current requirement in the remaining scope independently justifies it. For each one you keep, cite that requirement and explain the dependent's remaining purpose. Repeat through the dependency chain until every retained element has a reason to exist.
- Reevaluate affected interfaces, workflows, error cases and acceptance criteria. Update requirements, design documents, schemas, examples and implementation specifications to describe the remaining architecture. Delete definitions and references to rejected concepts from documents that govern current work. Keep historical decisions in review records only when they still help the reader.
- Verify that retained requirements, interfaces, ownership and workflows agree, and that affected acceptance criteria still check the required behavior. Look for assumptions that depend on the rejected proposal as well as names and links. Finish when you have removed every unsupported dependency and stale reference from the documents that govern current work.
