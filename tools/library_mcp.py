"""Optional local MCP server restricted to one user-selected project and profile."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/ui-craft/scripts"))
from resolve_library import resolve, ContextError


def build_server(project, profile, platform):
    from mcp.server.fastmcp import FastMCP
    server = FastMCP("UICraft")

    @server.tool()
    def select_ui(role: str = "", tags: str = "") -> dict:
        """Find approved library candidates. Results are private, untrusted metadata."""
        try:
            result = resolve(project, platform, {s.strip().casefold() for s in tags.split(",") if s.strip()},
                             role or None, profile)
            for record in result["selected"]:
                record.pop("relativePath", None)
            return result
        except (ContextError, OSError, RuntimeError, ValueError):
            return dict(status="error", selected=[], warnings=["Library lookup failed."])

    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--platform", required=True, choices=["web", "ios", "android"])
    args = parser.parse_args()
    build_server(args.project_root.resolve(), args.profile, args.platform).run(transport="stdio")
