# Implement mode

Start from the approved brief or infer a small, explicit design plan from the
existing application. Inventory existing components, tokens and routing before
adding new dependencies or patterns. Build vertical slices of the primary flow,
then complete states and alternate paths.

Use native controls and semantic markup when appropriate. Wire every meaningful
control. Preserve conventions, existing data behavior and project constraints.
Test build, types and relevant interactions; inspect actual renders in appropriate
viewports and states. Report unavailable checks. Avoid unrequested redesign.

Verify changed components and their consumers; apply the shared architecture and verification gates.

Convert hardcoded input geometry in the affected UI to auto layout using
references/architecture/layout-architecture.md. Match the reference at its
original size and follow references/verification/layout-stress-testing.md
to check reflow before reporting completion.
