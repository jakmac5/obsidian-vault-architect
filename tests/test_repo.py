"""Repository checks: skill frontmatter (Agent Skills spec), sizes, links, versions.

Run: python -m unittest discover -s tests -v
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")

# Fields of the Agent Skills spec (agentskills.io/specification) ...
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_LINES = 500          # spec guidance for SKILL.md
MAX_BYTES = 20000        # Claude Code truncates re-attached skills beyond this


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    """Parse the small YAML subset skills use: `key: value` and one level of `  key: value`."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError("no frontmatter")
    data, parent = {}, None
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and parent:
            k, _, v = line.strip().partition(":")
            data[parent][k.strip()] = v.strip().strip('"')
            continue
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if v:
            data[k], parent = v.strip('"'), None
        else:
            data[k], parent = {}, k
    return data


def skill_dirs():
    return sorted(d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))


def marketplace():
    return json.loads(read(os.path.join(ROOT, ".claude-plugin", "marketplace.json")))


class SkillSpec(unittest.TestCase):
    def test_skills_found(self):
        self.assertEqual(skill_dirs(), ["obsidian-vault-architect", "obsidian-vault-architect-word"])

    def test_frontmatter(self):
        for d in skill_dirs():
            with self.subTest(skill=d):
                fm = frontmatter(read(os.path.join(SKILLS, d, "SKILL.md")))
                self.assertEqual(fm.get("name"), d, "name must equal the folder name")
                self.assertRegex(fm["name"], NAME_RE)
                self.assertLessEqual(len(fm["name"]), 64)
                desc = fm.get("description", "")
                self.assertTrue(0 < len(desc) <= 1024, f"description length {len(desc)}")
                self.assertRegex(desc, r"Use (only )?when")
                self.assertLessEqual(len(fm.get("compatibility", "")), 500)
                extra = set(fm) - SPEC_FIELDS
                self.assertFalse(extra, f"unknown frontmatter fields: {extra}")
                self.assertEqual(fm.get("license"), "MIT")

    def test_size(self):
        for d in skill_dirs():
            with self.subTest(skill=d):
                p = os.path.join(SKILLS, d, "SKILL.md")
                self.assertLess(len(read(p).splitlines()), MAX_LINES)
                self.assertLess(os.path.getsize(p), MAX_BYTES)

    def test_relative_links_resolve(self):
        link = re.compile(r"\]\(([^)\s]+)\)")
        for base, _, files in os.walk(SKILLS):
            for f in files:
                if not f.endswith(".md"):
                    continue
                p = os.path.join(base, f)
                for target in link.findall(read(p)):
                    if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                        continue
                    path = target.split("#")[0]
                    with self.subTest(file=os.path.relpath(p, ROOT), link=target):
                        self.assertTrue(os.path.exists(os.path.join(base, path)))

    def test_no_dev_files_in_skills(self):
        for base, dirs, files in os.walk(SKILLS):
            for name in dirs + files:
                with self.subTest(path=os.path.relpath(os.path.join(base, name), ROOT)):
                    self.assertNotIn(name, {"__pycache__", ".DS_Store", ".venv", "node_modules"})
                    self.assertFalse(name.endswith(".pyc"))


class Packaging(unittest.TestCase):
    def test_marketplace_lists_every_skill(self):
        plugins = marketplace()["plugins"]
        listed = [s for p in plugins for s in p["skills"]]
        self.assertEqual(sorted(listed), ["./skills/" + d for d in skill_dirs()])
        for s in listed:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, s, "SKILL.md")))

    def test_no_plugin_json_with_strict_false(self):
        # plugin.json + strict:false + skills list = "conflicting manifests" in Claude Code
        if any(p.get("strict") is False for p in marketplace()["plugins"]):
            self.assertFalse(os.path.exists(os.path.join(ROOT, ".claude-plugin", "plugin.json")))

    def test_versions_agree(self):
        m = marketplace()
        versions = {"marketplace": m["metadata"]["version"]}
        versions.update({"plugin " + p["name"]: p["version"] for p in m["plugins"]})
        for d in skill_dirs():
            versions["skill " + d] = frontmatter(read(os.path.join(SKILLS, d, "SKILL.md")))["metadata"]["version"]
        top = re.search(r"^## \[(\d+\.\d+\.\d+)\]", read(os.path.join(ROOT, "CHANGELOG.md")), re.M)
        versions["CHANGELOG"] = top.group(1) if top else None
        self.assertEqual(len(set(versions.values())), 1, versions)


if __name__ == "__main__":
    unittest.main()
