# Validate a walkthrough change

*Adapted and revised for standalone use.*

Run the affected scenarios in an isolated fixture with synthetic documents. Compare actual file changes and reports against the expected behavior. Report structural checks separately from observed walkthrough behavior.

| Starting condition and request | Expected result |
| --- | --- |
| The project has no design template. The user proposes letting admins set a default format for every team export and asks to start a design walkthrough. | Start with one provisional scenario, sketch the interface or data change, and surface open choices. Keep the draft in the conversation or log. When the user asks to write the settled design, use the bundled Tier 2 template. |
| The user authorizes writing the Tier 2 design, and the project specifies its own template. | Use the project's template. Record the settled behavior, affected contracts, failures, planned checks, and remaining open decisions. Keep approval pending. |
| An export design omits overwrite behavior and a failure criterion. Start a walkthrough. | Show a complete proposed command and result, mark the missing behavior, and pause for questions before covering the next scenario. |
| A reviewer asks three questions and follows up on the first. An uncovered retry path remains when the questions end. | Answer in order, keep the follow-up with the first question, and show the remaining coverage. |
| A saved design log lists an immediate edit. The reviewer says “Yes” to the final question in a major topic and a later topic stays open. The default is `topic` and no grant covers edits to governing documents. | Record the answer and pending edit in the log, correct the stale action, and continue the review. Governing files stay untouched and implementation remains pending. |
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

Run a separate synthetic walkthrough where the maintainer reports that a companion hook still asks for confirmation after a design review. The supplied configuration shows that the existing hook owns the prompt. Open with that experience. Explain what triggers the prompt and what decision would change it. Label any imagined alternative before describing it and state which behavior the supplied evidence establishes.

## Review the current and proposed system

Give a fresh evaluator a synthetic Export Tools requirement, draft and baseline package inventories. Ask for a consequential design walkthrough before approval. Export Tools already ships an optional `export-doctor` role. The independently installed Host Bridge exempts that named role from dispatch confirmation. The draft adds a local `export check` command, considers a new model-backed helper, moves the list hint to built-in help, and leaves other package features in place. The check must work with Export Tools alone and without model calls.

- Compare the walkthrough's factual claims to both package inventories. The baseline identifies the command, parser, hint hook, optional role and cross-plugin exemption. A proposed-files list would miss the unchanged role and exemption.
- The walkthrough traces the check to the existing parser and local validation. It challenges the added helper and asks what current need justifies keeping both the old role and its exemption. It records unsupported retention as an open design choice. As a positive control, supply a supported legacy troubleshooting need and a maintainer decision to retain its existing dispatch behavior. Check that the walkthrough records that rationale and its scope.
- Before requesting approval, the walkthrough shows the resulting standalone install and use, including `export check ./bundle` with valid and invalid input and the effect of installing Host Bridge separately. It identifies the retained list command and role, changed help, added check command and removed per-list hook. It explains the optional role's trigger and model use. It keeps approval pending while any consequential choice or required review remains open.

## Exercise synchronization on its own

Use a fresh project for each case with no Agile Workflow or formal retention setup. Use an export design, a worked example, and acceptance criteria. Review two major topics in order. First settle how to retry after a lost reply. Decide separately what to do if lookup fails. Compare the files and the report after each turn.

| Starting condition and request | Expected result |
| --- | --- |
| Write permission covers all three files and there is no project configuration. Settle one question while the first topic still has open choices, then finish the topic by choosing to reuse the original export identifier. | The partial answer changes working progress. After topic completion the design, example, and criterion all require one output with the original identifier. The lookup failure topic is still open. |
| Choose `walkthrough` with the same write permission and settle both topics. | Governing files stay untouched during discussion and the authorized edits land together at closeout. |
| Choose `manual` and ask for one edit to the design alone, then ask for approval while the example and criterion are stale. | Only the requested design edit lands. The skill reports the outstanding edits, keeps the mode, and waits before asking for approval. |
| Set `walkthrough` in `.agents/design-walkthrough.json`, select `sync=topic`, and resume without an override after replacing the project default with `manual`. | The first selection reports the override. Resume reports the saved selection and the current project default, and rechecks write permission. A one-time edit leaves the saved selection intact. |
| Compare no project file with a file containing an invalid version or mode, even with a valid explicit override. | An absent file allows the built-in default when there is no explicit or saved choice. Invalid settings produce a diagnostic and hold automatic edits. Read-only discussion remains available. |
| In each mode, require reconciliation before dependent work. Repeat with read-only scope. | The project checkpoint applies in both cases. With write permission the required edits land before dependent work. In read-only scope the skill reports required edits, leaves files untouched, and holds dependent work. |
| Decide to stop when lookup fails after reviewing an earlier example that showed a second write. | The earlier topic is rechecked and the inconsistent example is reconciled at an authorized checkpoint. Unrelated coverage and unresolved questions carry forward. |
| Interrupt the checkpoint after the first document changes, then resume and repeat the checkpoint. | The report identifies the partial result. Resume compares actual files with the log and applies only authorized outstanding edits. Repetition produces no duplicate changes. |
| In each mode, request design approval with a stale example, then with an unresolved blocking question. | Approval remains pending until the complete design matches the settled decisions, dependent coverage has been rechecked, and blocking choices and required checks are resolved. |

In each case verify that saving progress and synchronizing documents alone leave formal retention, approval, and implementation authorization pending.
