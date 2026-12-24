# Layout stress testing

For each affected layout, verify the intended arrangement at the reference
size, then combine a narrow container with longer content. Keep quick checks
local. For shared components include representative callers.

- Exercise compact and wide containers and both sides of a wrap threshold.
  On web, try 320 CSS pixels where supported. Increase text to 200% or use
  the platform's large accessibility sizes. Check page zoom separately.
- Try long translated labels, an unbroken title, RTL where supported, empty
  and many items, multiline validation and changed or missing media.
- For forms and mobile shells, open the keyboard, rotate, account for safe
  areas, tab through controls and reach the final action by scrolling.
- Verify that labels stay readable and controls remain usable. Inspect for
  unintended horizontal scrolling, clipping, overlap and lost focus. Check
  inner containers too. Allow intentional scrolling inside data views.
- Fix the sizing or flow constraint and rerun the failing case. Hiding
  overflow, deleting content or shrinking type to force a fit can conceal
  the failure.

Use the project's render tests when available. Record viewport, text scale,
state, observed result and any unverified cases. A static review alone cannot
establish that the rendered layout fits.
