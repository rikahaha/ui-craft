# Component discovery and reuse gate

## Discover before creating

Use repository instructions to identify the target app and accessible shared
packages. Inspect actual import paths, workspace definitions, exports/barrel
files, component directories, page and feature directories, package manifests,
design systems, Storybook/preview fixtures and tests. Locate native view
libraries on mobile. Search for names, synonyms, semantic roles, matching layouts
and existing use cases; e.g. a language selector might be called LocaleMenu,
LanguagePicker, SettingsRow or a generic Select.

An optional filename-based inventory assists discovery:
```sh
python3 <INSTALLED_SKILL_DIR>/scripts/inventory_components.py --project-root <APP_ROOT>
```
It reports candidate paths, not AST-confirmed components, actual APIs, dependency
versions or duplicates. Inspect candidate implementations and imports with
normal repository tools. If coverage is partial, search the relevant directories
manually rather than treating absent results as proof.

## Decision order

| Decision | When | Action |
|---|---|---|
| Reuse | Existing component already meets required role and states | Import its established public API. |
| Compose | Existing parts can represent the feature | Combine primitives/components in a focused block. |
| Extend | Small backward-compatible change benefits existing callers | Add a supported variant, slot or semantic token and test affected users. |
| Adapt | Existing contract differs but behavior is compatible | Add a thin boundary adapter rather than fork the implementation. |
| Create | No suitable component or reuse causes harmful coupling | Build a focused component; explain the gap and register if useful. |

Check accessibility, supported variants, platform, themes, localization,
dependencies, ownership, maintenance status and test evidence before adopting
a candidate. Do not force deprecated or inaccessible patterns into new work.
Avoid editing a shared component for a single special case if a small wrapper
can satisfy it. Confirm public API changes with affected callers.

## Record and recheck

For substantial work, use the reuse plan. If a maintained registry already
exists, update it through its established process. Otherwise do not introduce
a separate catalog for a trivial task. A catalog should record stable name,
path/import, role, layer, owner, states, variants, responsive behavior, i18n,
accessibility, representative examples and deprecation. Keep implementation
the source of truth; do not claim generated inventories are authoritative.

At the end, search changed code and imports for candidate duplication. Inspect
new utility functions, form wrappers, tokens, locale keys and component
variants as well as visual markup. Compare semantic equivalence, not only
identical text. Explain each new or adapted component that remains.

## Cached semantic hints

Run from the installed skill directory (or use its absolute script path):
```sh
python3 scripts/component_index.py --project-root APP_ROOT --query "language picker"
```
The standard-library helper ranks filename and declaration identifiers, simple
Props hints and role synonyms; it returns four compact candidates by default
(maximum 20). Use `--detail path/to/Component.tsx` for Props, variants and
possible consumers inferred from symbol use. Use `--format detailed` only
when multiple full results are genuinely needed. Common Chinese/Japanese role
queries are mapped locally; translate unsupported queries into English code
identifiers or role keywords. It is not an AST,
import resolver or proof of API compatibility. Verify matches in source.

## Cache and profile

The first call builds a bounded index. Subsequent Git queries enumerate
tracked and nonignored filenames (including nested Git project roots) and
stat relevant candidates to reparse only changed source; ignored untracked
paths are removed, missing or malformed caches rebuild. Limits are 12,000
Git filenames, 2,000 component entries and 96 KiB per source file; partial
coverage is reported. A failed Git query does not scan ignored files.

For non-Git projects pass `--changed path/to/Component.tsx` for known edits or
`--refresh` after unknown external changes. Cached-unverified results are only
hints. Reuse context already inspected until relevant code changes.

Use `--profile` to return at most four relative paths per observed category
(e.g. project manifests, navigation/state, locale/theme, tests). These are
filename-derived candidates, not asserted framework configuration or test
commands; verify them before relying on them. Profile and index share one
local cache, outside the repository. Skip the profile for small tasks.
Cache metadata is confidential; do not commit or transmit it.

The original filename-only inventory remains available. No source is executed
or sent over the network. Skip indexing when local imports suffice.

For JS/TS, directImporters indicates relative file imports. possibleConsumers
also contains lower-confidence name matches. Neither proves symbol use.
For ambiguous aliases and barrel exports, if the optional trusted Node and
TypeScript tools are installed, run from the skill directory:

```sh
python3 scripts/trace_component.py --project-root APP_ROOT --detail components/Button.tsx --export Button
```

The adapter follows symbol references within indexed source files using root
tsconfig paths. It omits external declarations, extended configs and files
outside the index. Check the implementation and callers before editing.
