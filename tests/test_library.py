import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/ui-craft/scripts"
sys.path.insert(0, str(SCRIPTS))
from resolve_library import ContextError, resolve
from trace_component import trace


class LibraryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.app = self.root / "app"
        self.app.mkdir()
        self.config = self.root / "config.json"
        env = patch.dict(os.environ, UI_CRAFT_CONFIG=str(self.config))
        env.start()
        self.addCleanup(env.stop)
        libraries = {}
        profiles = {}
        for name in ("warm", "clean"):
            folder = self.root / name
            shutil.copytree(ROOT / "examples" / name, folder)
            libraries[name] = dict(provider="local", root=str(folder))
            profiles[name] = dict(style=name, components=["warm"], references=["warm"])
        self.scope = dict(id="reader", allowVault=False, profiles=profiles,
                          defaultProfile="warm", allowedPackages=["@team/ui"])
        self.cfg = dict(schemaVersion=2, enabled=True, libraries=libraries,
                        projects={str(self.app): self.scope})

    def query(self, **kw):
        self.config.write_text(json.dumps(self.cfg))
        return resolve(self.app, "web", {"reading"}, role="button", **kw)

    def test_mix(self):
        self.assertEqual([r["id"] for r in self.query(profile="clean")["selected"]],
                         ["warm/component", "clean/style", "warm/reference"])
        self.assertEqual(self.query()["selected"][1]["id"], "warm/style")
        self.assertRaises(ContextError, self.query, profile="unknown")
        self.assertRaises(ContextError, self.query, read_id="clean/style")
        self.assertIn("background", self.query(read_id="warm/style")["content"])

    def test_scope(self):
        self.scope["allowedPackages"] = []
        self.assertEqual(len(self.query()["selected"]), 2)
        (self.app / ".ui-craft.local.json").write_text('{"enabled":false}')
        self.assertEqual(self.query()["status"], "standalone")
        self.assertRaises(ContextError, self.query, read_id="warm/style")
        self.assertEqual(resolve(self.root / "clean", "web", set())["status"], "standalone")

    def test_budget_and_missing(self):
        self.cfg["limits"] = dict(maxEntries=1)
        self.assertEqual(len(self.query()["selected"]), 1)
        self.assertRaises(ContextError, self.query, read_id="warm/style")
        self.cfg["libraries"]["clean"]["root"] = str(self.root / "missing")
        self.assertEqual(self.query(profile="clean")["status"], "partial")

    def test_path(self):
        asset = self.root / "warm/tokens.json"
        asset.unlink()
        asset.symlink_to(self.config)
        self.assertRaises(ContextError, self.query)

    def test_schemas(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("Optional jsonschema dependency")
        for name, data in [("config", self.cfg), ("library-context", self.query()),
                           ("library", json.loads((self.root / "warm/library.json").read_text()))]:
            jsonschema.validate(data, json.loads((ROOT / f"schemas/{name}.schema.json").read_text()))

    @unittest.skipUnless(os.environ.get("UICRAFT_TEST_TS"), "Opt-in TypeScript adapter")
    def test_ts(self):
        subprocess.run(["git", "init", "-q", str(self.app)], check=True)
        (self.app / "components").mkdir()
        (self.app / "pages").mkdir()
        (self.app / "tsconfig.json").write_text('{"compilerOptions":{"paths":{"@/*":["./*"]}}}')
        (self.app / "components/Button.tsx").write_text("export function Button() {return null}")
        (self.app / "components/index.ts").write_text("export {Button as Action} from './Button'")
        for name, code in {
            "A": "import {Action as CTA} from '@/components'; <CTA/>",
            "B": "import {Button} from 'vendor'; <Button/>",
            "C": "import {Button} from '../components/Button';",
        }.items():
            (self.app / f"pages/{name}.tsx").write_text(code)
        self.assertEqual(trace(self.app, "components/Button.tsx", "Button")["consumers"], ["pages/A.tsx"])

    @unittest.skipUnless(os.environ.get("UICRAFT_TEST_BROWSER"), "Opt-in Chromium test")
    def test_render(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page()
            page.set_content((ROOT / "examples/reader.html").read_text())
            for width in (360, 1280):
                page.set_viewport_size(dict(width=width, height=640))
                page.reload()
                page.set_content((ROOT / "examples/reader.html").read_text())
                page.keyboard.press("Tab")
                page.keyboard.press("Enter")
                captures = []
                for name in ("warm", "clean"):
                    tokens = json.loads(self.query(profile=name, read_id=name + "/style")["content"])
                    page.evaluate("tokens => applyTheme(tokens)", tokens)
                    self.assertEqual(page.locator("output").inner_text(), "2 / 8")
                    self.assertTrue(page.evaluate("document.activeElement.tagName === 'BUTTON'"))
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    captures.append(page.screenshot())
                    if os.getenv("UICRAFT_SHOTS"):
                        (Path(os.environ["UICRAFT_SHOTS"]) / f"{name}-{width}.png").write_bytes(captures[-1])
                self.assertNotEqual(*captures)
            # Combine constraints that often expose fixed frames and offsets.
            page.set_viewport_size(dict(width=320, height=568))
            page.evaluate("""() => {
                document.documentElement.style.fontSize = '200%';
                document.querySelector('h1').textContent = 'UnbrokenTitle'.repeat(6);
                document.querySelector('button').textContent =
                    'Continue reading the next passage in this collection';
            }""")
            for direction in ("ltr", "rtl"):
                page.evaluate("dir => document.documentElement.dir = dir", direction)
                for name in ("warm", "clean"):
                    with self.subTest(direction=direction, profile=name):
                        tokens = json.loads(self.query(profile=name, read_id=name + "/style")["content"])
                        page.evaluate("tokens => applyTheme(tokens)", tokens)
                        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                        self.assertTrue(page.evaluate("""() => {
                            const nodes = [...document.querySelectorAll('header, progress, h1, p, button')];
                            return nodes.every((node, i) => {
                                const rect = node.getBoundingClientRect();
                                return rect.left >= 0 && rect.right <= innerWidth &&
                                    (!i || rect.top >= nodes[i-1].getBoundingClientRect().bottom) &&
                                    node.scrollWidth <= node.clientWidth + 1 &&
                                    node.scrollHeight <= node.clientHeight + 1;
                            });
                        }"""))
                        button = page.locator("button")
                        self.assertTrue(button.evaluate(
                            "b => b.clientHeight > 2 * parseFloat(getComputedStyle(b).lineHeight)"))
                        before = page.locator("output").inner_text()
                        button.click(timeout=3000)
                        self.assertNotEqual(page.locator("output").inner_text(), before)
            browser.close()
