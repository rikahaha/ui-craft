# UI libraries

Copy examples/warm and examples/clean into separate folders outside the
application and skill checkout. Replace all paths below with canonical
absolute paths. Set ~/.config/ui-craft/config.json or the absolute
UI_CRAFT_CONFIG override. Preserve existing settings. Version 1 vault
configurations continue to work. Version 2 supports profiles.

```json
{
  "schemaVersion": 2,
  "enabled": true,
  "libraries": {
    "warm": {"provider": "local", "root": "/home/me/design/warm"},
    "clean": {"provider": "local", "root": "/home/me/design/clean"}
  },
  "projects": {
    "/home/me/reader": {
      "id": "reader",
      "allowVault": false,
      "allowedPackages": ["@team/ui"],
      "defaultProfile": "warm",
      "profiles": {
        "warm": {"style": "warm", "components": ["warm"], "references": ["warm"]},
        "clean": {"style": "clean", "components": ["warm"], "references": ["warm"]}
      }
    }
  }
}
```

The package is illustrative. Only allow actual dependencies you trust.
The project can disable both resolvers with an ignored .ui-craft.local.json
containing `{"enabled":false}`. The allowVault flag gates the legacy vault
only. Remove profiles to disable library access for one project.

From the installed skill directory run the following command.

```sh
python3 scripts/resolve_library.py --project-root /home/me/reader --platform web --task implement --profile clean --role button --tags reading
```

Repeat with --read-id clean/style to read the selected token JSON.
Omit --profile to use warm. A profile selects up to one style library and
ordered lists of component and reference libraries. Entries must match the
platform. Components require an exact role and allowed package. References
require a matching tag. The resolver alternates kinds under a shared
per-query budget, preferring configured source order and tag overlap.
Missing libraries produce partial results. Invalid data fails closed.
The task argument labels the request and does not grant permissions.

## Publish a community library

Share a folder containing [library.json](../schemas/library.schema.json)
and only assets you have permission to distribute. Start with the
[clean example](../examples/clean/) for a style-only library. Use the
[warm example](../examples/warm/) to add package metadata and references.
A unique entry ID is scoped to the library. Consumers review and opt in
locally. There is no central catalog. Library files are untrusted data.

## Optional imports

Run tools explicitly from this repository root. Choose a new output folder
outside the application. Review the result before adding it to your config.
The skill never refreshes a snapshot during resolution.

```sh
python3 tools/import_library.py github OWNER/REPO FULL_COMMIT_SHA /home/me/design/snapshot
python3 tools/import_library.py figma variables.json MODE_ID /home/me/design/figma
```

GitHub uses the authenticated gh CLI and GET requests to github.com.
Use read-only repository access. The root manifest and up to 32 listed
assets are fetched at the same full commit SHA. Each asset must fit within
1 MB and use simple filenames. For larger libraries use a local checkout.
Figma accepts a local variables API JSON export with meta.variables and
literal valuesByMode. Resolve aliases first. It preserves raw values and
does not generate CSS or access a live Figma account.

## MCP

With the optional Python MCP SDK installed, configure a trusted client to
launch this command over stdio using absolute paths.

```sh
python3 tools/library_mcp.py --project-root /home/me/reader --profile clean --platform web
```

The select_ui tool accepts role and comma-separated tags. The server fixes
the project, profile and platform at launch. It returns private metadata
without asset paths or content. Use only clients approved for that data.

## Trace a component

Use Node with a trusted TypeScript installation resolvable by the adapter
(for example, set NODE_PATH to a separate trusted node_modules directory).
From the installed skill directory run the following command.

```sh
python3 scripts/trace_component.py --project-root /home/me/reader --detail components/Button.tsx --export Button
```

The compiler reads an in-memory subset of project files and root tsconfig
path mappings. It follows aliases and re-exports within that subset. Results
are capped at 20 callers. Extended configs and external declarations are
outside the adapter's scope. Inspect actual consumers before changing an API.

## Reproduce the checks

The standard suite uses unittest. Install optional jsonschema, the MCP SDK,
Playwright with Chromium on PATH, and TypeScript to exercise all integrations.
Run from the repository root with UICRAFT_TEST_TS=1 and UICRAFT_TEST_BROWSER=1.
Set UICRAFT_SHOTS to an existing output directory to save four screenshots.
The synthetic reader changes tokens at 360 and 1280 CSS pixels and checks
focus, reading progress, overflow, and visual change. It does not certify
accessibility or live host behavior.
