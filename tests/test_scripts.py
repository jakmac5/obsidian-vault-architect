"""Smoke tests for the bundled scripts, on a small vault built in a temp folder.

Run: python -m unittest discover -s tests -v
"""
import json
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

    def test_missing_vault_folder_is_an_error(self):
        code, out = run(os.path.join(BASE, "check_vault.py"), os.path.join(self.tmp, "no-such-vault"))
        self.assertEqual(code, 2, out)

    def test_block_reference_is_not_a_heading(self):
        self.write("Areas/Web/Quote.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Quote\nA line. ^blk1\n")
        self.write("Areas/Web/Cites.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Cites\n![[Quote#^blk1]]\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_heading_link_matches_like_obsidian(self):
        # case and punctuation ignored, as Obsidian does when it writes and resolves the link
        self.write("Areas/Web/Steps.md",
                   "---\ntype: knowledge\narea:\n  - Web\n---\n# Steps\n## Step 1: Install\n## C# basics\n")
        self.write("Areas/Web/Links.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Links\n"
                   "[[Tasks#site]] [[Tasks#Tasks#Site]] [[Steps#Step 1 Install]] [[Steps#C basics]]\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_every_part_of_a_heading_chain_must_exist(self):
        self.write("Areas/Web/Links.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Links\n[[Tasks#Nope#Site]]\n")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("HEADING", out)

    def test_escaped_alias_in_a_table(self):
        self.write("Areas/Web/Table.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Table\n\n"
                   "| Link |\n|---|\n| [[Tasks\\|my tasks]] |\n| [[Tasks#Site\\|site]] |\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_backslash_without_alias_is_still_a_link(self):
        self.write("Areas/Web/Slash.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# Slash\n[[Nope\\x]]\n")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("BROKEN", out)

    def test_byte_order_mark_is_not_missing_frontmatter(self):
        p = os.path.join(self.vault, "Areas", "Web", "Bom.md")
        with open(p, "w", encoding="utf-8-sig", newline="\n") as f:
            f.write("---\ntype: knowledge\narea:\n  - Web\n---\n# Bom\n")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_non_utf8_note_is_reported_not_a_crash(self):
        p = os.path.join(self.vault, "Areas", "Web", "Zolw.md")
        with open(p, "wb") as f:
            f.write("---\ntype: knowledge\narea:\n  - Web\n---\n# Żółw\n".encode("cp1250"))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("ENCODING", out)
        self.assertNotIn("Traceback", out)

    def test_placeholder_in_project_agent_files(self):
        project = os.path.join(self.tmp, "project")
        os.makedirs(os.path.join(project, ".claude", "skills", "capture"))
        with open(os.path.join(project, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# Vault\nInbox is {{INBOX}}.\n")
        with open(os.path.join(project, ".claude", "skills", "capture", "SKILL.md"), "w", encoding="utf-8") as f:
            f.write("Write to {{TASKS}}.\n")
        code, out = run(os.path.join(BASE, "check_vault.py"), self.vault, "--project", project)
        self.assertEqual(code, 1, out)
        self.assertIn("PLACEHOLDER CLAUDE.md: {{INBOX}}", out)
        self.assertIn("{{TASKS}}", out)
        code, out = run(os.path.join(BASE, "check_vault.py"), self.vault, "--project", project, "--extra", "CLAUDE.md")
        self.assertEqual(code, 1, out)
        self.assertIn("PLACEHOLDER CLAUDE.md: {{INBOX}}", out)
        self.assertNotIn("{{TASKS}}", out)

    def test_folder_without_notes_is_an_error(self):
        empty = os.path.join(self.tmp, "empty")
        os.makedirs(empty)
        code, out = run(os.path.join(BASE, "check_vault.py"), empty)
        self.assertEqual(code, 2, out)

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

    def test_non_ascii_file_name(self):
        self.write("Areas/Web/Żółta strona.md", "---\ntype: knowledge\narea:\n  - Web\n---\nhttps://example.com/żółw\n")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "polish name")
        self.write("Areas/Web/Żółta strona.md", "---\ntype: knowledge\narea:\n  - Web\n---\n# gone\n")
        code, out = run(os.path.join(BASE, "loss_check.py"), self.vault, "HEAD", cwd=self.tmp)
        self.assertEqual(code, 1, out)
        self.assertIn("https://example.com/żółw", out)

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

    def test_drawing_saved_with_crlf_is_still_checked(self):
        self.draw("Nowhere")
        p = os.path.join(self.vault, "Excalidraw", "Map.excalidraw.md")
        with open(p, encoding="utf-8") as f:
            text = f.read()
        with open(p, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(text)
        code, out = run(os.path.join(BASE, "excalidraw.py"), "check", self.vault)
        self.assertEqual(code, 1, out)
        self.assertNotIn("SKIP", out)

    def test_missing_vault_folder_is_an_error(self):
        code, out = run(os.path.join(BASE, "excalidraw.py"), "check", os.path.join(self.tmp, "no-such-vault"))
        self.assertEqual(code, 2, out)

    def test_convert_raw_excalidraw(self):
        raw = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "appState": {}, "files": {},
               "elements": [
                   {"id": "box-1", "type": "rectangle", "x": 0, "y": 0, "width": 300, "height": 100,
                    "boundElements": [{"type": "text", "id": "label-1"}]},
                   {"id": "label-1", "type": "text", "x": 10, "y": 30, "width": 60, "height": 25,
                    "text": "Web", "fontSize": 20, "containerId": "box-1"},
               ]}
        src = os.path.join(self.tmp, "raw.excalidraw")
        with open(src, "w", encoding="utf-8") as f:
            json.dump(raw, f)
        dst = os.path.join(self.vault, "Excalidraw", "Raw.excalidraw.md")
        code, out = run(os.path.join(BASE, "excalidraw.py"), "convert", src, dst)
        self.assertEqual(code, 0, out)
        with open(dst, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("excalidraw-plugin: parsed", text)
        self.assertRegex(text, r"Web \^\w{8}\n")
        code, out = run(os.path.join(BASE, "excalidraw.py"), "check", self.vault)
        self.assertEqual(code, 0, out)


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

    def plugin_file(self, name):
        p = os.path.join(self.vault, ".obsidian", "plugins", "editing-toolbar", name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write("{}\n")

    def test_apply_then_check_passes_offline(self):
        # The plugin is already installed, so apply needs no network.
        self.plugin_file("main.js")
        self.plugin_file("manifest.json")
        with open(os.path.join(self.vault, ".obsidian", "templates.json"), "w", encoding="utf-8") as f:
            json.dump({"folder": "Templates"}, f)
        with open(os.path.join(self.vault, ".obsidian", "workspace.json"), "w", encoding="utf-8") as f:
            json.dump({"left-ribbon": {"hiddenItems": {"graph:Open graph view": True}},
                       "main": {"type": "leaf", "state": {"type": "markdown", "state": {"mode": "source", "source": True}}}}, f)
        code, out = run(os.path.join(WORD, "word_setup.py"), "apply", self.vault, "--force")
        self.assertEqual(code, 0, out)
        self.assertIn("kept     editing-toolbar", out)
        code, out = run(os.path.join(WORD, "word_setup.py"), "check", self.vault)
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.vault, ".obsidian", "workspace.json"), encoding="utf-8") as f:
            ws = json.load(f)
        self.assertFalse(ws["left-ribbon"]["hiddenItems"]["graph:Open graph view"])
        self.assertFalse(ws["main"]["state"]["state"]["source"])

    def apply_offline(self, fail_on, *extra):
        """Run `apply` with urlopen replaced: `fail_on` names a file whose download fails."""
        driver = os.path.join(self.tmp, "offline_apply.py")
        with open(driver, "w", encoding="utf-8") as f:
            f.write(textwrap.dedent(f"""\
                import io, sys, urllib.request
                sys.dont_write_bytecode = True
                sys.path.insert(0, {WORD!r})
                def fake(url, timeout=None):
                    if url.endswith("community-plugins.json"):
                        return io.BytesIO(b'[{{"id": "editing-toolbar", "repo": "o/r"}}]')
                    if url.endswith({fail_on!r}):
                        raise OSError("network down")
                    return io.BytesIO(b"new " + url.rsplit("/", 1)[-1].encode())
                urllib.request.urlopen = fake
                import word_setup
                sys.argv = ["word_setup.py", "apply", {self.vault!r}, "--force", *{list(extra)!r}]
                word_setup.main()
                """))
        return run(driver)

    def test_interrupted_download_is_retried_not_kept(self):
        self.plugin_file("main.js")  # manifest.json missing: an earlier download stopped halfway
        code, out = self.apply_offline("manifest.json")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL     editing-toolbar not downloaded", out)
        self.assertNotIn("kept", out)
        plugin = os.path.join(self.vault, ".obsidian", "plugins", "editing-toolbar")
        self.assertFalse(os.path.exists(os.path.join(plugin, "manifest.json")))
        with open(os.path.join(plugin, "main.js"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "{}\n")  # nothing copied until every required file arrived
        code, out = self.apply_offline("styles.css")  # optional file missing: still installed
        self.assertEqual(code, 0, out)
        self.assertIn("installed editing-toolbar from o/r", out)
        with open(os.path.join(self.vault, ".obsidian", "plugins", "editing-toolbar", "main.js"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "new main.js")

    def test_plugin_from_a_given_repo(self):
        code, out = self.apply_offline("styles.css", "--plugin", "my_plugin=o/r2", "--plugin", "editing-toolbar=o/fork")
        self.assertEqual(code, 0, out)
        self.assertIn("installed my_plugin from o/r2", out)
        self.assertIn("installed editing-toolbar from o/fork", out)  # an explicit repo replaces the listed one

    def test_real_plugin_ids_are_accepted(self):
        os.makedirs(os.path.join(self.vault, ".obsidian"), exist_ok=True)
        code, out = run(os.path.join(WORD, "word_setup.py"), "check", self.vault,
                        "--plugin", "waka_time_box", "--plugin", "OA-file-hider")
        self.assertEqual(code, 1, out)  # FAIL: not installed, but no usage error
        self.assertIn("plugin waka_time_box installed", out)

    def test_bad_plugin_id_stops_before_writing(self):
        for bad in ("../../evil=a/b", "abc\n", "ok=../../x"):
            code, out = run(os.path.join(WORD, "word_setup.py"), "apply", self.vault, "--force", "--plugin", bad)
            self.assertEqual(code, 2, out)
            self.assertIn("error: not a", out)
            self.assertFalse(os.path.exists(os.path.join(self.vault, ".obsidian", "app.json")), out)


if __name__ == "__main__":
    unittest.main()
