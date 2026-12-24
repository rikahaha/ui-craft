# Performance architecture

Use for slow rendering, large collections, media-heavy pages, downloads or
shared changes likely to affect latency. Reuse existing profiling, caching
and loading infrastructure. Measure representative devices/data before
optimizing; avoid speculative memoization or new dependencies.

| Concern | Inspect / improve |
| --- | --- |
| Startup and navigation | Critical work, redundant fetches, deferred nonessential tasks |
| Large collections | Stable identity, paging, measured virtualization, bounded rendering |
| Updates | State ownership, expensive derived work, unnecessary rerenders |
| Media | Appropriate sizes, decode cost, lazy loading, reusable bounded cache |
| Long tasks | Cancellation, lifecycle ownership, progress, background work where supported |
| Runtime resources | Memory, subscriptions, timers and tasks released when no longer needed |

Keep essential actions responsive. Preserve meaningful placeholders or existing
content while loading; avoid layout shifts and unbounded queues. Reuse the
existing request/cache owner; define invalidation, freshness and resource
limits instead of adding another store. Separate cache performance from
correctness and authorized persistence.

For state and task ownership use references/architecture/state-management.md;
for paging and content states use references/architecture/data-presentation-architecture.md.
For animation use references/design/interaction-and-motion.md.

Verify affected flows with representative content, cold/warm runs and existing
platform profiling tools when available. Compare like conditions, record
observed latency, render or resource evidence, and investigate regressions.
Do not claim performance gains without measurement.
