from pathlib import Path
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/ui-craft"


def entry_routes(text):
    paths = set(re.findall(r"(?:references|workflows|assets)/[a-z0-9/-]+\.md", text))
    workflow_section = text.split("## Scope and mode", 1)[1].split("## Architecture gate", 1)[0]
    paths.update("workflows/" + name for name in re.findall(r"\bmode-[a-z-]+\.md", workflow_section))
    for section, group in re.findall(r"## (?:Architecture|Design|Verification) — references/([a-z]+)/\n(.*?)(?=\n## |\Z)", text, re.S):
        paths.update(f"references/{section}/{name}" for name in re.findall(r"(?<![/\w-])([a-z][a-z-]+\.md)", group))
    return paths


class RepositoryTests(unittest.TestCase):
    def test_skill_manifest_and_routing(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertRegex(text, r"^---\nname: ui-craft\ndescription: .+\n---")
        refs = SKILL / "references"
        self.assertEqual({p.name for p in refs.iterdir() if p.is_dir()},
                         {"architecture", "design", "verification"})
        self.assertEqual(list(refs.glob("*.md")), [])
        docs = [SKILL / "SKILL.md", *refs.rglob("*.md"),
                *(SKILL / "workflows").glob("*.md")]
        all_refs = entry_routes(text)
        for path in all_refs:
            self.assertTrue((SKILL / path).is_file(), path)
        for doc in docs:
            paths = re.findall(r"(?:references|workflows|assets)/[a-z0-9/-]+\.md",
                               doc.read_text())
            for path in paths:
                self.assertTrue((SKILL / path).is_file(), f"{doc.name}: {path}")
        # Every canonical reference or workflow is directly discoverable
        # from the entry point; do not require recursive file loading.
        for doc in docs[1:]:
            self.assertIn(doc.relative_to(SKILL).as_posix(), all_refs)
        for name in ("resolve_context.py", "inventory_components.py", "component_index.py"):
            self.assertTrue((SKILL / "scripts" / name).is_file())

    def test_verification_topics_are_distinct_and_routed(self):
        refs = SKILL / "references" / "verification"
        self.assertTrue({
            "unit-testing.md", "screenshot-testing.md",
            "component-testing.md", "quality-rubric.md",
        }.issubset({p.name for p in refs.glob("*.md")}))
        entry = (SKILL / "SKILL.md").read_text()
        for doc in refs.glob("*.md"):
            self.assertIn(doc.relative_to(SKILL).as_posix(), entry_routes(entry))

    def test_skill_templates_are_read_only(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertIn("Treat skill assets as read-only templates.", text)
        for path in (SKILL / "assets").glob("*.md"):
            self.assertTrue(path.read_text().strip())

    def test_local_markdown_links(self):
        for path in ROOT.rglob("*.md"):
            if any(part in {".git", "__pycache__", ".pytest_cache"}
                   for part in path.relative_to(ROOT).parts):
                continue
            for target in re.findall(r"\]\(([^ )]+)\)", path.read_text()):
                if "://" in target or target.startswith("#"):
                    continue
                relative = target.split("#", 1)[0]
                self.assertTrue((path.parent / relative).exists(),
                                f"{path.relative_to(ROOT)}: {target}")

    def test_portable_project_installation(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            installed = project / ".agents/skills/ui-craft"
            shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            source = project / "components"
            source.mkdir()
            (source / "Button.tsx").write_text(
                "export function Button() { return <button>Save</button>; }")
            env = dict(os.environ, HOME=str(project), XDG_CACHE_HOME=str(project / ".cache"))
            env.pop("UI_CRAFT_CONFIG", None)
            env.pop("APPDATA", None)
            env["USERPROFILE"] = str(project)

            def run(script, args):
                output = subprocess.check_output(
                    [sys.executable, str(installed / "scripts" / script),
                     "--project-root", str(project), *args],
                    cwd=project, env=env, text=True)
                return json.loads(output)

            index = run("component_index.py", ["--query", "button"])
            self.assertIn("components/Button.tsx", [item["path"] for item in index["matches"]])
            context = run("resolve_context.py", ["--platform", "web", "--task", "review"])
            self.assertEqual(context["status"], "standalone")
            self.assertEqual(context["selected"], [])

    def test_json_documents_parse(self):
        for path in ROOT.rglob("*.json"):
            json.loads(path.read_text())

    def test_no_private_config_or_vault_checkout(self):
        ignored_dirs = {".git", "__pycache__", ".pytest_cache"}
        for path in ROOT.rglob("*"):
            if any(part in ignored_dirs for part in path.relative_to(ROOT).parts):
                continue
            self.assertNotIn(path.name, {".ui-craft.local.json", ".ui-craft-private", "reference-vault", ".env"})
            if path.name == "vault.json":
                self.assertEqual(path.parent, ROOT / "examples/demo-vault")


if __name__ == "__main__":
    unittest.main()
