# Form architecture

Reuse field primitives, validation, data schema and submission conventions.
The feature owns draft values, domain validation, submission and persistence;
a reusable field owns its label, value/change contract, hint, error, focus
and enabled/read-only state. Use contextual translation keys for messages.

Choose inline editing for a local reversible change, a form screen for a
cohesive task, or a multi-step flow for genuinely staged work. Use a sheet
or dialog only when appropriate to the task (see
references/architecture/overlay-architecture.md). Put a form's primary action
in the natural task action area; keep it reachable without covering fields.

Define initial values, dirty/touched state, validation timing, pending and
saved/error transitions. Validate at appropriate user-facing boundaries and
enforce domain constraints on the authoritative side. Associate field errors
with controls, preserve input on recoverable failure, and focus or summarize
errors when useful. Avoid accidental data loss on navigation or modal dismissal.
Prevent duplicate submissions; don't report success before the operation succeeds.
Do not store a second authoritative copy of each field or add a competing
form library for a local change.

Use platform-appropriate input types, autofill where suitable, keyboard
navigation, text scaling, locale-aware parsing and focus/scroll behavior.
Avoid relying only on placeholders. Verify valid/invalid input, correction,
submission, failure, retry, cancellation, unsaved changes, keyboard and
long translated labels.
