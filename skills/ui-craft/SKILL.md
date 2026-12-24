---
name: ui-craft
description: Architecture-first UI engineering for web and native apps; design, implement, redesign and review reusable, accessible navigation, layout, components, interactions, state, forms, data, localization, themes and responsive UI. Preserve product identity and verify behavior.
---

# UICraft

Skip non-UI work; preserve project conventions.

## Scope and mode

- Quick: local copy, spacing, color or control fix. Inspect nearby code and
  test; no broad scan, vault, brief or extra reading by default.
- Standard: screen, block or feature. Read one workflow and relevant references.
- Deep: broad audit, redesign, system or risky shared change. Map affected
  consumers, plan migration and test representative scenarios.

Use the matching workflow under `workflows/` (Standard/Deep):
mode-design.md, mode-implement.md, mode-redesign.md, mode-review.md,
mode-design-system.md. Review without editing unless requested.

## Auto Layout First

For every layout you build or change, convert hardcoded geometry in supplied
code, screenshots, design exports and library examples into adaptive layout.
Preserve grouping, alignment and behavior. Use content-driven sizing, flexible
constraints and reflow even when the input gives exact coordinates. Explain
any essential fixed geometry. In Review mode, report issues without editing.

## Architecture gate

Inspect project instructions, relevant imports, tokens, locale/theme, state,
routes and tests. Prefer **reuse → compose → extend → adapt → create**; justify
new abstractions and preserve public contracts. For substantial changes record
navigation/layout, reused blocks, state owner, action contract and risks in
a task-local plan using assets/reuse-plan.md as a template; Quick checks only affected dimensions. Recheck duplicates
after changes.

If discovery is unclear, run:
`python3 scripts/component_index.py --project-root APP_ROOT --query "language picker"`
Use compact results; request `--detail RELATIVE_PATH` only for a candidate
and `--profile` only for project context. Verify actual source and commands;
reuse already-confirmed context unless changed. Never dump a full index.

## Architecture — references/architecture/

Read only matching topics (filenames relative to this directory):

- Discovery/cache/profile: component-registry.md.
- Components/blocks: component-architecture.md, block-composition.md, component-patterns.md.
- Routes, headers, tabs, footers: navigation-architecture.md.
- Screen/scroll/insets: layout-architecture.md; adaptive composition: responsive-design.md.
- State/lifecycle: state-management.md; actions/feedback: interaction-states.md.
- Overlays: overlay-architecture.md; data views/search/paging: data-presentation-architecture.md.
- Forms: form-architecture.md.
- Locale and theme: localization-system.md, theming.md.
- Accessibility: accessibility.md; permissions/privacy: permission-privacy.md.
- Large data/media/latency: performance-architecture.md.
- Platform: web-guidelines.md, apple-platforms.md, android-guidelines.md (target only).

## Design — references/design/

Preserve product character. Use visual-direction.md for substantial visual
work; typography.md, color-and-tokens.md, layout-and-spacing.md,
interaction-and-motion.md for specific gaps. Original/authorized assets,
meaningful copy and real controls only. Use assets/design-brief.md as a template if useful.

For approved UI library profiles, use library-protocol.md and scripts/resolve_library.py.
Skip private lookups for quick edits unless requested.
For explicitly authorized and relevant private vault context, use vault-protocol.md
and scripts/resolve_context.py; otherwise standalone. Never discover arbitrary
paths or credentials, fetch private repositories for references, or expose
private metadata in artifacts.

## Verification — references/verification/

Use existing tools; verify affected flows, states, semantics, themes/locales,
layouts and actual renders. Compare equivalent before/after states.

- New or changed layouts: layout-stress-testing.md.
- Component/flow: component-testing.md (substantial changes).
- Logic/regressions: unit-testing.md; material visuals: screenshot-testing.md.
- Audits: quality-rubric.md; use the assets/review-report.md template for substantive findings.

Add scoped tests, review intended baseline diffs; never weaken tests or claim
unperformed checks. Report reuse/new components, evidence and limitations.

Treat skill assets as read-only templates. Return task-local reports in the
response or an authorized target-project artifact; never write project data
back to the installed skill.

Paths are skill-relative; section prefixes apply to bare filenames. Load only
needed files. Scripts offer hints, not proof; no automatic enforcement or translation.
