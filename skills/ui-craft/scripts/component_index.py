#!/usr/bin/env python3
"""Local, bounded component hints. No dependencies, network or source execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import posixpath
import subprocess
import tempfile
import unicodedata

from inventory_components import classify, scan, SKIP

VERSION = 3
MAX_ENTRIES = 2000
MAX_BYTES = 96 * 1024
MAX_CACHE = 8 * 1024 * 1024
LAYERS = {"components", "blocks", "pages"}
ALIASES = (
    {"locale", "language", "i18n", "translation"},
    {"select", "picker", "dropdown", "combobox"},
    {"dialog", "modal", "sheet", "popover"},
    {"input", "field", "textbox"},
    {"nav", "navigation", "header", "toolbar", "back"},
    {"switch", "toggle", "checkbox"},
    {"loading", "spinner", "skeleton"},
    {"card", "tile", "panel"},
)
IDENT = r"[A-Za-z_$][\w$]*"


# Small role lexicon; unknown multilingual intent must be translated by the caller.
LOCAL_ROLES = {
    "返回": "back", "戻る": "back", "戻り": "back", "按钮": "button", "按鈕": "button",
    "ボタン": "button", "导航": "navigation", "導覽": "navigation", "ナビ": "navigation",
    "语言": "language", "語言": "language", "言語": "language", "选择": "picker",
    "選択": "picker", "搜索": "search", "検索": "search", "弹窗": "dialog",
    "ダイアログ": "dialog", "主题": "theme", "テーマ": "theme",
    "列表": "list", "リスト": "list", "卡片": "card", "カード": "card",
}


def words(value):
    value = unicodedata.normalize("NFKC", value)
    for phrase, role in LOCAL_ROLES.items():
        value = value.replace(phrase, " " + role + " ")
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", value)
    value = re.sub(r"([A-Z])([A-Z][a-z])", r"\1 \2", value)
    return set(re.findall(r"[a-z0-9]+", value.lower()))


def safe_source(root, relative):
    p = Path(relative)
    if len(relative) > 500 or p.is_absolute() or not p.parts or any(
        part in {".", ".."} or part.startswith(".") or part.lower() in SKIP
        for part in p.parts
    ):
        return None
    current = root
    for part in p.parts:
        current = current / part
        if current.is_symlink():
            return None
    if not current.is_file():
        return None
    return current


# Static ESM only. Keep relative module paths for matching, never package names.
ES_IMPORT = re.compile(
    r"""(?m)(?:^|;)[ \t]*import\s+(?!type\b)([^;'"\x60]{1,1000}?)\s+from\s+['"]([^'"\n]{1,500})['"]"""
)


def import_hints(relative, text, usage):
    targets = set()
    for spec, module in ES_IMPORT.findall(text):
        # Explicit bindings must never fall back to global name matching.
        for item in spec.replace("{", "").replace("}", "").split(","):
            binding = item.strip().split()
            if binding:
                usage.discard(binding[-1])
        if module.startswith(("./", "../")):
            target = posixpath.normpath(posixpath.join(posixpath.dirname(relative), module))
            if target != ".." and not target.startswith("../"):
                targets.add(target)
    return sorted(targets)[:64]


def imports_file(consumer, path):
    if path in consumer.get("imports", []):
        return True
    if Path(path).suffix not in {".tsx", ".ts", ".jsx", ".js", ".vue", ".svelte"}:
        return False
    stem = posixpath.splitext(path)[0]
    return any(t == stem or t + "/index" == stem for t in consumer.get("imports", []))


def hints(root, relative):
    category = classify(relative)
    if category not in LAYERS:
        return None
    p = safe_source(root, relative)
    if p is None:
        return None
    try:
        with p.open("rb") as f:
            data = f.read(MAX_BYTES + 1)
    except OSError:
        return None
    if len(data) > MAX_BYTES:
        return {"path": relative, "kind": category, "names": [p.stem],
                "partial": True}
    text = data.decode("utf-8", errors="replace")
    names = set()
    # Common TS/JS, SwiftUI, Compose and Dart declaration patterns. Not an AST.
    for pat in (
        rf"\b(?:export\s+(?:default\s+)?)?(?:function|class|struct|const|val|fun)\s+({IDENT})",
        rf"\bexport\s*\{{\s*({IDENT})",
    ):
        names.update(n for n in re.findall(pat, text) if n[0].isupper() and len(n) <= 80)
    if not names:
        names.add(p.stem)
    props = set()
    variants = {}
    for match in re.finditer(r"\b(?:interface|type)\s+\w*Props\s*(?:=\s*)?\{([^{}]{0,4000})\}", text):
        body = match.group(1)
        props.update(re.findall(rf"\b({IDENT})\??\s*:", body))
        for variant in re.finditer(r"""\b(variant|size|tone|intent)\??\s*:\s*((?:['"][A-Za-z0-9_-]{1,32}['"]\s*(?:\|\s*)?)+)""", body):
            variants[variant.group(1)] = re.findall(r"""['"]([A-Za-z0-9_-]{1,32})['"]""", variant.group(2))[:10]
    for match in re.finditer(r"\bdefineProps\s*<\s*\{([^{}]{0,4000})\}", text):
        props.update(re.findall(rf"\b({IDENT})\??\s*:", match.group(1)))
    # Only identifiers, not source snippets, comments, or arbitrary literals.
    usage = set(re.findall(r"<([A-Z][\w$.]*)\b", text))
    usage.update(re.findall(r"\b([A-Z][\w]*)\s*\(", text))
    usage.difference_update(names)
    imports = import_hints(relative, text, usage) if p.suffix in {
        ".tsx", ".ts", ".jsx", ".js", ".vue", ".svelte"
    } else []
    return {"path": relative, "kind": category, "names": sorted(names)[:12],
            "imports": imports, "props": sorted(p for p in props if len(p) <= 80)[:24], "variants": variants,
            "uses": sorted(n for n in usage if len(n) <= 80)[:32]}


def git(root, *args):
    try:
        result = subprocess.run(["git", "-C", str(root), *args],
                                capture_output=True, timeout=5, check=True)
        if len(result.stdout) > 2_000_000:
            return None
        return result.stdout.decode("utf-8", errors="surrogateescape")
    except (OSError, subprocess.SubprocessError):
        return None


def git_candidates(root):
    """Use names from Git, including nonignored new files, not a filesystem walk."""
    top = git(root, "rev-parse", "--show-toplevel")
    if not top:
        if any((parent / ".git").exists() for parent in (root, *root.parents)):
            raise RuntimeError("Git inventory unavailable")
        return None
    visible = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", ".")
    if visible is None:
        # A failed Git query must not fall back to scanning ignored files.
        raise RuntimeError("Git inventory unavailable")
    files = sorted(set(visible.split("\0")) - {""})
    partial = len(files) > 12000
    candidates = {}
    for relative in files[:12000]:
        category = classify(relative)
        if category and safe_source(root, relative) is not None:
            candidates[relative] = category
    return candidates, partial


def signature(root, relative):
    path = safe_source(root, relative)
    if path is None:
        return None
    try:
        stat = path.stat()
        return [stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size]
    except OSError:
        return None


def profile(candidates):
    """Bounded path hints, not verified framework or command detection."""
    groups = {}
    for path, category in sorted(candidates.items()):
        group = groups.setdefault(category, [])
        if len(group) < 4:
            group.append(path)
    return groups


def cache_path(root):
    base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    digest = hashlib.sha256(os.fsencode(str(root))).hexdigest()[:32]
    return base / "ui-craft" / "component-index" / (digest + ".json")


def valid_cache(data):
    if not isinstance(data, dict) or data.get("version") != VERSION:
        return False
    entries = data.get("entries")
    candidates = data.get("candidates")
    signatures = data.get("signatures")
    if not (isinstance(entries, dict) and len(entries) <= MAX_ENTRIES
            and isinstance(candidates, dict) and len(candidates) <= 12000
            and isinstance(signatures, dict) and len(signatures) <= MAX_ENTRIES
            and isinstance(data.get("partial"), bool)
            and isinstance(data.get("git"), bool)):
        return False

    def strings(value, limit):
        return isinstance(value, list) and len(value) <= limit and all(isinstance(v, str) for v in value)

    for path, kind in candidates.items():
        if not isinstance(path, str) or kind not in {
            "components", "blocks", "pages", "localization", "theming",
            "stories_tests", "project_config", "navigation", "state"
        }:
            return False
    for path, value in signatures.items():
        if path not in entries or not isinstance(value, list) or len(value) != 3 or not all(isinstance(v, int) for v in value):
            return False
    for path, entry in entries.items():
        if not (isinstance(entry, dict) and path in candidates and entry.get("path") == path
                and entry.get("kind") in LAYERS and strings(entry.get("names"), 12)
                and strings(entry.get("props", []), 24) and strings(entry.get("uses", []), 32)
                and strings(entry.get("imports", []), 64)
                and isinstance(entry.get("variants", {}), dict)
                and all(strings(v, 10) for v in entry.get("variants", {}).values())
                and path in signatures):
            return False
    return True


def load_cache(path):
    try:
        if path.is_symlink() or path.stat().st_size > MAX_CACHE:
            return None
        data = json.loads(path.read_text())
        return data if valid_cache(data) else None
    except (OSError, ValueError, AttributeError, TypeError):
        return None


def save_cache(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(data, out, ensure_ascii=True, separators=(",", ":"))
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def refresh(root, old, force=False, paths=()):
    inventory = git_candidates(root)
    using_git = inventory is not None
    if old is None or force or old["git"] != using_git:
        old, force = None, True
    if using_git:
        candidates, partial = inventory
    elif old is None:
        discovery = scan(root, max_files=12000, max_results=MAX_ENTRIES, max_depth=12)
        candidates = {p: kind for kind, items in discovery["candidates"].items() for p in items}
        partial = discovery["status"] == "partial"
    else:
        # Without Git a cache is only a hint; refresh explicitly for unknown changes.
        candidates, partial = dict(old["candidates"]), old["partial"]
        for path in paths:
            kind = classify(path)
            if kind and safe_source(root, path):
                candidates[path] = kind
            else:
                candidates.pop(path, None)
        if not paths:
            return old, "cached_unverified"
    selected = sorted(p for p, kind in candidates.items() if kind in LAYERS)
    partial = partial or len(selected) > MAX_ENTRIES
    if len(candidates) > 12000:
        candidates = dict(sorted(candidates.items())[:12000])
        partial = True
        selected = [p for p in selected if p in candidates]
    entries, signatures = {}, {}
    previous_entries = old["entries"] if old else {}
    previous_signatures = old["signatures"] if old else {}
    explicit = set(paths)
    for path in selected[:MAX_ENTRIES]:
        sig = signature(root, path)
        if sig is None:
            continue
        if not force and path not in explicit and sig == previous_signatures.get(path):
            entry = previous_entries.get(path)
        else:
            entry = hints(root, path)
        if entry:
            entries[path], signatures[path] = entry, sig
    data = {"version": VERSION, "entries": entries, "signatures": signatures,
            "candidates": candidates, "git": using_git,
            "partial": partial or any(e.get("partial") for e in entries.values())}
    if old is None:
        return data, "built"
    if data == old:
        return old, "cached" if using_git else "cached_unverified"
    return data, "updated"


def search(data, query, limit, detailed=False):
    terms = words(query)
    expanded = set(terms)
    for group in ALIASES:
        if terms & group:
            expanded.update(group)
    scored = []
    for entry in data["entries"].values():
        primary = words(" ".join(entry["names"]) + " " + Path(entry["path"]).stem)
        other = words(entry["path"] + " " + " ".join(entry.get("props", [])))
        score = 8 * len(terms & primary) + 3 * len((expanded - terms) & primary)
        score += 2 * len(terms & other) + len((expanded - terms) & other)
        if score:
            scored.append((-score, entry["path"], entry))
    matches = []
    for _, _, entry in sorted(scored)[:limit]:
        if detailed:
            matches.append(detail(data, entry["path"]))
        else:
            matches.append({"path": entry["path"], "kind": entry["kind"],
                            "names": entry["names"][:3], **({"partial": True} if entry.get("partial") else {})})
    return matches


def detail(data, path):
    entry = data["entries"].get(path)
    if not entry:
        return None
    names = set(entry["names"])
    direct, inferred = [], []
    for e in data["entries"].values():
        if e["path"] == path:
            continue
        if imports_file(e, path):
            direct.append(e["path"])
        elif names.intersection(e.get("uses", [])):
            inferred.append(e["path"])
    public = {k: v for k, v in entry.items() if k != "imports"}
    return {**public, "uses": entry.get("uses", [])[:6],
            "directImporters": sorted(direct)[:4],
            "possibleConsumers": (sorted(direct) + sorted(inferred))[:4]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--query", default="", help="Component name or semantic role")
    parser.add_argument("--limit", type=int, default=4)
    parser.add_argument("--format", choices=("compact", "detailed"), default="compact")
    parser.add_argument("--detail", help="Inspect one indexed relative path")
    parser.add_argument("--profile", action="store_true", help="Show bounded project path hints")
    parser.add_argument("--refresh", action="store_true", help="Rebuild bounded index")
    parser.add_argument("--changed", action="append", default=[], help="Changed relative source path; repeatable")
    args = parser.parse_args()
    if not 1 <= args.limit <= 20 or len(args.query) > 200 or len(args.changed) > MAX_ENTRIES:
        parser.error("Invalid query or budget.")
    try:
        root = Path(args.project_root).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("Not a directory")
        path = cache_path(root)
        old = load_cache(path)
        data, status = refresh(root, old, args.refresh, args.changed)
        if data is not old:
            try:
                save_cache(path, data)
            except OSError:
                status += "_not_saved"
        result = {"status": status, "partial": data["partial"],
                  "indexed": len(data["entries"]),
                  "matches": search(data, args.query, args.limit, args.format == "detailed") if args.query else [],
                  "note": "Heuristic hints only; inspect source/API. No match is not proof of absence."}
        if args.detail:
            result["detail"] = detail(data, args.detail)
        if args.profile:
            result["profile"] = profile(data["candidates"])
            result["profileNote"] = "Path hints only; inspect current configuration and commands before use."
        if args.query and not words(args.query):
            result["queryNote"] = "Use English code identifiers or role keywords for unsupported language queries."
        print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    except (OSError, ValueError, RuntimeError):
        print(json.dumps({"status": "error", "note": "Use manual discovery."}))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
