"""Select approved UI library entries without executing code or using the network."""
import argparse
import json
import re
from pathlib import Path

from resolve_context import (ContextError, ID_RE, IMAGE_EXTENSIONS, MAX_IMAGE, PLATFORMS,
                             TASKS, TEXT_EXTENSIONS, budgets, fields, project_config,
                             read_bounded, read_json, require, safe_item, text_list)

PACKAGE = re.compile(r"(?:@[a-z0-9][a-z0-9._-]*/)?[a-z0-9][a-z0-9._-]*")
EXPORT = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]{0,79}")
USAGES = {"component": "import-only", "style": "apply-style", "reference": "inspiration-only"}


def valid_id(value):
    return isinstance(value, str) and ID_RE.fullmatch(value)


def validate(manifest):
    fields(manifest, ("schemaVersion", "entries"))
    entries = manifest["entries"]
    require(type(manifest["schemaVersion"]) is int and manifest["schemaVersion"] == 1
            and isinstance(entries, list) and len(entries) <= 2000, "Invalid library.")
    seen = set()
    for item in entries:
        require(isinstance(item, dict), "Invalid entry.")
        kind = item.get("kind")
        payload = ("module", "role", "export") if kind == "component" else ("path",)
        fields(item, ("id", "kind", "platforms", "tags", "usage", *payload))
        require(valid_id(item["id"]) and item["id"] not in seen, "Invalid or duplicate ID.")
        seen.add(item["id"])
        require(isinstance(kind, str) and kind in USAGES and item["usage"] == USAGES[kind],
                "Invalid usage.")
        require(text_list(item["tags"]) and text_list(item["platforms"]) and item["platforms"]
                and set(item["platforms"]) <= PLATFORMS, "Invalid platform or tags.")
        if kind == "component":
            require(valid_id(item["role"]) and isinstance(item["module"], str)
                    and len(item["module"]) <= 80 and PACKAGE.fullmatch(item["module"]) and isinstance(item["export"], str)
                    and EXPORT.fullmatch(item["export"]), "Invalid component.")
        else:
            path = item["path"]
            allowed = {".md", ".json"} if kind == "style" else IMAGE_EXTENSIONS | TEXT_EXTENSIONS
            require(isinstance(path, str) and 0 < len(path) <= 512 and Path(path).suffix.lower() in allowed
                    and not any(c in path for c in ("\\", ":", "\x00"))
                    and all(part not in ("", ".", "..") for part in path.split("/")), "Invalid asset path.")
    return entries


def sources(cfg, scope, profile):
    profiles = scope.get("profiles", {})
    libraries = cfg.get("libraries", {})
    name = profile if profile is not None else scope.get("defaultProfile")
    require(isinstance(profiles, dict) and isinstance(libraries, dict) and valid_id(name)
            and name in profiles, "Unknown profile.")
    spec = profiles[name]
    fields(spec, (), ("style", "components", "references"))
    packages = scope.get("allowedPackages", [])
    require(text_list(packages) and all(PACKAGE.fullmatch(p) for p in packages), "Invalid package list.")
    groups = {}
    for key, kind in (("components", "component"), ("style", "style"), ("references", "reference")):
        ids = ([spec[key]] if key in spec else []) if key == "style" else spec.get(key, [])
        require(text_list(ids, 8) and len(set(ids)) == len(ids), "Invalid source list.")
        for source in ids:
            require(valid_id(source) and source in libraries, "Unknown library.")
            groups.setdefault(source, {})[kind] = ids.index(source)
    return groups


def resolve(project_root, platform, tags, role=None, profile=None, read_id=None):
    project = Path(project_root).resolve(strict=True)
    require(project.is_dir() and platform in PLATFORMS and text_list(list(tags))
            and (role is None or valid_id(role)), "Invalid request.")
    cfg, scope = project_config(project)
    result = dict(schemaVersion=1, status="standalone", selected=[], warnings=[])
    if not scope or not scope.get("profiles"):
        require(read_id is None, "Read denied.")
        return result
    limits = budgets(cfg)
    candidates = {k: [] for k in USAGES}
    for source, kinds in sources(cfg, scope, profile).items():
        spec = cfg["libraries"][source]
        fields(spec, ("provider", "root"))
        require(spec["provider"] == "local" and isinstance(spec["root"], str), "Expected local provider.")
        root = Path(spec["root"])
        require(root.is_absolute() and root.resolve() == root and not root.is_relative_to(project)
                and not project.is_relative_to(root), "Invalid library root.")
        if not root.is_dir() or not (root / "library.json").exists():
            result["warnings"].append("An approved library is unavailable.")
            continue
        for item in validate(read_json(safe_item(root, "library.json"))):
            kind = item["kind"]
            if kind not in kinds or platform not in item["platforms"]:
                continue
            overlap = len(tags.intersection(t.casefold() for t in item["tags"]))
            if kind == "reference" and not overlap:
                continue
            record = dict(id=source + "/" + item["id"], kind=kind, usage=item["usage"])
            path = None
            if kind == "component":
                if role != item["role"] or item["module"] not in scope.get("allowedPackages", []):
                    continue
                record.update(module=item["module"], availability="unverified")
                record["export"] = item["export"]
            else:
                path = safe_item(root, item["path"])
                record["relativePath"] = item["path"]
            candidates[kind].append((kinds[kind], -overlap, record["id"], record, path))

    # Give each kind a turn before filling the remaining shared budget.
    queues = [sorted(items, reverse=True) for items in candidates.values()]
    while any(queues) and len(result["selected"]) < limits["maxEntries"]:
        for queue in queues:
            if not queue or len(result["selected"]) >= limits["maxEntries"]:
                continue
            _, _, _, record, path = queue.pop()
            image = path and path.suffix.lower() in IMAGE_EXTENSIONS
            if path:
                size = path.stat().st_size
                if image:
                    if size > MAX_IMAGE or not limits["maxImageEntries"]:
                        continue
                    limits["maxImageEntries"] -= 1
                elif size > limits["maxTextBytes"]:
                    continue
                else:
                    limits["maxTextBytes"] -= size
            result["selected"].append(record)
            if read_id == record["id"]:
                require(path and not image, "Only selected text entries can be read.")
                result["content"] = read_bounded(path, size).decode("utf-8")
    require(read_id is None or "content" in result, "Read denied.")
    result["status"] = "partial" if result["warnings"] else "matched" if result["selected"] else "empty"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--platform", required=True, choices=sorted(PLATFORMS))
    parser.add_argument("--task", required=True, choices=sorted(TASKS))
    parser.add_argument("--tags", default="")
    for flag in ("role", "profile", "read-id"):
        parser.add_argument("--" + flag)
    args = parser.parse_args()
    try:
        tags = {s.strip().casefold() for s in args.tags.split(",") if s.strip()}
        print(json.dumps(resolve(args.project_root, args.platform, tags, args.role, args.profile, args.read_id)))
    except (ContextError, OSError, ValueError, RuntimeError) as exc:
        warning = str(exc) if isinstance(exc, ContextError) else "Library operation failed."
        print(json.dumps(dict(schemaVersion=1, status="error", selected=[], warnings=[warning])))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
