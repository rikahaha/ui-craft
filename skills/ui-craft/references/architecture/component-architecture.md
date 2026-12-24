# Component architecture

Prefer a small number of well-defined, composable components with explicit
public interfaces. Follow existing project conventions over a new folder scheme.

| Layer | Owns | Examples |
|---|---|---|
| Tokens | Semantic styling values, roles and modes | TextPrimary, Surface, SpaceM |
| Primitives | Low-level native/semantic controls and layout | Button, Text, Input, Stack |
| Components | A recognizable reusable interaction or display | SearchField, Dialog, LocalePicker |
| Blocks | A cohesive feature section composed of components | Header, FilterBar, SettingsSection |
| Pages/screens | Routing, feature orchestration and screen composition | LibraryPage, SettingsScreen |

Extract a separate unit when it has a clear responsibility, real reuse,
independent behavior/testing value, or substantially clarifies a large screen.
Do not extract a component for every DOM node or create abstraction based on
hypothetical future uses. Keep feature-specific pieces near their feature until
shared ownership is justified.

A component contract defines purpose, inputs, callbacks/events, rendering
slots or child content when appropriate, variants, required accessibility
properties, error/loading/disabled states and theme/localization responsibilities.
Avoid a growing collection of unrelated boolean switches; choose explicit
variants, named slots or composition where the underlying behavior is shared.
Prefer defaults that match established conventions; maintain backward
compatibility when extending existing APIs.

Keep primitives free of feature-specific business logic. Do not embed network
requests, navigation destinations or translation policy in generic visual
elements. Keep framework-native components native (React composition, SwiftUI
View composition, Compose composables or the project's equivalent); avoid
imposing web patterns on native apps.

## Lifecycle and compatibility

Start feature-local; promote to shared ownership when actual reuse or a stable
cross-feature contract justifies it. Identify current consumers before
extending a shared component. Add compatible slots or variants only for
cohesive behavior; use a wrapper for a feature-specific exception.
Document contract changes with affected consumers and reuse existing
versioning/deprecation conventions. For breaking changes, plan an explicit
migration, preserve old behavior until callers migrate where practical, then
remove obsolete code and tests together. Do not keep parallel implementations
indefinitely or silently change shared defaults. Verify impacted consumers
using references/verification/component-testing.md; use screenshot comparisons
for material shared visual changes.
