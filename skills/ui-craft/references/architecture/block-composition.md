# Reusable blocks

A block is a meaningful section assembled from lower-level components. It
represents one task or content group, not merely a box.

## Composition rules

- Give the block one clear responsibility and define reusable input data and
  action events; pages choose placement and wire feature-specific dependencies.
- Reuse existing component APIs, typography, spacing, translation and theme
  infrastructure. Avoid restyling primitives by duplicating markup.
- Pass content/behavior through typed inputs, callbacks, slots or native
  composition. Keep layout and meaningful states inside the block; avoid
  bundling unrelated actions into its public contract.
- If blocks differ in business semantics, keep separate feature wrappers sharing
  primitives rather than one giant block with unrelated variants.
- Preserve accessible reading order, tab/focus order and heading hierarchy.
  Define compact/wide arrangements and real long-content behavior.

Example: a reusable SettingsSection can compose section header, existing rows,
and optional explanatory content. A LocalePicker retains its own accessible
interaction and emits a selection; the page connects it to the actual locale
service. Do not create a separate LanguageSettings page component merely to
duplicate the same selector in onboarding.

Test a block both isolated and in its main screen with populated, empty,
pending and failed data where those states apply. Reuse on a second screen only
when requirements actually match. Report newly extracted blocks and their
consumers.
