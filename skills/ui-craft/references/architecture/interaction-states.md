# Interaction states

Inventory the states each control or feature actually requires. Reuse the
existing state model, variants and accessible semantics.

| State | Behavior and verification |
|---|---|
| Default | Clear affordance, accessible name, useful primary action. |
| Hover | Pointer feedback; never make essential information hover-only. |
| Focus | Unobscured visible focus and logical keyboard order. |
| Pressed/selected | Distinguish transient press from persistent selection; provide semantic state. |
| Disabled/read-only | Explain restrictions where useful; ensure appropriate semantics and no accidental activation. |
| Pending | Communicate progress, prevent unsafe duplicate operations, preserve input. |
| Success | Confirm meaningful completion; keep context and offer relevant next action. |
| Error | Describe the problem, associate errors with fields, preserve values and enable recovery. |
| Empty | Explain why there is no content and offer a relevant next step when useful. |
| Partial/offline | Show available data, freshness and retry behavior where applicable. |

A passive text label does not need a loading or pressed state. Apply states to
the correct owner and avoid false disabled controls. For forms, test valid and
invalid input, submission, focus recovery and repeated requests. For dialogs,
test opening, initial focus, dismissal and restoration. For asynchronous
queries, avoid misleading empty states while loading and handle stale results
or cancellation when relevant.

Match input modality and platform. Support keyboard and assistive technology;
use semantic native controls unless custom behavior is necessary. Avoid
unrequested haptics, sound or motion; respect accessibility preferences and
reduced motion. Never ship controls that look operational but have no action.

## Interaction architecture: action contracts

Choose only relevant operations. Components emit semantic intent; the feature
coordinates validation, mutation, navigation and feedback through existing
services. Avoid changing business behavior during a visual redesign.

| Operation | Required contract when relevant |
| --- | --- |
| Save / submit | Validate, prevent duplicate unsafe submissions, preserve input, acknowledge actual result |
| Delete | Confirmation or undo according to consequence and reversibility; handle failure |
| Refresh | Preserve visible results and position when safe; distinguish refresh from initial load |
| Search | Separate draft from applied query; debounce only when useful, cancel or ignore stale results |
| Pagination | Stable cursor/identity, prevent duplicate requests, end and retry states |
| Edit | Draft ownership, dirty check, exit/cancel semantics and successful persistence |
| Toggle / favorite | One source of truth; reconcile optimistic updates and rollback or retry on failure |
| Reorder | Stable item identity, keyboard-accessible alternative where applicable, persist order and recover on failure |

Use references/architecture/state-management.md for state lifetime,
references/architecture/form-architecture.md for field and submission ownership,
and references/architecture/overlay-architecture.md for presentation decisions.
Verify effects rather than just animations or screenshots.
