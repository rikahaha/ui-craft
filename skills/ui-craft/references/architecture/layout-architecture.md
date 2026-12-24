# Layout architecture

Select a screen structure by task, not visual style. Inspect existing shells,
containers, navigation, scroll ownership and content-width conventions first.
Compose existing primitives; these patterns are not mandatory new components.

| Pattern | Structure |
| --- | --- |
| Standard | Header, primary content, optional task actions |
| List | Search/filter region, scrollable collection, optional navigation/action bar |
| Detail | Header or collapsible cover, sections, contextual actions |
| Form | Labeled fields in logical order, validation and submit area |
| Dashboard | Related independent blocks with a meaningful reading order |
| Split view | Master/detail or navigation/content; collapse into meaningful routes when narrow |
| Immersive | Full-bleed task content with reachable exit and relevant controls |

The shell owns safe-area and persistent navigation insets. Each scroll axis
has an intentional owner; nested scrolling is valid only for distinct tasks
such as horizontal media. Reserve space for fixed/sticky elements so content,
focused controls and scroll end remain reachable. Let content determine height;
avoid fixed screen heights that clip long text or keyboard-visible fields.
Use semantic spacing, shared width constraints and existing responsive layout
primitives; visual density and typography belong to Design.

Place actions near their object or in the task action area, not automatically
in every footer. For header, tab and footer semantics use
references/architecture/navigation-architecture.md. For breakpoints and adaptation
use references/architecture/responsive-design.md. Test scroll end, keyboard,
safe areas, wide/narrow arrangements and actual long content when relevant.

## Convert hardcoded input to auto layout

Treat a supplied frame as one sample of the intended result. Apply this
conversion to the affected layout even if the source itself uses fixed pixels,
absolute positioning or a design tool without auto layout enabled.

1. Identify parents, sibling order, alignment lines, repeated gaps and which
   edges should stay attached. Preserve visual hierarchy and focus order.
2. Replace x/y offsets and spacer tricks with nested rows, columns, grids,
   alignment and tokenized gaps. Let siblings move when content grows.
3. Translate widths into intrinsic, fill or bounded sizing. Let text and
   controls grow vertically. Use minimum hit sizes and padding for actions.
   Wrap or stack a row before labels collide. Keep focused inputs reachable.
4. Keep exact geometry only where the function requires it, such as an
   icon, map pin, canvas or deliberate overlay. Anchor it to its container,
   reserve clearance and explain the constraint. A reference frame alone
   never justifies locking the page size.

For example, a 390-wide frame with a field at x=24, width=342 and a button
at y=300 suggests equal inline gutters and a vertical form stack. Let the
field fill the inner width and place the button after any validation text.
Keep the original spacing at the reference width and test a longer error.

| Target | Preferred mechanisms |
| --- | --- |
| Web | Normal flow, flex/grid, wrapping, min-inline-size: 0 on shrinking items, bounded media |
| UIKit | Auto Layout anchors, stack views, intrinsic size, hugging and compression priorities |
| SwiftUI | Stack layouts, flexible frames, ViewThatFits when available |
| Compose | Row, Column, weight, wrapContentSize and adaptive arrangements |
| Flutter | Constraints, Flexible, Expanded and Wrap |
| React Native | Flexbox, flexShrink, wrapping and content-sized containers |
