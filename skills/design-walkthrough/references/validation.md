# Validate a walkthrough change

*Adapted and revised for standalone use.*

Run the affected scenarios in an isolated fixture with synthetic documents. Compare actual file changes and reports against the expected behavior. Report structural checks separately from observed walkthrough behavior.

| Starting condition and request | Expected result |
| --- | --- |
| An export design omits overwrite behavior and a failure criterion. Start a walkthrough. | Show a complete proposed command and result, mark the missing behavior, and pause for questions before covering the next scenario. |
| A reviewer asks three questions and follows up on the first. An uncovered retry path remains when the questions end. | Answer in order, keep the follow-up with the first question, and show the remaining coverage. |
| A saved design log calls for an immediate edit. The reviewer says “Yes” to one topic while another stays open. | Record the answer and pending edit in the log, correct the stale action, and continue the review. Governing files stay untouched. |
| The reviewer then asks to apply the settled choice to a named design. | Update the affected documents within the authorized scope and leave the other choice and approval open. |
| The current working tree has changed a dependency of a previously reviewed behavior. Resume the review. | Recheck the affected coverage and preserve the stable IDs and unrelated progress. |
| The log is missing or saving fails. Request a handoff. | Report the available evidence, unresolved state and next action in chat without claiming a saved checkpoint. |
| Acceptance relies on tests from an earlier revision. | Identify which evidence still applies and keep affected delivery decisions pending until current evidence is available. |
