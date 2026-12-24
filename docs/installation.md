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
by the skill's resolver. Actual host compatibility and activation are not yet
verified with live agent sessions.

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
