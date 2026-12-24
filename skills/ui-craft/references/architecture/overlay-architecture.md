# Overlay architecture

Use existing platform presentation, focus and overlay primitives. Pick by
interaction semantics, not appearance.

| Presentation | Use |
| --- | --- |
| Inline message | Field error or local action feedback |
| Toast / snackbar | Nonblocking transient outcome; optional undo |
| Banner | Persistent contextual condition that remains actionable |
| Popover / menu | Anchored, local choices or secondary actions |
| Sheet / drawer | Contextual selection, filters or temporary task |
| Dialog / alert | Consequential decision or attention-required interruption |
| Full-screen modal | Focused complex task requiring dedicated space |

The owning feature supplies content, actions and open state; the presentation
layer owns focus, dismissal, stacking, placement, scroll locking and insets.
Share primitives, not a single global overlay state for unrelated tasks.
Prefer one active modal; allow nested presentations only when the workflow
requires them. Define which layer receives Escape, system Back, outside tap
and gestures. Dismiss the top eligible layer before navigating away. Do not
silently discard an unfinished draft or block every exit.

For modal web overlays, contain focus where required, prevent background
interaction, announce the accessible name and restore focus to a valid trigger
or logical successor. Native platforms should use their established controls
and dismissal semantics. Nonmodal notices must not steal focus; announce
important status, avoid time-limited-only critical messages.
Adapt anchored content to available space; respect keyboard and safe areas.
Verify opening, stacking, explicit and implicit exit, focus restoration,
unsaved changes and accessible recovery.
