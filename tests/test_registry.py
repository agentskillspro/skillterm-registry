import tempfile
import unittest
from pathlib import Path

from scripts.registry import validate_skill


class SkillLinkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.skill = Path(temp.name) / "demo"
        (self.skill / "references").mkdir(parents=True)
        self.write_skill("")

    def write_skill(self, body):
        (self.skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Test skill\n---\n" + body, encoding="utf-8"
        )

    def test_missing_dot_relative_link(self):
        self.write_skill("[Options](./references/missing.md)")
        self.assertEqual(validate_skill(self.skill), ["SKILL.md links to missing file ./references/missing.md"])

    def test_missing_reference_with_a_fragment(self):
        self.write_skill("[Options](references/options.md#flags)")
        self.assertEqual(validate_skill(self.skill), ["SKILL.md links to missing file references/options.md"])

    def test_unlinked_reference(self):
        (self.skill / "references/extra.md").write_text("Unused", encoding="utf-8")
        self.assertEqual(validate_skill(self.skill), ["references/extra.md is not linked from SKILL.md"])

    def test_reference_link_with_a_fragment(self):
        self.write_skill("[A](references/a.md#x)")
        (self.skill / "references/a.md").write_text("# X", encoding="utf-8")
        self.assertEqual(validate_skill(self.skill), [])

    def test_sibling_link_does_not_replace_a_skill_link(self):
        self.write_skill("[A](references/a.md)")
        (self.skill / "references/a.md").write_text("[Extra](extra.md)", encoding="utf-8")
        (self.skill / "references/extra.md").write_text("Extra", encoding="utf-8")
        self.assertEqual(validate_skill(self.skill), ["references/extra.md is not linked from SKILL.md"])

    def test_missing_sibling_names_the_source(self):
        self.write_skill("[A](references/a.md)")
        page = self.skill / "references/a.md"
        page.write_text("[Other](other.md)", encoding="utf-8")
        self.assertEqual(validate_skill(self.skill), ["references/a.md links to missing file other.md"])

    def test_existing_file_outside_the_skill(self):
        self.write_skill("[A](references/a.md)")
        (self.skill.parent / "README.md").write_text("Outside", encoding="utf-8")
        page = self.skill / "references/a.md"
        page.write_text("[Readme](../../README.md)", encoding="utf-8")
        self.assertEqual(validate_skill(self.skill), ["references/a.md links outside the skill: ../../README.md"])

    def test_local_links_anchors_and_external_links(self):
        self.write_skill(
            "[A](./references/a.md#intro) [B](references/other.md) [Home](#top) [Docs](https://example.org)"
        )
        (self.skill / "references/a.md").write_text(
            "[B](other.md) [Skill](../SKILL.md) [Help](mailto:help@example.org)", encoding="utf-8"
        )
        (self.skill / "references/other.md").write_text("[Site](http://example.org)", encoding="utf-8")
        self.assertEqual(validate_skill(self.skill), [])


class SkillVersionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.skill = Path(temp.name) / "demo"
        self.skill.mkdir()

    def validate_with(self, version_fields):
        (self.skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Test skill\n" + version_fields + "---\n",
            encoding="utf-8",
        )
        return validate_skill(self.skill)

    def test_missing_version_is_valid(self):
        self.assertEqual(self.validate_with(""), [])

    def test_quoted_metadata_version_is_valid(self):
        self.assertEqual(self.validate_with('metadata:\n  version: "1.10.0"\n'), [])

    def test_unquoted_short_metadata_version_is_invalid(self):
        self.assertEqual(
            self.validate_with("metadata:\n  version: 1.10\n"),
            ["frontmatter metadata.version must be a quoted MAJOR.MINOR.PATCH string"],
        )

    def test_top_level_version_uses_same_validation(self):
        self.assertEqual(
            self.validate_with('version: "1.2.3"\n'),
            [],
        )
        self.assertEqual(
            self.validate_with("version: 1.2.3\n"),
            ["frontmatter version must be a quoted MAJOR.MINOR.PATCH string"],
        )
