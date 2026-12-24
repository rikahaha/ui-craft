# Navigation architecture

Use when introducing routes, screen hierarchy, app shells, headers, tabs,
dialogs or persistent actions; skip unrelated visual fixes. Inspect the existing
router, navigation stacks, platform conventions, deep links, history, shells
and reusable navigation components before defining a new structure.

## Destination and header decision table

Choose by task and destination; these are conceptual patterns, not six
mandatory custom components. Reuse native navigation where suitable.

| Pattern | Destination | Navigation / header |
| --- | --- | --- |
| Root | Top-level or tab-root | Primary nav; no artificial Back; regular or large title; fixed or inline |
| Stack | Pushed detail, drill-down | Preserve parent context; leading Back when history exists; compact title, fixed by default |
| Collapsible | Detail with substantial cover | Back stays reachable; overlay/large title transitions to compact header with contrast |
| Modal | Temporary overlay, editing, filtering | Close/Cancel/Done using container conventions; protect unsaved work |
| Flow | Onboarding, checkout, multi-step editor | Previous and exit are distinct; optional step progress; action in content or action footer |
| Immersive | Viewer, playback, reading or game | Minimal or auto-hiding controls with discoverable exit and restored controls on interaction |
| Local selection | In-page filter, section or mode | Local tabs, segments or anchors; distinct from primary destinations |

Back follows actual history/stack; Up goes to a logical parent; Previous
revisits a task step; Close dismisses; Cancel abandons; Done completes.
Wire each according to its semantics. Never fake history or send users to
Home merely to exit a detail.

A reusable header owns visual structure, not routing decisions. Compose a common
header frame and Back/Close controls with title and trailing action slots; pass
semantic actions from the route or native navigation container. Prefer focused
variants or wrappers over unrelated boolean flags. Maintain the same control
icon family, optical size, hit-area policy, leading inset, vertical alignment
and focus behavior across equivalent headers. In LTR layouts place standard
Stack Back at the top-leading (normally left) position; mirror direction where
platform and RTL conventions require. Do not change its placement arbitrarily
between equivalent screens. Root destinations normally omit Back. A direct-entry
nested destination without usable history may offer an explicit parent action.

Use the application's safe-area and status-bar treatment once, not duplicated
padding on each page. Fixed headers must reserve their actual height in scroll
content; collapsing headers must remain usable during transitions. Light/dark
layouts keep the same structure, hit targets and alignment; semantic colors,
contrast and approved imagery may differ. Native bars may already implement
these guarantees: prefer them to a parallel custom implementation.

## Footer patterns

| Pattern | Responsibility | Placement |
| --- | --- | --- |
| TabBar / primary nav | Stable peer destinations | Persistent shell at compact root surfaces; adapt to sidebar/top nav on wide screens |
| ActionFooter | Task submission or next action | Sticky only when reachability matters; otherwise follow content |
| ContextualToolbar | Actions for current selection, editing or mode | Near the context or anchored while that mode is active; disappear on exit |
| ContentFooter | Secondary links, help, legal and metadata | End of scroll content; not a navigation back affordance |

A common safe-area/layout primitive may be shared across these, but keep their
responsibilities and state contracts separate. Avoid competing persistent bars;
when two must coexist, define priority and inset ownership. Account for the
keyboard, scroll end, safe areas, long translated labels, focus and touch.

## Navigation shell

Use one clear header per screen and keep selected peer destinations visible.
Adapt established navigation to a sidebar, split view or top nav at wide widths
without changing route meaning. Keep overflow for secondary actions and
reserve content space for persistent controls. Reuse existing AppShell,
Header, BottomNavigation, Breadcrumbs and ActionBar where their contracts fit.

## Platform and state

On web, preserve URLs, browser history, deep links, focus and scroll restoration;
do not make modal history behavior surprising. Offer an appropriate parent
destination for direct-entry detail URLs without usable in-app history.
On iOS and Android, use native stack/presentation conventions and system
Back behavior; preserve separate tab history when supported by the existing
app. Do not force web headers into native screens or vice versa.

Keep navigation state, selection, search/filter position and unsaved edits
consistent with the task. Reuse the router and guards; avoid duplicate
navigation state stores. Ensure disabled destinations and permission gates
provide meaningful feedback. Do not trap the user in a flow.

## Verify

For a substantial navigation change, record the parent/child hierarchy and
entry/exit behavior for affected screens, including direct entry and modal
dismissal. Verify forward/back, platform gestures or browser history,
keyboard/focus, selected tab, scroll restoration, unsaved state, responsive
shells, long translated labels, safe areas and keyboard overlap as applicable.
For a small header fix, inspect and test only the affected route. Report
unverified behavior; screenshots alone cannot establish correct navigation.
