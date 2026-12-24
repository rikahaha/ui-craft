# Responsive architecture

Adapt to content constraints, not device names or a fixed list of breakpoints.
Reuse the project's breakpoint, container, size class and adaptive shell
conventions. Choose layout changes based on when information and actions no
longer fit; do not duplicate business logic or routes for phone and desktop.
Share content blocks with responsive composition or native adaptive layouts.

| Constraint | Typical adaptation |
| --- | --- |
| Compact | Single-column task, compact header, primary navigation adapted to platform |
| Medium | More columns where content remains readable; contextual panels |
| Wide | Constrained text measure, sidebar or split view where useful |
| Text scaling / keyboard / orientation | Reflow or scroll, preserve controls and focused inputs |

Keep semantic order, selection, route identity and draft state across changes.
Adapt tables, lists, navigation and forms intentionally. Horizontal scroll is
appropriate for intrinsically wide data or intentional media, not clipped
critical controls. Avoid duplicate hidden focusable elements or independent
mobile/desktop data stores. Respect safe areas and keyboard insets.
Verify compact, medium and wide layouts with real data, long labels, zoom or
text scaling, orientation and input methods as applicable. Use
references/architecture/layout-architecture.md for screen/scroll ownership.

Check the containing block as well as the viewport. A desktop sidebar can be
narrower than a phone. Try intermediate widths and reflow at the first point
of collision. Avoid uniformly scaling a fixed canvas or hiding overflow to
make a screenshot fit.
