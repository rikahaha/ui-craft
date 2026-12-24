# Quality rubric
Rate observed categories 0–4: 0 broken, 1 severe issues, 2 adequate, 3 solid, 4 excellent. Mark unverified categories N/A and disclose coverage. Weights: task clarity 20; hierarchy 15; visual identity 15; accessibility 20; adaptivity/localization 15; state and implementation quality 15. Weighted points = weight × rating / 4. Do not present an incomplete score as comparable. Block release for broken primary flow, inaccessible critical controls, severe legibility defects, unauthorized private assets or fabricated verification. Each finding needs screen/state/viewport, evidence, severity, impact, fix and test.

## Engineering evidence

Within state and implementation quality, inspect reuse decisions, component
boundaries, semantic variants, state ownership and tests. Within adaptivity and
localization, verify actual supported locales, long content, fallback and locale
switch behavior when applicable. Within visual coherence, inspect semantic token
and theme reuse. Mark missing code or rendering evidence as unverified.

Flag duplicated equivalent components, redundant localization or theme
infrastructure, uncontrolled boolean API growth and untested shared extensions
with concrete paths and consumers. Do not penalize a new focused component
when a real requirement gap or unsafe coupling justifies it. Do not change
weights without documenting the rubric version and evaluation methodology.

For substantial changes, check the scoped architecture gate against actual
routes, scroll ownership, state sources, action contracts and relevant reused
patterns. Keep findings tied to evidence and existing rubric categories; do
not conflate visual variation with architectural inconsistency.
