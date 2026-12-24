# Installation

Copy the complete `skills/ui-craft` directory (including references, assets and
scripts) to an agent-supported skill location. Restart or refresh the agent
session as needed. Example locations, to verify with your installed version:

- Codex: project `.agents/skills/ui-craft/` or user `~/.agents/skills/ui-craft/`.
- Claude Code: project `.claude/skills/ui-craft/` or user
  `~/.claude/skills/ui-craft/`.
- Cursor: import the skill through its supported Agent Skills mechanism. Use
  the supplied rule example only after checking current syntax.

Merge the relevant file in `adapters/` into the target project's existing
instructions. Do not overwrite other rules. Explicitly ask the agent to use
`ui-craft` if automatic skill discovery is absent or fails.

Try a Design task followed by Implement or Review. Private vault setup is
optional; see [private-vault.md](private-vault.md). No network calls are made
by the skill's resolver. Native Codex project discovery is verified for the version listed below;
full model-driven activation and other hosts still require live verification.

Update by replacing the installed skill with a known reviewed version; preserve
local vault config outside the skill. Uninstall the skill directory and remove
only its adapter instructions. Do not delete the vault as part of uninstall.

For a UI change, the skill requires existing-component discovery before coding.
The optional inventory helper can list candidate files in a selected project
without parsing or executing code. It does not replace manual inspection.
Use existing localization, theme, state and test infrastructure; new
translations, dependencies and product settings must be in scope.


For substantial UI work, optionally query the component index with Python 3.11+
from the installed skill directory:

```sh
python3 scripts/component_index.py --project-root /path/to/app --query "language picker"
```

The default query returns at most four compact candidate hints; use --detail PATH for one selected component or --profile for bounded project-context paths. Cache files are created
under the user's XDG cache directory (or ~/.cache), outside the app; do not
commit them. Git projects (including nested roots) refresh changed source automatically and exclude ignored untracked files. For non-Git projects, use --changed PATH or --refresh when needed.
No project dependency is installed. Quick tasks can skip the index entirely.

## Verify your installation

From your target project, ask the agent explicitly to use the skill
and review a small UI change without editing. Confirm that it reads
SKILL.md and only the relevant references, identifies existing components,
and reports unavailable verification rather than inventing evidence.

- Codex CLI 0.172.0-alpha.2: native discovery recognized the project-local
  `.agents/skills/ui-craft/SKILL.md` as an enabled repository skill in an isolated
  synthetic project. The installed indexer found the reusable Button component,
  and the resolver correctly remained standalone without vault authorization.
  End-to-end model invocation could not run in the release test environment
  due to nested filesystem sandbox restrictions.
- Claude Code and Cursor: the folder and adapter examples are provided,
  but live installation and invocation have not been tested here.

The portable installation regression runs in the standard test suite.
