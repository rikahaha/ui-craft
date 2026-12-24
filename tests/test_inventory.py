import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/ui-craft/scripts/inventory_components.py"


class InventoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.app = self.root / "project"
        self.app.mkdir()

    def make(self, path):
        file = self.app / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("UNTRUSTED_SYNTHETIC_CONTENT")

    def scan(self, *args):
        p = subprocess.run([sys.executable, str(SCRIPT), "--project-root", str(self.app), *args],
                           capture_output=True, text=True, timeout=5)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_detects_candidates_across_platforms(self):
        paths = ["src/components/Button.tsx", "src/blocks/HeaderBlock.tsx",
                 "src/pages/home.tsx", "src/locales/en.json", "src/theme/tokens.ts",
                 "src/components/Button.stories.tsx", "package.json",
                 "ios/SettingsView.swift", "android/SettingsScreen.kt",
                 "ios/Localizable.xcstrings", "android/res/values/strings.xml",
                 "packages/ui/index.ts"]
        for path in paths:
            self.make(path)
        result = self.scan()
        c = result["candidates"]
        self.assertIn(paths[0], c["components"])
        self.assertIn(paths[1], c["blocks"])
        self.assertIn(paths[2], c["pages"])
        self.assertIn(paths[3], c["localization"])
        self.assertIn(paths[4], c["theming"])
        self.assertIn(paths[5], c["stories_tests"])
        self.assertIn(paths[6], c["project_config"])
        self.assertIn(paths[7], c["components"])
        self.assertIn(paths[8], c["components"])
        self.assertIn(paths[9], c["localization"])
        self.assertIn(paths[10], c["localization"])
        self.assertIn(paths[11], c["components"])
        self.assertNotIn("UNTRUSTED_SYNTHETIC_CONTENT", json.dumps(result))
        self.assertEqual(result, self.scan())

    def test_skips_hidden_vendor_and_symlinks(self):
        for path in ["node_modules/lib/Button.tsx", ".git/Button.tsx", "reference-vault/Card.tsx",
                     "vendor/Dialog.tsx", "build/View.swift", "src/components/Real.tsx"]:
            self.make(path)
        external = self.root / "external"
        external.mkdir()
        (external / "PrivateButton.tsx").write_text("secret")
        (self.app / "linked").symlink_to(external, target_is_directory=True)
        (self.app / "src/components/Linked.tsx").symlink_to(external / "PrivateButton.tsx")
        result = self.scan()
        self.assertEqual(result["candidates"]["components"], ["src/components/Real.tsx"])

    def test_output_budget_and_empty(self):
        self.assertEqual(self.scan()["candidates"]["components"], [])
        for i in range(4):
            self.make(f"components/Widget{i}.tsx")
        result = self.scan("--max-results", "1")
        self.assertEqual(result["status"], "partial")
        self.assertEqual(len(result["candidates"]["components"]), 1)

    def test_depth_and_file_budgets(self):
        self.make("src/components/Deep.tsx")
        self.make("Button.tsx")
        self.make("Card.tsx")
        self.assertEqual(self.scan("--max-depth", "1")["status"], "partial")
        self.assertEqual(self.scan("--max-files", "1")["status"], "partial")


if __name__ == "__main__":
    unittest.main()
