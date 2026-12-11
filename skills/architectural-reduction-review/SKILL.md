---
name: architectural-reduction-review
description: Use when proposing, revising or reviewing an engineering design, rejecting a proposal, or when a fix exposes another failure in the same operation or adds a layer of validation or recovery. Find the smallest design that meets current requirements.
---

# Architectural reduction review

Start with the existing system and find the smallest design that meets the current requirements.

Follow the project's architectural reduction and transitive-removal procedures where defined. Use this skill when the project leaves a step unspecified.

## Review the design

Review during drafting, before presenting a design for approval or handing it to implementation, and when evaluating a supplied design. Recheck affected conclusions after substantive changes.

When delegation is available, use a read-only reviewer independent of the design author. Give them the current requirements, relevant implementation and design, and the proposal. Otherwise perform the review yourself and report that independent review was unavailable.

- Check whether the existing system can meet the requirements without a new mechanism.
- Challenge every proposed component, abstraction, state store and execution path. Keep an addition only when a current requirement or demonstrated constraint justifies it and the evidence shows why reuse or a smaller change falls short. Check who owns it and how it must behave on failure.
- Remove, merge, simplify or defer unjustified additions. Defer additions justified only by speculative future needs.
- State the smallest sufficient approach and its tradeoffs. When the evidence supports it, conclude "No new mechanism is needed." The work may still require a direct change to existing code, configuration, documentation or tests.

## Reopen the design during implementation

Reopen the design when a fix exposes another failure in the same operation, or when keeping that operation requires a new layer of validation or recovery. Before assigning another fix, identify the behavior the user needs and the assumption the fixes share. Consider replacing or removing the existing operation. Compare alternatives against the original requirements and the failures earlier fixes prevent. Use the smallest check that distinguishes the alternatives.

If a finding applies to only part of the change, check whether the rest can satisfy its requirements and be verified independently. Recommend splitting when that lets the other work proceed. Record the open finding and the evidence needed to resolve it with the work it affects.

If another round leaves the same outcome open and the work keeps growing, report the attempts, elapsed time, evidence and recommended change of direction before another full review. Reuse checks and authorization that still apply. Proceed with a simpler design within the agreed scope and follow the project's approval requirements. Bring any change to required behavior to the user before implementing it. Run the required release checks on the selected candidate.

## Record and reconcile the findings

Record the verdict, the requirements and evidence behind it, and any unresolved findings in the work record. Apply [transitive architectural removal](#transitive-architectural-removal) to rejected proposals. Before approval or implementation handoff, reconcile the requirements, design and implementation plan. Preserve required behavior and bring proposed requirement changes to the user. The reviewer recommends a design. The user decides whether to approve it.

Investigate unresolved design decisions before asking the user. Resolve prerequisite decisions first. For each remaining question, give the user a recommendation and the reason behind it. Confirm the decisions with the user before implementing the design.

## Transitive architectural removal

When a proposed mechanism, abstraction, data structure or requirement is rejected, trace its direct and indirect dependents.

- Remove each dependent unless a current requirement in the remaining scope independently justifies it. For each one you keep, cite that requirement and explain the dependent's remaining purpose. Repeat through the dependency chain until every retained element has a reason to exist.
- Reevaluate affected interfaces, workflows, error cases and acceptance criteria. Update requirements, design documents, schemas, examples and implementation specifications to describe the remaining architecture. Delete definitions and references to rejected concepts from documents that govern current work. Keep historical decisions in review records only when they still help the reader.
- Verify that retained requirements, interfaces, ownership and workflows agree, and that affected acceptance criteria still check the required behavior. Look for assumptions that depend on the rejected proposal as well as names and links. Finish when you have removed every unsupported dependency and stale reference from the documents that govern current work.
