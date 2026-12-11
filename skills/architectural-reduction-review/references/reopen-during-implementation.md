# Reopen the design during implementation

Reopen the design when a fix exposes another failure in the same operation, or when keeping that operation requires a new layer of validation or recovery. Before assigning another fix, identify the behavior the user needs and the assumption the fixes share. Consider replacing or removing the existing operation. Compare alternatives against the original requirements and the failures earlier fixes prevent. Use the smallest check that distinguishes the alternatives.

If a finding applies to only part of the change, check whether the rest can satisfy its requirements and be verified independently. Recommend splitting when that lets the other work proceed. Record the open finding and the evidence needed to resolve it with the work it affects.

If another round leaves the same outcome open and the work keeps growing, report the attempts, elapsed time, evidence and recommended change of direction before another full review. Reuse checks and authorization that still apply. Proceed with a simpler design within the agreed scope and follow the project's approval requirements. Bring any change to required behavior to the user before implementing it. Run the required release checks on the selected candidate.

Review the alternatives with [Review the design](../SKILL.md#review-the-design), and record the outcome per [Record and reconcile the findings](../SKILL.md#record-and-reconcile-the-findings).
