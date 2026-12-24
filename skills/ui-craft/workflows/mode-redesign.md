# Redesign mode

Identify which parts of the current interface work and what causes friction.
Capture baseline evidence where possible, with screen, viewport and state.
Separate visual defects from functional defects and establish a scope.

Prefer high-impact changes to hierarchy, typography, spacing, component
consistency and interaction feedback. Keep existing functionality, data and
navigation unless explicitly authorized to change them. Compare before and
after under equivalent conditions. Verify regressions and report tradeoffs.

Inventory existing blocks and shared APIs before replacing visuals. Prefer recomposition or extension over parallel component copies. Preserve locale selection, theme settings, keyboard behavior and feature state.

Convert hardcoded input geometry in the affected UI to auto layout using
references/architecture/layout-architecture.md. Match the reference at its
original size and follow references/verification/layout-stress-testing.md
to check reflow before reporting completion.
