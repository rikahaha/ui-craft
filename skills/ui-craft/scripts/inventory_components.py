#!/usr/bin/env python3
"""Bounded, filename-only UI discovery for an explicitly selected project."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

UI_DIRS = {"components", "component", "ui", "views", "screens", "widgets",
           "blocks", "design-system", "designsystem", "primitives", "composables",
           "layouts", "shared-ui", "uikit"}
LOCALE_DIRS = {"locale", "locales", "localization", "l10n", "i18n", "translations", "messages", "strings"}
THEME_DIRS = {"themes", "theme", "tokens", "design-tokens", "styles"}
PAGE_DIRS = {"pages", "app", "screens", "routes"}
SKIP = {"node_modules", "vendor", "vendors", "dist", "build", "coverage",
        "deriveddata", "pods", "target", "bin", "obj", "venv", "__pycache__",
        "reference-vault", "design-vault", "private-vault", "fixtures-private"}
SOURCE = {".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte", ".astro",
          ".swift", ".kt", ".kts", ".dart", ".java", ".html", ".xaml"}
LOCALE_EXT = {".json", ".yaml", ".yml", ".po", ".pot", ".strings", ".stringsdict",
              ".xcstrings", ".arb", ".xml", ".ts", ".js"}
THEME_EXT = {".css", ".scss", ".sass", ".less", ".json", ".ts", ".js", ".swift", ".kt", ".dart"}
MANIFESTS = {"package.json", "pnpm-workspace.yaml", "pubspec.yaml", "package.swift",
             "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
             "tsconfig.json", "components.json"}
COMPONENT_SUFFIXES = ("button", "view", "screen", "field", "dialog", "picker", "menu",
                      "card", "panel", "row", "list", "sheet", "toolbar", "block",
                      "header", "footer", "toggle", "input", "component", "widget")
CATEGORIES = ("components", "blocks", "pages", "localization", "theming",
              "stories_tests", "project_config", "navigation", "state")


def classify(relative):
    """Return one candidate category; paths are hints, not parsed source code."""
    path = Path(relative)
    name = path.name.lower()
    ext = path.suffix.lower()
    parts = {p.lower() for p in path.parts[:-1]}
    stem = path.stem
    if name in MANIFESTS or name.endswith((".xcodeproj", ".pbxproj")):
        return "project_config"
    if (re.search(r"\.(stories|story|test|spec)\.", name)
            or re.match(r"^(playwright|vitest|jest|storybook)\.config\.", name)
            or name.endswith(("tests.swift", "test.kt", "_test.dart"))
            or (parts & {"tests", "__tests__", "previews"} and ext in SOURCE)):
        return "stories_tests"
    if ext in LOCALE_EXT and (parts & LOCALE_DIRS or name.endswith((".xcstrings", ".strings", ".stringsdict", ".arb"))
                              or name in {"strings.xml", "plurals.xml", "i18n.ts", "i18n.js", "localization.ts"}):
        return "localization"
    if ext in THEME_EXT and (parts & THEME_DIRS or any(word in name for word in ("theme", "tokens", "colors", "typography"))
                             or name in {"globals.css", "global.css"}):
        return "theming"
    if ext not in SOURCE:
        return None
    if "blocks" in parts or stem.lower().endswith("block"):
        return "blocks"
    if parts & UI_DIRS or stem.lower().endswith(COMPONENT_SUFFIXES) or (stem and stem[0].isupper() and ext in {".tsx", ".jsx", ".vue", ".svelte"}):
        return "components"
    if parts & PAGE_DIRS:
        return "pages"
    if parts & {"navigation", "routers", "routing"} or re.search(r"router|navigation|routes", name):
        return "navigation"
    if parts & {"state", "stores", "viewmodels"} or re.search(r"viewmodel|store|reducer", name):
        return "state"
    return None


def scan(root, max_files=12000, max_results=300, max_depth=12):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Project root is not a directory.")
    results = {name: [] for name in CATEGORIES}
    inspected = 0
    directories = 0
    matched = 0
    warnings = set()

    def onerror(_error):
        warnings.add("Some directories could not be inspected.")

    for current, dirs, files in os.walk(root, topdown=True, followlinks=False, onerror=onerror):
        directories += 1
        if directories > max_files:
            warnings.add("Directory inspection budget reached.")
            break
        current = Path(current)
        depth = len(current.relative_to(root).parts)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d.lower() not in SKIP
                         and not (current / d).is_symlink())
        if depth >= max_depth and dirs:
            dirs[:] = []
            warnings.add("Depth budget reached.")
        for name in sorted(files):
            if name.startswith("."):
                continue
            if inspected >= max_files:
                warnings.add("File inspection budget reached.")
                break
            inspected += 1
            candidate = current / name
            if candidate.is_symlink() or not candidate.is_file():
                continue
            relative = candidate.relative_to(root).as_posix()
            category = classify(relative)
            if category is None:
                continue
            if matched >= max_results:
                warnings.add("Candidate output budget reached.")
                continue
            results[category].append(relative)
            matched += 1
        if inspected >= max_files:
            warnings.add("File inspection budget reached.")
            break
    for items in results.values():
        items.sort()
    return {"schemaVersion": 1, "status": "partial" if warnings else "scanned",
            "method": "filename-heuristics", "filesInspected": inspected,
            "directoriesInspected": directories, "candidates": results,
            "warnings": sorted(warnings),
            "limitations": ["No source contents or dependencies were read.",
                            "Candidates require manual code/API inspection.",
                            "Missing candidates do not prove absence of reusable code."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--max-files", type=int, default=12000)
    parser.add_argument("--max-results", type=int, default=300)
    parser.add_argument("--max-depth", type=int, default=12)
    args = parser.parse_args()
    if not (1 <= args.max_files <= 50000 and 1 <= args.max_results <= 1000
            and 1 <= args.max_depth <= 24):
        parser.error("Invalid scan budget.")
    try:
        print(json.dumps(scan(args.project_root, args.max_files, args.max_results, args.max_depth),
                         ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, RuntimeError):
        print(json.dumps({"schemaVersion": 1, "status": "error",
                          "warnings": ["Selected project could not be inspected."]}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
