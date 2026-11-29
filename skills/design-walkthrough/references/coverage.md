# Walkthrough coverage

*Adapted and revised for standalone use.*

## Build the agenda

Start with the current requirements, governing design, acceptance criteria and provisional decisions. For each applicable requirement or source section, choose a concrete scenario and track its outcome in the [review log](review-log.md#record-and-save-progress). Internal changes can use local requirements and checks when there is no product requirements document.

Cover who acts, what they select, which defaults apply, who can make the change, and the exact result. Include relevant storage or retention effects, empty results, errors and recovery. For stateful work, cover retries, concurrent changes, cancellation and uncertain completion where they can affect the result. Match each required behavior to an observable check and identify requirements with missing criteria or delivery owners. Scope changes can invalidate coverage in dependent work.

## Scope a design review

Compare the current sources, including staged and unstaged changes, with the exact scope previously reviewed. Explain each behavior change with its scenario, source and affected criteria. Carry forward unchanged coverage when its evidence and dependencies remain valid. Review new, changed, and unknown prior scope. Summarize meaningful editorial changes at the approval handoff.

For a material design choice, test whether the current system can meet the requirement. Trace each proposed component, persistent record and execution path to the requirement it serves. Remove or defer anything without an independent purpose. For work with independently acceptable outcomes, explain the proposed split, prerequisites and delivery order. Leave the scope decision with the user.

When a project requires an upfront design or independent critique, bring the first changed success or failure scenario and the affected criteria. Sketch the interface or data change and add a diagram when it clarifies the flow. Keep provisional material in the conversation or ignored log until an authorized write checkpoint. Complete the project's independent review on the synchronized design, and return unresolved material findings to the user.

## Close the review

Apply [document synchronization](../SKILL.md#document-synchronization-checkpoints). Compare resulting documents with settled decisions and current coverage, and obtain any required review of the resulting design. Resolve jargon, duplicated rules and stale links at the source. Return new choices to the user.

For design, confirm each applicable requirement and criterion was reviewed or validly carried forward and that material choices and approval prerequisites are settled. Identify remaining implementation checks as planned work. For delivery acceptance, match the current implementation and verification evidence to the reviewed requirements and call out any missing or stale results. An empty question queue still leaves uncovered behavior open.

Show the exact governing sections and current evidence before asking for the decision. The person with approval authority decides whether to approve the design or accept delivery.
