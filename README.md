# UICraft

**Build UI that fits the app you already have.**

UICraft is an architecture-first UI engineering skill for AI coding agents
working on web, iOS, and Android apps.
It guides the agent to find existing components, follow your design system,
and check the result in a running app when rendering tools are available.

Ask it to add a language picker, for example. The agent should look for a
selector it can reuse, trace how the app saves the current language, and check
that long labels fit on a narrow screen. If it can't run the app, it should
tell you which checks are still open.

## Auto Layout First

Give UICraft a fixed-size mockup, an exported frame or hardcoded UI code.
It guides the agent to reconstruct the layout with flexible constraints.
For example, a button pinned at a fixed Y coordinate should flow below the
form even when a validation message grows to three lines.
See the [layout checks](skills/ui-craft/references/verification/layout-stress-testing.md).

## Quick start

1. Copy the entire [ui-craft folder](skills/ui-craft/) into your agent's skills
   directory. For a project installation, common locations are
   `.agents/skills/ui-craft/` for Codex and `.claude/skills/ui-craft/` for
   Claude Code. See the [installation guide](docs/installation.md) for Cursor,
   version-specific setup, and optional [project instructions](adapters/).
2. Refresh your agent session and open an existing app.
3. Start with a review that leaves your files untouched.

> Use ui-craft in Review mode. Follow the sign-in flow from the first field
> to a failed submission. Check keyboard navigation and error messages on
> a narrow screen. Report what you observed and what you couldn't verify.
> Leave the code unchanged.

No design library or account is required by the skill. The optional Python
helpers use Python 3.11+ and the standard library.

## Choose a mode

| Mode | Example request |
| --- | --- |
| Design | Plan a reading screen for a new language-learning app. Show how a learner returns to the same paragraph. |
| Implement | Add a language picker using our settings controls and saved locale. |
| Redesign | Make the dashboard easier to scan while preserving filters and bookmarked URLs. |
| Review | Find keyboard and layout problems in checkout and rank them by impact. |
| Design System | Consolidate button variants and map existing callers to the new API. |

A spacing fix calls for a local check. A new screen calls for a focused
review of related components and flows. A shared component change calls for
checking its callers and testing representative screens.

## Find reusable components

From the installed skill directory, run the optional indexer against your app.

```sh
python3 scripts/component_index.py --project-root /path/to/app --query "language picker"
```

The index returns up to four candidates by default. Use `--detail PATH` to
inspect a candidate's props and possible callers. Verify matches against the
source before editing. The index separates direct relative imports from name hints. For TS/JS aliases
and re-exports, try the [optional compiler adapter](docs/libraries.md#trace-a-component).

## Bring your own UI library

A profile combines one visual style with approved component packages and
design references. Switch profiles for a single request while keeping the
same app state and behavior.

> Use ui-craft with the clean profile. Restyle the reader while preserving
> the current passage, keyboard focus, and team Button component.

Try the [warm](examples/warm/) and [clean](examples/clean/) libraries with
the [setup guide](docs/libraries.md). The local resolver works offline.
Optional tools import a pinned GitHub snapshot or exported Figma variables,
and expose candidate metadata to an authorized local MCP client.

## Bring your own design references

With explicit project approval, UICraft can select notes and images from a
[local design vault](docs/private-vault.md). You can manage the folder as a
private Git checkout and sync it yourself. The resolver runs offline and treats
the material as inspiration only. Check your agent's data settings before
allowing it to read private material.

## How it works

- [Architecture](skills/ui-craft/references/architecture/) covers component reuse, navigation, state, accessibility, and platform conventions.
- [Design](skills/ui-craft/references/design/) covers visual direction, typography, color, layout, and motion.
- [Verification](skills/ui-craft/references/verification/) covers interaction tests, rendered layouts, and screenshot comparisons.

The [skill entry point](skills/ui-craft/SKILL.md) routes each task to the
relevant [workflow](skills/ui-craft/workflows/) and references.

## Project status

UICraft is an early-stage project. Core workflows and local Python helpers
are available. Native Codex project discovery and portable installation
have been verified; full model-driven activation and other hosts still
require live verification. See the [installation checks](docs/installation.md#verify-your-installation). Optional TypeScript tracing, import
tools and MCP integration are experimental. The skill guides agent behavior;
it does not enforce compliance or guarantee design quality.

## Testing

Run the repository tests from the root directory.

```sh
python3 -m unittest discover -s tests -v
```

Use the [manual acceptance scenarios](tests/acceptance.md) to evaluate agent
behavior and rendered UI separately. See the [roadmap](docs/roadmap.md)
and [contributing guide](CONTRIBUTING.md) for planned work.

## License

Released under the [MIT License](LICENSE). Private vault content and third-party
assets are not included or licensed by UICraft.
