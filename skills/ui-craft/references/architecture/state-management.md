# State management

Inspect existing architecture and state libraries before selecting a solution.
Keep the minimum authoritative state; derive values rather than copying them.
Distinguish transient component state (focus, disclosure), feature state
(selection, form drafts), server/cache state (remote resources), persistent
preferences (locale, theme) and route state. Do not store the same authoritative
value in multiple places.

Keep state at the narrowest owner that can coordinate all relevant consumers.
Use existing controlled/uncontrolled conventions and explicit event contracts;
avoid mixing incompatible patterns without a migration. Lift shared state when
necessary, not every local toggle. Prefer platform-native lifecycle and data flow.

Separate domain and network operations from generic presentation. A reusable
Button should not know a particular endpoint; a feature container may call a
service and map results into shared loading/error behavior. Slots or callbacks
enable composition without hidden global state.

Handle asynchronous ordering, cancellation, pending/failed transitions and
duplicate mutations where the operation warrants them. Preserve drafts and focus
on safe errors. Keep side effects at appropriate lifecycle boundaries; do not
use rendering as an effect mechanism. Use existing stores/providers and tests
rather than introducing a new library for a small task.

## Ownership and lifecycle decisions

| Owner | Examples | Lifetime |
| --- | --- | --- |
| Component | Focus, ephemeral expanded state | Mounted control, unless caller controls it |
| Screen / feature | Draft, selection, applied sort/filter, local workflow | Feature session; preserve across return when required |
| Navigation | Route, history, selected destination | Existing router/navigation stack |
| Remote/cache | Domain records, fetch and mutation status | Existing cache invalidation and synchronization policy |
| Persistent settings | Locale, theme and explicit preference | Authorized persistence, with default/fallback |

Compute derived labels/counts and view data from the authoritative source.
The same value displayed in Header, ContentBlock and Footer should come from
one owner rather than independent state copies. Define reset/restoration
rules on navigation, refresh, identity change and process restart where
applicable. Persist only intended values; do not store credentials or
transient UI state indiscriminately. Match the existing framework's state
and lifecycle conventions rather than requiring a particular store.

## App lifecycle and recovery

Define what survives navigation, backgrounding, process restart and account
changes. Use existing platform lifecycle hooks: restore only intended state,
cancel or detach obsolete work, and reconcile authoritative data on return.
Do not persist sensitive or transient state indiscriminately. For playback,
downloads and multi-step tasks, identify the owner, progress/checkpoint,
resume/cancel behavior and terminal outcome. On interruption or offline,
preserve safe drafts and available content; distinguish paused, queued,
failed and complete. Reconcile pending mutations and stale responses using
the existing synchronization policy; retry only where safe and avoid duplicate
effects. Verify interruption, restoration and failure where relevant.
