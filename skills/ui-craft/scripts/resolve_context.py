#!/usr/bin/env python3
"""Select authorized local design references. No network or external dependencies."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys

PLATFORMS = {"web", "ios", "android", "unknown"}
TASKS = {"new-ui", "new-screen", "redesign", "component", "review", "small-edit", "design-system", "implement"}
KINDS = {"preference", "observation", "project-guide", "image"}
TEXT_EXTENSIONS = {".md", ".txt", ".json"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
DEFAULTS = {"maxEntries": 8, "maxTextBytes": 24000, "maxImageEntries": 2}
HARD_LIMITS = {"maxEntries": 20, "maxTextBytes": 100000, "maxImageEntries": 6}
ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$")
MAX_JSON = 256_000
MAX_IMAGE = 12_000_000


class ContextError(Exception):
    """Safe, non-sensitive diagnostic."""


def require(condition, message):
    if not condition:
        raise ContextError(message)


def fields(obj, required, optional=()):
    require(isinstance(obj, dict), "Expected an object.")
    require(set(required) <= obj.keys() <= set(required) | set(optional), "Unexpected or missing field.")


def text_list(value, max_items=32):
    return (isinstance(value, list) and len(value) <= max_items and
            all(isinstance(item, str) and 0 < len(item) <= 80 for item in value))


def read_bounded(path, limit):
    """Read regular files only; refuse final symlinks and oversized content."""
    if path.is_symlink():
        raise ContextError("Symbolic links are not allowed.")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as handle:
            info = os.fstat(handle.fileno())
            require(stat.S_ISREG(info.st_mode), "Expected a regular file.")
            require(info.st_size <= limit, "File exceeds size limit.")
            data = handle.read(limit + 1)
            require(len(data) <= limit, "File exceeds size limit.")
            return data
    except OSError as exc:
        raise ContextError("A required local file is not readable.") from exc


def json_unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key.")
        result[key] = value
    return result


def read_json(path, limit=MAX_JSON):
    try:
        return json.loads(read_bounded(path, limit), object_pairs_hook=json_unique)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ContextError("Invalid JSON or encoding.") from exc


def safe_item(root, relative):
    require(isinstance(relative, str) and 0 < len(relative) <= 512, "Invalid entry path.")
    require(not any(c in relative for c in ("\\", ":", "\x00")), "Unsafe entry path.")
    parts = relative.split("/")
    require(all(p not in ("", ".", "..") for p in parts), "Unsafe entry path.")
    p = PurePosixPath(relative)
    require(not p.is_absolute(), "Absolute entry paths are not allowed.")
    current = root
    for part in p.parts:
        current = current / part
        require(not current.is_symlink(), "Symbolic links are not allowed.")
    try:
        resolved = current.resolve(strict=True)
        require(resolved.is_relative_to(root), "Entry escapes the vault.")
        require(resolved.is_file(), "Entry is not a regular file.")
        return resolved
    except OSError as exc:
        raise ContextError("Indexed entry is unavailable.") from exc


def default_config():
    override = os.environ.get("UI_CRAFT_CONFIG")
    if override:
        p = Path(override)
        require(p.is_absolute(), "Config override must be absolute.")
        return p, True
    if os.name == "nt" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "ui-craft" / "config.json", False
    return Path.home() / ".config" / "ui-craft" / "config.json", False


def standalone(reason):
    return {"schemaVersion": 1, "status": "standalone", "selected": [], "warnings": [reason]}


def validate_entry(entry):
    fields(entry, ("id", "path", "kind", "tags", "platforms", "projects", "usage", "sharePolicy", "source"))
    require(isinstance(entry["id"], str) and ID_RE.fullmatch(entry["id"]), "Invalid entry ID.")
    require(isinstance(entry["kind"], str) and entry["kind"] in KINDS, "Invalid entry kind.")
    require(text_list(entry["tags"]) and text_list(entry["platforms"]) and text_list(entry["projects"]), "Invalid entry scope.")
    require(bool(entry["projects"]) and bool(entry["platforms"]), "Empty entry scope.")
    require(all(p in PLATFORMS for p in entry["platforms"]), "Invalid platform.")
    require(entry["usage"] == "inspiration-only" and entry["sharePolicy"] == "private", "Unsupported entry usage or sharing policy.")
    require(isinstance(entry["source"], str) and 0 < len(entry["source"]) <= 1024, "Invalid source.")
    require(isinstance(entry["path"], str), "Invalid entry path.")


def project_config(project):
    config_path, explicit = default_config()
    if not config_path.exists() and not config_path.is_symlink():
        require(not explicit, "Explicit configuration is missing.")
        return None, None
    cfg = read_json(config_path)
    require(isinstance(cfg, dict), "Invalid config.")
    version = cfg.get("schemaVersion")
    require(type(version) is int and version in (1, 2) and type(cfg.get("enabled")) is bool, "Unsupported config.")
    fields(cfg, ("schemaVersion", "enabled"), ("vaultRoot", "projects", "limits") + (("libraries",) if version == 2 else ()))
    if not cfg["enabled"]:
        return None, None
    require(not config_path.resolve().is_relative_to(project), "User config must be outside the application.")
    require(isinstance(cfg.get("projects"), dict), "Missing project allowlist.")
    for key, value in cfg["projects"].items():
        require(Path(key).is_absolute(), "Allowlist paths must be absolute.")
        fields(value, ("id", "allowVault"), ("profiles", "defaultProfile", "allowedPackages") if version == 2 else ())
        require(isinstance(value["id"], str) and ID_RE.fullmatch(value["id"]) and type(value["allowVault"]) is bool, "Invalid project allowlist entry.")
    scope = cfg["projects"].get(str(project))
    if not scope:
        return None, None
    optout = project / ".ui-craft.local.json"
    if optout.exists() or optout.is_symlink():
        local = read_json(optout, 4096)
        fields(local, ("enabled",))
        require(local["enabled"] is False, "Project overrides may only disable private access.")
        return None, None
    return cfg, scope


def budgets(cfg):
    limits = dict(DEFAULTS)
    supplied = cfg.get("limits", {})
    fields(supplied, (), DEFAULTS)
    for key, value in supplied.items():
        require(type(value) is int and 0 <= value <= HARD_LIMITS[key], "Invalid context budget.")
        limits[key] = value
    return limits


def resolve(project_root, platform, tags, read_id=None):
    project = Path(project_root).resolve(strict=True)
    require(project.is_dir(), "Project root must be a directory.")
    cfg, scope = project_config(project)
    if not scope or not scope["allowVault"]:
        return standalone("No authorized vault for this project.")
    limits = budgets(cfg)
    raw_root = cfg.get("vaultRoot")
    require(isinstance(raw_root, str) and Path(raw_root).is_absolute(), "Vault root must be absolute.")
    raw = Path(raw_root)
    require(not raw.is_symlink(), "Vault root cannot be a symbolic link.")
    if not raw.exists():
        return standalone("Authorized vault is unavailable.")
    root = raw.resolve(strict=True)
    require(root.is_dir() and not root.is_relative_to(project) and not project.is_relative_to(root), "Vault and application must be separate directories.")
    manifest = read_json(safe_item(root, "vault.json"))
    fields(manifest, ("schemaVersion", "entries"))
    require(type(manifest["schemaVersion"]) is int and manifest["schemaVersion"] == 1 and isinstance(manifest["entries"], list) and len(manifest["entries"]) <= 2000, "Invalid vault manifest.")
    entries, seen = [], set()
    for entry in manifest["entries"]:
        validate_entry(entry)
        require(entry["id"] not in seen, "Duplicate reference ID.")
        seen.add(entry["id"])
        # Validate every indexed path shape; do not open unrelated files.
        rel = entry["path"]
        require(rel and len(rel) <= 512 and not any(c in rel for c in ("\\", ":", "\x00")) and all(p not in ("", ".", "..") for p in rel.split("/")), "Unsafe indexed path.")
        if scope["id"] not in entry["projects"] and "*" not in entry["projects"]:
            continue
        if platform != "unknown" and platform not in entry["platforms"]:
            continue
        overlap = tags & {x.casefold() for x in entry["tags"]}
        project_specific = scope["id"] in entry["projects"]
        if entry["kind"] not in {"preference", "project-guide"} and not overlap:
            continue
        path = safe_item(root, rel)
        image = entry["kind"] == "image"
        require(path.suffix.lower() in (IMAGE_EXTENSIONS if image else TEXT_EXTENSIONS), "Unsupported indexed file type.")
        size = path.stat().st_size
        tier = 0 if entry["kind"] in {"preference", "project-guide"} and project_specific else 1 if entry["kind"] in {"preference", "project-guide"} else 2
        score = 6 * project_specific + 4 * (platform in entry["platforms"]) + 2 * len(overlap)
        entries.append((tier, -score, entry["id"], entry, size, image))
    selected, bytes_used, images, warnings = [], 0, 0, []
    for _, _, _, entry, size, image in sorted(entries):
        if len(selected) >= limits["maxEntries"]:
            break
        if image:
            if size > MAX_IMAGE or images >= limits["maxImageEntries"]:
                continue
            images += 1
        else:
            if bytes_used + size > limits["maxTextBytes"]:
                continue
            bytes_used += size
        selected.append({"id": entry["id"], "relativePath": entry["path"], "kind": entry["kind"], "usage": "inspiration-only", "reason": "Matched approved project and design context."})
    result = {"schemaVersion": 1, "status": "personalized", "selected": selected, "warnings": warnings}
    if read_id is not None:
        item = next((x for x in selected if x["id"] == read_id), None)
        require(item is not None, "Requested entry is not in the selected context.")
        require(item["kind"] != "image", "Use an authorized local image viewer for selected images.")
        try:
            result["content"] = read_bounded(safe_item(root, item["relativePath"]), limits["maxTextBytes"]).decode("utf-8")
        except UnicodeError as exc:
            raise ContextError("Reference note is not UTF-8.") from exc
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--platform", required=True, choices=sorted(PLATFORMS))
    parser.add_argument("--task", required=True, choices=sorted(TASKS))
    parser.add_argument("--tags", default="")
    parser.add_argument("--read-id", help="Read text for an entry selected by the same query.")
    args = parser.parse_args()
    tags = {x.strip().casefold() for x in args.tags.split(",") if x.strip()}
    try:
        require(len(tags) <= 32 and all(len(tag) <= 80 for tag in tags), "Invalid query tags.")
        result = resolve(args.project_root, args.platform, tags, args.read_id)
        if args.read_id is not None and result["status"] != "personalized":
            raise ContextError("Reference reading is not authorized.")
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (ContextError, OSError, RuntimeError) as exc:
        message = str(exc) if isinstance(exc, ContextError) else "Local context operation failed."
        print(json.dumps({"schemaVersion": 1, "status": "error", "selected": [], "warnings": [message]}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
