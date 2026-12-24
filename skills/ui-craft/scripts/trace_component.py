"""Trace a TS/JS export through approved project files. Requires Node and TypeScript."""
import argparse
import json
from pathlib import Path
import subprocess

from component_index import MAX_BYTES, git_candidates, safe_source
from inventory_components import scan


def trace(root, target, name):
    inventory = git_candidates(root)
    if inventory is None:
        discovery = scan(root, max_files=12000, max_results=2000, max_depth=12)
        paths = [p for group in discovery["candidates"].values() for p in group]
        partial = discovery["status"] == "partial"
    else:
        paths, partial = inventory
    files = {}
    total = 0
    for relative in sorted(paths):
        if Path(relative).suffix not in {".tsx", ".ts", ".js", ".jsx"}:
            continue
        path = safe_source(root, relative)
        if not path:
            continue
        with path.open("rb") as f:
            data = f.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES or total + len(data) > 8_000_000 or len(files) >= 2000:
            partial = True
            continue
        files[relative] = data.decode("utf-8", errors="replace")
        total += len(data)
    config = safe_source(root, "tsconfig.json")
    raw = "{}"
    if config:
        with config.open("rb") as f:
            data = f.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError
        raw = data.decode("utf-8")
    request = dict(files=files, config=raw, target=target, name=name)
    result = subprocess.run(["node", str(Path(__file__).resolve().with_suffix(".cjs"))],
                            input=json.dumps(request), cwd=root, capture_output=True,
                            text=True, timeout=20, check=True)
    return dict(consumers=json.loads(result.stdout), partial=partial,
                scope="Indexed files only. Up to 20 matches. Inspect source to verify.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--detail", required=True)
    parser.add_argument("--export", required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(trace(Path(args.project_root).resolve(strict=True), args.detail, args.export)))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        print(json.dumps(dict(status="error", note="Check Node, TypeScript, file and export.")))
        raise SystemExit(2)
