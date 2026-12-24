import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/ui-craft/scripts/resolve_context.py"


class ResolverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.vault = self.root / "vault"
        self.project.mkdir()
        self.vault.mkdir()
        self.config = self.root / "config.json"
        self.cfg = {"schemaVersion": 1, "enabled": True, "vaultRoot": str(self.vault),
                    "projects": {str(self.project): {"id": "sample", "allowVault": True}}}
        self.entry = {"id": "synthetic", "path": "note.md", "kind": "preference",
                      "tags": ["typography"], "platforms": ["web"], "projects": ["*"],
                      "usage": "inspiration-only", "sharePolicy": "private", "source": "Fixture"}
        (self.vault / "note.md").write_text("Synthetic private canary.")
        self.write_config()
        self.write_manifest([self.entry])

    def write_config(self):
        self.config.write_text(json.dumps(self.cfg))

    def write_manifest(self, entries):
        (self.vault / "vault.json").write_text(json.dumps({"schemaVersion": 1, "entries": entries}))

    def invoke(self, *extra):
        p = subprocess.run([sys.executable, str(SCRIPT), "--project-root", str(self.project),
                            "--platform", "web", "--task", "new-ui", "--tags", "typography", *extra],
                           env={**os.environ, "UI_CRAFT_CONFIG": str(self.config)}, text=True,
                           capture_output=True, timeout=5)
        return p.returncode, json.loads(p.stdout)

    def test_select_and_read(self):
        rc, result = self.invoke()
        self.assertEqual(rc, 0)
        self.assertEqual(result["status"], "personalized")
        self.assertEqual(result["selected"][0]["id"], "synthetic")
        self.assertNotIn("Synthetic private canary.", json.dumps(result))
        rc, result = self.invoke("--read-id", "synthetic")
        self.assertEqual(rc, 0)
        self.assertEqual(result["content"], "Synthetic private canary.")

    def test_disabled(self):
        self.cfg["enabled"] = False
        self.write_config()
        self.assertEqual(self.invoke()[1]["status"], "standalone")

    def test_unlisted(self):
        self.cfg["projects"] = {}
        self.write_config()
        self.assertEqual(self.invoke()[1]["status"], "standalone")

    def test_opt_out(self):
        (self.project / ".ui-craft.local.json").write_text('{"enabled":false}')
        self.assertEqual(self.invoke()[1]["status"], "standalone")

    def test_opt_in_override_rejected(self):
        (self.project / ".ui-craft.local.json").write_text('{"enabled":true}')
        self.assertEqual(self.invoke()[0], 2)

    def test_missing_vault(self):
        self.cfg["vaultRoot"] = str(self.root / "absent")
        self.write_config()
        self.assertEqual(self.invoke()[1]["status"], "standalone")

    def test_unsafe_path(self):
        for path in ("../secret.md", "/tmp/secret.md", "C:\\secret.md", "a/../note.md"):
            self.write_manifest([{**self.entry, "path": path}])
            self.assertEqual(self.invoke()[0], 2)

    def test_symlink_escape(self):
        outside = self.root / "outside.md"
        outside.write_text("outside")
        (self.vault / "link.md").symlink_to(outside)
        self.write_manifest([{**self.entry, "path": "link.md"}])
        self.assertEqual(self.invoke()[0], 2)

    def test_budget(self):
        self.cfg["limits"] = {"maxTextBytes": 1}
        self.write_config()
        self.assertEqual(self.invoke()[1]["selected"], [])
        self.assertEqual(self.invoke("--read-id", "synthetic")[0], 2)

    def test_scope_and_order(self):
        entries = [self.entry, {**self.entry, "id": "project", "projects": ["sample"]},
                   {**self.entry, "id": "foreign", "projects": ["other"]},
                   {**self.entry, "id": "mobile", "platforms": ["ios"]},
                   {**self.entry, "id": "unrelated", "kind": "observation", "tags": ["motion"]}]
        self.write_manifest(entries)
        self.assertEqual([e["id"] for e in self.invoke()[1]["selected"]], ["project", "synthetic"])

    def test_malformed_json(self):
        self.config.write_text("{bad")
        self.assertEqual(self.invoke()[0], 2)

    def test_duplicate_id(self):
        self.write_manifest([self.entry, self.entry])
        self.assertEqual(self.invoke()[0], 2)

    def test_project_vault_overlap(self):
        self.cfg["vaultRoot"] = str(self.project)
        self.write_config()
        self.assertEqual(self.invoke()[0], 2)

    def test_read_unselected(self):
        self.assertEqual(self.invoke("--read-id", "missing")[0], 2)


if __name__ == "__main__":
    unittest.main()
