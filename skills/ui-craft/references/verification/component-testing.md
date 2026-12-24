# Component and integration verification

Use the project's existing test framework and story/preview infrastructure.
For pure logic/regressions route to references/verification/unit-testing.md;
for repeatable visual comparisons use references/verification/screenshot-testing.md.
Keep this guide focused on component behavior and integration.
Do not introduce Storybook, a new testing library or CI dependency solely for
a minor task. If no infrastructure exists, use appropriate native/manual
verification and disclose limits.

For each changed component or block, choose relevant checks:

1. Render meaningful default and boundary props/data.
2. Exercise keyboard/touch/pointer actions; assert actual effects or emitted
   events, state transitions, focus movement and recovery.
3. Exercise pending, empty, error, disabled and success when applicable.
4. Verify accessible name, role, state, reading order, keyboard operation,
   visible focus and actual contrast.
5. Verify supported theme/locale changes, long strings, scaled text and
   compact/wide layouts. Test language selection and persistence when changed.
6. Check the primary flow and affected consumers of shared changes; inspect actual imports/usage. Measure material performance risk with existing profiling tools; see references/architecture/performance-architecture.md.
7. Inspect actual renders; screenshots complement rather than replace behavior
   tests. Compare equivalent states and viewports.

If Stories, SwiftUI previews, Compose previews or equivalent already exist,
add relevant examples with realistic data and no private assets. Visual snapshots complement these checks; they do not establish behavior.
Prefer tests focused on user-observable behavior over implementation details.
Record command, result, coverage and limitations; never report tests not run.
