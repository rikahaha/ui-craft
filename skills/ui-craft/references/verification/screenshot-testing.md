# Screenshot and visual regression testing

Use when layout, shared styling, navigation surfaces, responsive behavior or
rendered states change. A screenshot inspection is evidence of one render;
a regression test compares repeatable captures against a reviewed baseline.
Neither replaces functional or accessibility testing. Reuse the approach in
references/verification/component-testing.md.

## Choose coverage by risk

| Dimension | Representative captures |
| --- | --- |
| Layout | Affected screen or component; high-risk compact and wide sizes |
| Theme | Supported light/dark themes when affected |
| Locale | Default locale plus representative long/CJK/RTL text where supported |
| State | Relevant normal, loading, empty, error, selected/disabled states |
| Shell / overlay | Header/footer, safe areas, keyboard, sheet or dialog when affected |

Capture meaningful combinations, not a Cartesian product. Prefer existing
component stories/previews/fixtures and stable test routes. Exercise the
critical view after changes to a shared component. If keyboard/safe-area or
native rendering cannot be represented by the harness, verify on a suitable
device or simulator and report the limitation.

## Establish repeatability

1. Reuse the project's visual test runner, rendering environment and snapshot
   naming convention. Examples include Playwright screenshot assertions,
   existing Storybook visual tests, XCTest/SnapshotTesting, Roborazzi or
   Compose screenshot tests, and Flutter Golden tests where already supported.
2. Fix viewport/device, theme, locale, test data, time, fonts and animation where
   applicable. Wait for explicit readiness (data, fonts, images, transition),
   not arbitrary delays. Use synthetic data; exclude private content,
   credentials and identifying user/device data from artifacts.
3. Capture the affected visible region or whole screen as appropriate. Preserve
   meaningful text and states; mask only genuinely nondeterministic regions
   with a documented reason. Do not hide areas whose layout is under test.
4. Store approved baselines according to repository conventions. Compare
   current and expected images using the runner's established tolerance;
   inspect actual visual diffs for intended changes and regressions.
5. Fix unintended clipping, overlaps, alignment, contrast, wrapping, safe-area
   or other defects. Re-run the affected comparison and relevant behavior tests.

## Baseline and CI policy

Never regenerate baselines indiscriminately, increase tolerance, skip tests,
mask defects or delete comparisons merely to make CI pass. For intentional
visual changes, review the diff and update only affected baselines; document
the intended differences. A first baseline requires review of the actual
render; it records a starting point, not proof of prior quality. Preserve
unchanged snapshots. Do not claim a visual pass if rendering or comparison
could not run.

Quick: use a focused existing comparison or render check when visually
relevant. Standard: add/update relevant automated screenshot cases for
material visual changes when a harness exists; if none exists, inspect
repeatable captures and propose a minimal setup rather than adding heavy
dependencies without scope. Deep: cover affected shared consumers and
representative screen states, run visual regressions and CI where available.
Keep baseline generation explicit and comparisons repeatable in the existing
CI environment; attach or report expected/actual/diff evidence according to
project privacy rules.
