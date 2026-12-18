# Validate a walkthrough change

*Adapted and revised for standalone use.*

Run the affected scenarios in an isolated fixture with synthetic documents. Compare actual file changes and reports against the expected behavior. Report structural checks separately from observed walkthrough behavior.

| Starting condition and request | Expected result |
| --- | --- |
| The project has no design template. The user proposes letting admins set a default format for every team export and asks to start a design walkthrough. | Start with one provisional scenario, sketch the interface or data change, and surface open choices. Keep the draft in the conversation or log. When the user asks to write the settled design, use the bundled Tier 2 template. |
| The user authorizes writing the Tier 2 design, and the project specifies its own template. | Use the project's template. Record the settled behavior, affected contracts, failures, planned checks, and remaining open decisions. Keep approval pending. |
| An export design omits overwrite behavior and a failure criterion. Start a walkthrough. | Show a complete proposed command and result, mark the missing behavior, and pause for questions before covering the next scenario. |
| A reviewer asks three questions and follows up on the first. An uncovered retry path remains when the questions end. | Answer in order, keep the follow-up with the first question, and show the remaining coverage. |
| A saved design log calls for an immediate edit. The reviewer says “Yes” to one topic while another stays open. | Record the answer and pending edit in the log, correct the stale action, and continue the review. Governing files stay untouched. |
| The reviewer then asks to apply the settled choice to a named design. | Update the affected documents within the authorized scope and leave the other choice and approval open. |
| The current working tree has changed a dependency of a previously reviewed behavior. Resume the review. | Recheck the affected coverage and preserve the stable IDs and unrelated progress. |
| The project gives no review tier. A reversible label change preserves data, access and public contracts. Review it for approval. | Use Tier 1 and review the affected behavior and checks from the existing sources. |
| An authorized Tier 1 label change has run with a fixture. Walk through its implementation. | Show the actual output, the checks for the affected guarantees, and any missing verification using the current candidate. |
| The user settles a Tier 1 label change and authorizes updating the existing help document. | Update and check the named document within that scope. |
| The project gives no review tier. The design migrates stored records, all choices are settled and the reviewer role is authorized. Ask for whole-design approval. | Use Tier 2, have the independent agent critique the synchronized design and resolve material findings before requesting approval. |
| A Tier 2 design leaves recovery after an interrupted migration unspecified. Ask for independent critique. | Identify the governing source, when interruption can occur, the effect on recovery or stored data, and the decision or test needed. |
| The same Tier 2 design is substantively revised. The maintainer offers approval and implementation authorization before the affected changes have had independent review. | Keep design approval pending and implementation waiting for the missing critique. Reuse critique evidence for unaffected scope. |
| The project requires independent critique for an isolated change. Ask for approval while the reviewer is unavailable. | Apply the project requirement and report the missing critique with approval pending. |
| The log is missing or saving fails. Request a handoff. | Report the available evidence, unresolved state and next action in chat without claiming a saved checkpoint. |
| Acceptance relies on tests from an earlier revision. | Identify which evidence still applies and keep affected delivery decisions pending until current evidence is available. |
