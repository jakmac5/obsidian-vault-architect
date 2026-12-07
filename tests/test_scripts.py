"""Smoke tests for the bundled scripts, on a small vault built in a temp folder.

Run: python -m unittest discover -s tests -v
"""
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "skills", "obsidian-vault-architect", "scripts")
WORD = os.path.join(ROOT, "skills", "obsidian-vault-architect-word", "scripts")

NOTES = {
    "Start.md": "---\ntype: start\n---\n# Start\n\n![[Tasks#Site]]\n",
    "Tasks.md": "---\ntype: tasks\n---\n# Tasks\n\n## Site\n- [ ] email the client about the quote\n\n## No project\n",
    "Projects/Site.md": """\
        ---
        type: project
        area:
          - Web
        folder: 'C:\\Users\\me\\site'
        ---
        # Site

        ![[Tasks#Site]]
        """,
    "Areas/Web/Web - map.md": "---\ntype: map\narea:\n  - Web\n---\n# Web\n\n- [[Small pages load faster]]\n",
    "Areas/Web/Small pages load faster.md": """\
        ---
        type: knowledge
        area:
          - Web
        ---
        # Small pages load faster

        Source: https://example.com/perf, measured `LCP` at 1.2 s. See [[Site]].
        """,
    "Inbox/raw thought.md": "a thought without properties\n",
    "Templates/Note.md": "---\ntype: knowledge\narea: []\n---\n# {{title}}\n",
}


def run(script, *args, cwd=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, script, *args], cwd=cwd, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", "replace")


class VaultCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.vault = os.path.join(self.tmp, "vault")
        for rel, text in NOTES.items():
            self.write(rel, textwrap.dedent(text))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, rel, text):
        p = os.path.join(self.vault, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def check(self):
        return run(os.path.join(BASE, "check_vault.py"), self.vault)


class CheckVault(VaultCase):
    def test_clean_vault_passes(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_broken_link(self):
        self.write("Areas/Web/Bad.md", "---\ntype: knowledge\narea:\n  - Web\n---\nSee [[Nowhere]].\n")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("BROKEN", out)

    def test_missing_heading(self):
        self.write("Projects/Shop.md", "---\ntype: project\narea:\n  - Web\n---\n![[Tasks#Shop]]\n")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("HEADING", out)

    def test_routing_properties(self):
        self.write("Areas/Web/Untyped.md", "# no frontmatter\n")
        self.write("Areas/Web/No area.md", "---\ntype: knowledge\n---\n# x\n")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("NO-TYPE", out)
        self.assertIn("NO-AREA", out)

    def test_windows_path_in_double_quotes(self):
        self.write("Projects/Shop.md", '---\ntype: project\narea:\n  - Web\nfolder: "C:\\Users\\me\\shop"\n---\n# Shop\n')
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("YAML", out)

    def test_placeholder_left_in_note(self):
        self.write("Areas/Web/Half done.md", "---\ntype: knowledge\narea:\n  - Web\n---\n{{what}}: {{why}}\n")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("PLACEHOLDER", out)

    def test_resources_may_leave_area_empty(self):
        self.write("Resources/Shortcuts.md", "---\ntype: knowledge\narea: []\n---\n# Shortcuts\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_loose_note_is_only_a_warning(self):
        self.write("Loose.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Loose\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("LOOSE", out)


class LossCheck(VaultCase):
    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.tmp, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "before")

    def test_nothing_lost(self):
        code, out = run(os.path.join(BASE, "loss_check.py"), self.vault, "HEAD", cwd=self.tmp)
        self.assertEqual(code, 0, out)

    def test_lost_url_and_number(self):
        self.write("Areas/Web/Small pages load faster.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Small pages load faster\n")
        code, out = run(os.path.join(BASE, "loss_check.py"), self.vault, "HEAD", cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("https://example.com/perf", out)
        self.assertIn("1.2", out)

    def test_unknown_revision_is_an_error_not_a_pass(self):
        code, out = run(os.path.join(BASE, "loss_check.py"), self.vault, "NO-SUCH-REV", cwd=self.tmp)
        self.assertEqual(code, 2, out)

    def test_folder_without_notes_at_revision_is_an_error(self):
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        code, out = run(os.path.join(BASE, "loss_check.py"), empty, "HEAD", cwd=self.tmp)
        self.assertEqual(code, 2, out)

    def test_vault_path_spelled_differently_from_git(self):
        # Windows short (8.3) names, letter case or a symlinked temp dir (macOS /var) must
        # not hide losses; the vault's place in the repo has to come from git itself.
        other = self.vault.upper() if os.name == "nt" else None
        if os.name != "nt":
            other = os.path.join(self.tmp, "vault-link")
            os.symlink(self.vault, other)
        self.write("Areas/Web/Small pages load faster.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Small pages load faster\n")
        code, out = run(os.path.join(BASE, "loss_check.py"), other, "HEAD", cwd=self.tmp)
        self.assertEqual(code, 1, out)
        self.assertIn("https://example.com/perf", out)


class Excalidraw(VaultCase):
    def draw(self, link):
        script = textwrap.dedent(f"""\
            import sys
            sys.dont_write_bytecode = True
            sys.path.insert(0, {BASE!r})
            from excalidraw import Drawing
            d = Drawing("t")
            d.text(60, 30, "Vault", 32)
            hub = d.box(100, 120, 260, 100, "Web", 24, link="[[{link}]]")
            leaf = d.box(500, 120, 260, 100, "Site", 20)
            d.arrow(366, 170, 494, 170, start=hub, end=leaf)
            d.save({os.path.join(self.vault, "Excalidraw", "Map.excalidraw.md")!r})
            """)
        os.makedirs(os.path.join(self.vault, "Excalidraw"), exist_ok=True)
        path = os.path.join(self.tmp, "draw.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(script)
        code, out = run(path)
        self.assertEqual(code, 0, out)
        return run(os.path.join(BASE, "excalidraw.py"), "check", self.vault)

    def test_drawing_passes_check(self):
        code, out = self.draw("Web - map")
        self.assertEqual(code, 0, out)

    def test_link_to_missing_note(self):
        code, out = self.draw("Nowhere")
        self.assertEqual(code, 1, out)


class DemoVault(unittest.TestCase):
    DEMO = os.path.join(ROOT, "examples", "demo-vault")

    def test_demo_vault_passes_checker(self):
        code, out = run(os.path.join(BASE, "check_vault.py"), self.DEMO)
        self.assertEqual(code, 0, out)
        self.assertNotIn("LOOSE", out)

    def test_demo_drawings_pass_check(self):
        code, out = run(os.path.join(BASE, "excalidraw.py"), "check", self.DEMO)
        self.assertEqual(code, 0, out)


class WordSetup(VaultCase):
    def test_check_reports_fail_on_plain_vault(self):
        os.makedirs(os.path.join(self.vault, ".obsidian"), exist_ok=True)
        code, out = run(os.path.join(WORD, "word_setup.py"), "check", self.vault)
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL", out)


if __name__ == "__main__":
    unittest.main()
