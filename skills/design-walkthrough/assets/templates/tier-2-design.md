# [Work item or design title]

<!-- Link the owning work item and the affected requirements and acceptance criteria. -->

## Context & Goal

<!-- State the intended result, who needs it, and which constraints govern the change. -->

## Architecture / Flow

<!-- Show a changed scenario through the affected components. Replace the diagram with the proposed flow. -->

```mermaid
sequenceDiagram
    participant Actor
    participant Owner
    Actor->>Owner: Send the proposed input
    Owner-->>Actor: Return the observable result
```

## Interface & Schema Changes

<!-- Show the changed interface, data shape, or state transition in a fenced block. Include applicable inputs, outputs, permissions, and state effects inside that block. -->

```text
[Describe the changed interface, schema, or state transition.]
```

## Key Decisions & Rejected Alternatives

- [State the chosen option and the requirement or trade-off behind it.]
- [Record a material alternative that was considered and the reason it was rejected.]

## Failure Modes & Rollback

- [Name the trigger, observable result, state effects, and recovery or rollback. Link the planned check.]

## Open Assumptions for Human Review

- [Name an open assumption and the evidence or decision needed to settle it.]
