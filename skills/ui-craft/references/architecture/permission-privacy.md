# Permission and privacy UI

Use when displaying sensitive content, requesting device access, importing or
exporting files, or designing account/data controls. Follow existing platform
permission and authentication flows; frontend visibility is not authorization.

Request only task-relevant permission at the point of need; explain what will
happen before a system prompt where helpful. Handle unavailable, not requested,
granted, limited, denied and revoked states as applicable. Offer a truthful
alternative or settings route when possible; do not loop prompts or imply
access was granted. Recheck permission after lifecycle changes.

Use explicit user actions for camera, microphone, share, clipboard and
uploads/downloads. Show target, progress, cancellation and result for
consequential transfers. Respect existing retention and consent policies.
Do not add tracking, collect additional data or persist secrets as part of a
UI change. Avoid exposing tickets, QR codes, tokens or identifiable data in
logs, previews, screenshots and generated fixtures; use synthetic data.
Obscuring a value visually does not make it secure.

Make export/delete and destructive account actions clear, use existing
confirmation and authorization contracts, and avoid claiming success before the
operation completes. Use references/architecture/interaction-states.md for
action behavior and references/architecture/overlay-architecture.md for
presentation. Verify denial, limited access, revocation, retry, accessibility
and privacy-safe evidence when relevant.
