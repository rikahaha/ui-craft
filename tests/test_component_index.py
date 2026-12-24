import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/ui-craft/scripts/component_index.py"


class ComponentIndexTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "app"
        self.root.mkdir()
        self.env = {**os.environ, "XDG_CACHE_HOME": str(Path(temp.name) / "cache")}

    def write(self, path, content):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)

    def run_index(self, query="", *args):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--project-root", str(self.root),
             "--query", query, *args], env=self.env, capture_output=True, text=True,
            timeout=15, check=True)
        return json.loads(result.stdout)

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], capture_output=True,
                       check=True, timeout=10)

    def init_git(self):
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("add", ".")
        self.git("commit", "-qm", "Initial")

    def test_same_name_imports(self):
        self.write("components/Button.tsx", "export function Button() {}")
        self.write("other/Button.tsx", "export default function Button() {}")
        self.write("pages/A.tsx", "import { Button as CTA } from '../components/Button'; <CTA/>")
        self.write("pages/B.tsx", "import { Button } from 'third-party'; <Button/>")
        self.write("pages/C.tsx", "import Button from '../other/Button'; <Button/>")
        self.write("pages/D.tsx", "import {\n Button\n} from '../components/Button'; <Button/>")
        self.write("pages/E.tsx", "import Button from '@/unknown'; <Button/>")
        self.init_git()
        detail = self.run_index("", "--detail", "components/Button.tsx")["detail"]
        self.assertEqual(detail["directImporters"], ["pages/A.tsx", "pages/D.tsx"])
        self.assertEqual(detail["possibleConsumers"], detail["directImporters"])
        self.assertEqual(self.run_index("", "--detail", "other/Button.tsx")["detail"]["possibleConsumers"], ["pages/C.tsx"])
        self.write("pages/A.tsx", "import { Button as CTA } from 'vendor'; <CTA/>")
        self.assertEqual(self.run_index("", "--detail", "components/Button.tsx")["detail"]["possibleConsumers"], ["pages/D.tsx"])

    def test_queries_props_variants_and_consumers(self):
        self.write("components/LocaleMenu.tsx", """
interface LocaleMenuProps { value: string; variant?: 'compact' | 'wide'; }
export function LocaleMenu() { return <div>PRIVATE_SOURCE_TEXT</div>; }
""")
        self.write("screens/Settings.tsx", "export function Settings() { return <LocaleMenu />; }")
        self.write("components/Other.tsx", "export const Other = () => null;")
        result = self.run_index("language picker", "--format", "detailed")
        self.assertEqual(result["status"], "built")
        match = result["matches"][0]
        self.assertEqual(match["path"], "components/LocaleMenu.tsx")
        self.assertIn("value", match["props"])
        self.assertEqual(match["variants"]["variant"], ["compact", "wide"])
        self.assertIn("screens/Settings.tsx", match["possibleConsumers"])
        self.assertNotIn("PRIVATE_SOURCE_TEXT", json.dumps(result))
        self.assertFalse((self.root / ".ui-craft").exists())
        self.assertEqual(self.run_index("language picker")["status"], "cached_unverified")

    def test_git_incremental_and_clean_cache(self):
        self.write("components/Button.tsx", "export function Button() { return null; }")
        self.init_git()
        self.assertEqual(self.run_index("button")["status"], "built")
        self.assertEqual(self.run_index("button")["status"], "cached")
        self.write("components/LocaleMenu.tsx", "export const LocaleMenu = () => null;")
        result = self.run_index("language")
        self.assertEqual(result["status"], "updated")
        self.assertEqual(result["matches"][0]["path"], "components/LocaleMenu.tsx")
        self.assertEqual(self.run_index("language")["status"], "cached")
        self.write("components/LocaleMenu.tsx", "export const LocaleMenuLarge = () => null;")
        self.assertIn("LocaleMenuLarge", self.run_index("language")["matches"][0]["names"])
        self.git("add", ".")
        self.git("commit", "-qm", "Add menu")
        self.run_index("language")
        self.git("mv", "components/LocaleMenu.tsx", "components/LanguagePicker.tsx")
        self.git("commit", "-qm", "Rename")
        result = self.run_index("language")
        self.assertEqual(result["matches"][0]["path"], "components/LanguagePicker.tsx")
        (self.root / "components/LanguagePicker.tsx").unlink()
        self.assertEqual(self.run_index("language")["matches"], [])
        self.git("checkout", "--", "components/LanguagePicker.tsx")
        self.assertTrue(self.run_index("language")["matches"])

    def test_non_git_refresh_and_bounds(self):
        self.write("components/Button.tsx", "export function Button() {}")
        self.run_index("button")
        self.write("components/ActionButton.tsx", "export function ActionButton() {}")
        result = self.run_index("button", "--changed", "components/ActionButton.tsx", "--limit", "1")
        self.assertEqual(result["indexed"], 2)
        self.assertEqual(len(result["matches"]), 1)
        (self.root / "components/Button.tsx").unlink()
        self.assertEqual(self.run_index("button", "--refresh")["indexed"], 1)

    def test_compact_detail_and_multilingual_roles(self):
        self.write("components/BackButton.tsx", "export function BackButton() {}")
        self.write("components/ActionButton.tsx", "export function ActionButton() {}")
        self.init_git()
        for query in ("返回按钮", "戻るボタン"):
            result = self.run_index(query)
            match = result["matches"][0]
            self.assertEqual(match["path"], "components/BackButton.tsx")
            self.assertNotIn("props", match)
        result = self.run_index("", "--detail", "components/BackButton.tsx")
        self.assertIn("props", result["detail"])
        self.assertIsNone(self.run_index("", "--detail", "../secret")["detail"])
        self.assertIn("queryNote", self.run_index("無関係"))

    def test_ignored_and_unignored_paths_refresh(self):
        self.write("README.md", "test")
        self.init_git()
        path = "components/TempButton.tsx"
        self.write(path, "export function TempButton() {}")
        self.assertTrue(self.run_index("button")["matches"])
        self.write(".gitignore", path + "\n")
        self.assertEqual(self.run_index("button")["matches"], [])
        self.assertEqual(self.run_index("button", "--changed", path)["matches"], [])
        self.write(".gitignore", "")
        self.assertTrue(self.run_index("button")["matches"])

    def test_malformed_cache_rebuilds(self):
        self.write("components/Button.tsx", "export function Button() {}")
        self.init_git()
        self.run_index("button")
        cache = next(Path(self.env["XDG_CACHE_HOME"]).rglob("*.json"))
        data = json.loads(cache.read_text())
        data["git"] = {"head": "broken"}
        cache.write_text(json.dumps(data))
        self.assertEqual(self.run_index("button")["status"], "built")
        data = json.loads(cache.read_text())
        data["entries"]["components/Button.tsx"]["props"] = 123
        cache.write_text(json.dumps(data))
        self.assertEqual(self.run_index("button")["status"], "built")

    def test_profile_refresh_and_privacy(self):
        for path in ("package.json", "src/router.ts", "src/store.ts",
                     "src/locales/en.json", "src/theme/colors.ts",
                     "vitest.config.ts", "components/Button.tsx"):
            self.write(path, "PRIVATE_CONTENT")
        self.init_git()
        result = self.run_index("", "--profile")
        self.assertEqual(result["profile"]["navigation"], ["src/router.ts"])
        self.assertEqual(result["profile"]["state"], ["src/store.ts"])
        self.assertIn("vitest.config.ts", result["profile"]["stories_tests"])
        self.assertNotIn("PRIVATE_CONTENT", json.dumps(result))
        self.write("src/locales/ja.json", "{}")
        self.assertIn("src/locales/ja.json", self.run_index("", "--profile")["profile"]["localization"])
        (self.root / "src/router.ts").unlink()
        self.assertNotIn("navigation", self.run_index("", "--profile")["profile"])

    def test_nested_git_project(self):
        self.write("app/components/BackButton.tsx", "export function BackButton() {}")
        self.write("other/components/OtherButton.tsx", "export function OtherButton() {}")
        self.init_git()
        self.root = self.root / "app"
        result = self.run_index("button")
        self.assertEqual([m["path"] for m in result["matches"]], ["components/BackButton.tsx"])
        self.assertEqual(self.run_index("button")["status"], "cached")

    def test_private_paths_symlinks_and_oversize(self):
        self.write("reference-vault/PrivateButton.tsx", "export const PrivateButton = 1")
        self.write("components/BigButton.tsx", "x" * (97 * 1024))
        other = self.root.parent / "SecretButton.tsx"
        other.write_text("export const SecretButton = 1")
        (self.root / "components/LinkedButton.tsx").symlink_to(other)
        result = self.run_index("button", "--changed", "../SecretButton.tsx")
        self.assertEqual(result["indexed"], 1)
        self.assertTrue(result["matches"][0]["partial"])
        result = self.run_index("button", "--changed", "reference-vault/PrivateButton.tsx",
                                "--changed", "components/LinkedButton.tsx")
        self.assertEqual(result["indexed"], 1)


if __name__ == "__main__":
    unittest.main()
