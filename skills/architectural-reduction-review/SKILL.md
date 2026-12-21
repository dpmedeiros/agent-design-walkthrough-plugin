---
name: architectural-reduction-review
description: Use when proposing, revising or reviewing an engineering design, rejecting a proposal, or when a fix exposes another failure in the same operation or adds a layer of validation or recovery. Find the smallest design that meets current requirements.
---

# Architectural reduction review

Use the project's reduction procedure where defined. Start from the existing system and choose the smallest design that meets current requirements.

## Review the design

1. **Trace the need.** Map requirements to behavior and each material mechanism back to a requirement or demonstrated constraint. Check the defaults, state, execution paths, exemptions and consumers the design retains or changes. Cite the reason for each consequential default or exemption, including any applicable prior approval.
2. **Try a simpler design.** Check whether existing behavior, reuse or a direct change is sufficient. For defined outcomes, check whether deterministic tooling can replace a model call or agent role. For each mechanism the design needs, name its owner and required failure behavior. Explain where a simpler alternative falls short.
3. **Recommend what stays.** Remove, merge or defer anything lacking a current justification. Identify open choices and affected dependencies. Report the smallest sufficient design and its tradeoffs. If existing mechanisms suffice, state that no new mechanism is needed.

Apply this review while drafting and when assessing another proposal. Explain disagreements using requirements and evidence. For consequential designs or where required, give an independent read-only reviewer the requirements, proposed design and identified current sources. Complete the required critique before seeking approval or handing off implementation. One review can cover reduction and design when it applies both sets of criteria to the same candidate and scope. Keep a required gate pending when the critique is unavailable. Recheck affected conclusions after material changes.

## Reopen the design during implementation

When a fix exposes another failure in the same operation, or keeping that operation requires a new layer of validation or recovery, read [Reopen the design](references/reopen-during-implementation.md) before assigning another fix.

## Record and reconcile the findings

Record the verdict, evidence and unresolved findings. Reconcile requirements, design, implementation plan and acceptance checks before requesting approval or handing off implementation. Preserve required behavior. Investigate open choices and their prerequisites, then give the responsible approver the recommendation and tradeoffs. Obtain their decision before implementing the affected design.

## Transitive architectural removal

For each rejected requirement or mechanism, trace its direct and indirect dependents. Remove each one unless a remaining requirement independently justifies it. Record that requirement, owner and purpose for retained dependents. Recheck interfaces, owners, defaults, examples, failure paths and acceptance criteria. Remove governing references to rejected scope and keep any useful history in the review record. Verify that the remaining contracts agree and that their acceptance checks cover the required behavior.
