# Reusable component patterns

Select only the families relevant to the current task. Names are examples,
not a required component tree, dependency, or reason to rewrite existing UI.
Inspect existing primitives, APIs and real consumers first. Share semantic
tokens, accessibility and interaction contracts; compose feature-specific
wrappers rather than a universal component with unrelated variants.

| Family | Reusable units / patterns | Shared responsibility |
| --- | --- | --- |
| Screen layout | AppShell, ScreenContainer, ScrollContent, Section, SplitView | Safe areas, content width, spacing rhythm, responsive layout and scroll ownership; pages choose structure |
| Navigation | Header frame, BackButton, TabBar, ActionFooter | Navigation architecture (see references/architecture/navigation-architecture.md); router retains history and destination authority |
| Actions | Button, IconButton, Link, ButtonGroup, OverflowMenu | Hierarchy, accessible name, hit area, focus, pressed/disabled/pending states |
| Search and filters | SearchField, FilterBar, FilterChip, SortMenu, SegmentedControl | Query and selection events, clear/reset, applied filters, keyboard and responsive overflow |
| Lists and cards | ListRow, SectionHeader, ContentCard, Grid, DataTable | Alignment, content slots, selection, status and accessible actionable areas |
| Forms | Field, TextInput, Select, DatePicker, Toggle, FormSection, FormActions | Labels, validation and help, focus, value preservation, disabled/pending and submission feedback |
| Content states | LoadingState, Skeleton, EmptyState, ErrorState, InlineError, RetryAction | Contextual feedback, preserved content where possible, recovery and accessible status |
| Feedback and overlays | Toast, Snackbar, Banner, Alert, ConfirmDialog, Sheet | Severity, lifetime, announcement, focus/dismissal, explicit destructive confirmation |
| Settings | SettingsSection, SettingsRow, PreferenceToggle, LocalePicker, ThemePicker | Consistent labels, details, controls, persisted preferences through existing services |
| Media | Avatar, ImageFrame, Thumbnail, Cover, MediaViewer | Aspect ratio, crop, fallback/loading, alt text, accessible controls and authorized imagery |
| Status and progress | StatusBadge, ProgressBar, StepIndicator, CountLabel | Meaningful semantic roles, text alternatives, locale-aware formatting and readable states |

## Choose by semantics; read deeper only if needed

- Screen and Navigation: references/architecture/layout-architecture.md and
  references/architecture/navigation-architecture.md.
- Search, lists, cards, content states and view switching:
  references/architecture/data-presentation-architecture.md.
- Forms and asynchronous actions: references/architecture/form-architecture.md
  and references/architecture/interaction-states.md.
- Feedback and overlays: references/architecture/overlay-architecture.md.
- Actions: use text and icon variants consistently; icon-only controls need
  accessible names. Prefer one unambiguous primary action.
- Settings: compose shared rows; connect locale/theme controls to actual
  existing services rather than copying settings screens.
- Media: share aspect, crop, loading and fallback primitives, not hardcoded
  assets; feature owns viewer state and media-specific actions.
- Status: give meaningful text or symbolic status, not decorative badges;
  use localized labels and semantic colors.

## Component contracts and verification

For a new or extended pattern, document only relevant public inputs, emitted
actions, content slots, variants, states, token roles, accessibility and
responsive/locale/theme behavior. Reuse existing translation and theme
infrastructure. Test relevant states and interactions with the project's
existing tooling; verify shared consumers after extensions. Avoid placeholders,
dummy controls, duplicate state systems and speculative abstractions.

For a small fix, inspect the nearest relevant implementation only. For a
cross-screen audit, group actual repeated patterns and prioritize extraction
by reuse, inconsistent behavior or independent testing value. Do not extract
every DOM node or create all families in advance.
