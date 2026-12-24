"""Explicit one-shot library imports. Never invoked by the skill resolver."""
import argparse
import base64
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/ui-craft/scripts"))
from resolve_context import ContextError, MAX_JSON, json_unique, read_json, require
from resolve_library import validate


def github(repo, revision, fetch=None):
    require(re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_-][A-Za-z0-9_.-]*", repo)
            and re.fullmatch(r"[a-f0-9]{40}", revision), "Use owner/repo and a full commit SHA.")
    if fetch is None:
        def fetch(endpoint):
            result = subprocess.run(["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint],
                                    capture_output=True, timeout=30, check=True)
            return json.loads(result.stdout)

    def read(path):
        require(all(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_. -]*", part)
                    for part in path.split("/")), "Unsupported remote path.")
        data = fetch(f"repos/{repo}/contents/{quote(path)}?ref={revision}")
        require(data["type"] == "file" and data["encoding"] == "base64", "Unsupported GitHub asset.")
        blob = base64.b64decode(data["content"].replace("\n", ""), validate=True)
        require(len(blob) <= 1_000_000, "Asset too large.")
        return blob

    raw = read("library.json")
    require(len(raw) <= MAX_JSON, "Manifest too large.")
    assets = {"library.json": raw}
    entries = validate(json.loads(raw, object_pairs_hook=json_unique))
    for item in entries:
        path = item.get("path")
        if path and path not in assets:
            require(len(assets) <= 32, "Too many assets.")
            assets[path] = read(path)
    return assets


def figma(data, mode):
    """Convert literal values from a Figma local variables API export."""
    tokens = {}
    for variable in data["meta"]["variables"].values():
        values = variable["valuesByMode"]
        if mode not in values:
            continue
        value = values[mode]
        require(not isinstance(value, dict) or value.get("type") != "VARIABLE_ALIAS",
                "Resolve variable aliases before import.")
        name = variable["name"]
        require(name not in tokens, "Duplicate variable name.")
        tokens[name] = value
    require(tokens, "No variables for mode.")
    entry = dict(id="tokens", path="tokens.json", kind="style", platforms=["web", "ios", "android"],
                 tags=[], usage="apply-style")
    return {"tokens.json": json.dumps(tokens).encode(),
            "library.json": json.dumps(dict(schemaVersion=1, entries=[entry])).encode()}


def write(assets, output):
    output.mkdir(mode=0o700, exist_ok=False)
    for name in sorted(assets, key=lambda p: p == "library.json"):
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(assets[name])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=["github", "figma"])
    parser.add_argument("source", help="owner/repo or local Figma variables JSON")
    parser.add_argument("revision", help="Full Git commit SHA or Figma mode ID")
    parser.add_argument("output", type=Path, help="New folder outside the app")
    args = parser.parse_args()
    try:
        if args.provider == "github":
            assets = github(args.source, args.revision)
        else:
            assets = figma(read_json(Path(args.source), 8_000_000), args.revision)
        write(assets, args.output)
    except (OSError, ValueError, ContextError, subprocess.SubprocessError, KeyError, TypeError, AttributeError):
        parser.exit(2, "Import failed. Check source, access, limits and output directory.\n")
