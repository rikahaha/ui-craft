# Architecture

A single portable skill routes five task workflows to three reference modules:
Architecture (structure and behavior), Design (visual communication), and
Verification (tests and observed evidence). Each topic has one canonical
reference; the entry point routes by task, with depth independent of workflow. Product
context and the optional vault are independent inputs. The resolver is a
standard-library Python CLI with no network access; it filters the manifest by
project/platform, ranks relevant notes, enforces entry/byte/image budgets and
returns bounded JSON. A second invocation can read only a selected text note.

The opt-in config belongs to the user, not a checked-out project. The project
may only narrow access. Real vaults stay outside project and source repositories.
The resolver rejects unsafe paths and symlinks, but is not a sandbox against
an adversary concurrently modifying files. Run it in an authorized local
environment with appropriate filesystem permissions.

UI Craft guidance is not mechanical enforcement: adapter instructions improve
activation; hosting permissions and agent behavior determine actual access.
This document and the implementation describe the current architecture.

## Reuse-first development

The scoped architecture gate inspects relevant components, navigation, layout,
state ownership, action contracts, locale/theme and testing conventions.
A bounded filename-only helper (inventory_components.py) reports candidates
without reading file contents or following symlinks. The agent must inspect
actual APIs and uses; the helper cannot prove absence or semantic equivalence.
The reuse plan records direct reuse, composition, extension, adaptation and
justified creation. The postflight checks scope-appropriate duplication,
localization, theme, interaction states and test coverage. This is procedural,
not a guarantee that every agent will comply.


## Adaptive context and component index

Depth (Quick, Standard, Deep) is independent of the five modes. Quick uses
local imports and skips broad scanning, optional vault reads and reports.
Standard queries focused candidates as needed; Deep expands only to affected
surfaces. The entry point routes references without preloading them.

The optional component_index.py reuses filename classification and extracts
lightweight identifier, Props, variant and usage hints. The user cache is
keyed by resolved project root outside the app. Git queries enumerate tracked
and nonignored names and refresh changed source signatures; non-Git roots
use explicit changed paths or rebuilds. Compact queries return only names
and paths, with selected detail and bounded profile hints on demand. The
profile is not a substitute for verified source/configuration.
This is heuristic metadata; it neither resolves all imports nor guarantees
semantic equivalence or complete coverage. Inspect actual APIs before reuse.
Architecture and visual design are independent; changing a style does not require
changing navigation, layout ownership or state. Visual direction guidance covers product-specific composition, useful visual
anchors, anti-patterns, and render/inspect/refine loops.
