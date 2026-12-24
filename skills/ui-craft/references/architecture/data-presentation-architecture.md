# Data presentation architecture

Separate authoritative domain data and query state from view-specific
presentation. Use the existing repository/cache/service and a shared feature
query or adapter where views represent the same data. Do not duplicate fetching
or business rules for List, Grid, Calendar, Timeline or Chart views.

| View | Choose for |
| --- | --- |
| List / table | Dense scanning, comparison, selection |
| Card / grid | Visual discovery or cohesive heterogeneous items |
| Calendar / timeline | Dates, temporal order and intervals |
| Chart / summary | Meaningful aggregation, comparison or trend |
| Detail | One item's complete context and actions |

Reuse stable identifiers and format values at display boundaries. Keep search,
sort, filters, pagination and selection explicit. Define whether each persists
across view switches, deep links or navigation. Preserve context when safe;
do not force incompatible views into the same layout component.

Distinguish initial load, background refresh, no data, no matching results,
permission limits, partial/offline data, recoverable failure and terminal
failure. Use existing loading/error/empty components; never turn a failed
request into an empty success. Keep visible data during refresh when safe,
show freshness if relevant and give meaningful recovery actions. Use stable
keys for rows, de-duplicate pagination, stop at known end, and virtualize only
when measured need or existing practice warrants it.

For asynchronous action contracts use
references/architecture/interaction-states.md; for data ownership use
references/architecture/state-management.md. Verify filtering, ordering,
paging, identity, view switching, empty/error distinctions and stale results.
