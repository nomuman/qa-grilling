from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import shutil
import tempfile
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("qa_grilling_validator", REPOSITORY / "scripts" / "validate_skill.py")
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("could not load validator")
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ValidatorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "skill"
        shutil.copytree(REPOSITORY, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.root = self.root.resolve()
        self.original_root = VALIDATOR.ROOT
        VALIDATOR.ROOT = self.root

    def tearDown(self) -> None:
        VALIDATOR.ROOT = self.original_root
        self.temporary.cleanup()

    def run_validator(self) -> tuple[int, str]:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = VALIDATOR.main()
        return result, output.getvalue()

    def replace(self, relative: str, before: str, after: str) -> None:
        path = self.root / relative
        text = path.read_text(encoding="utf-8")
        self.assertIn(before, text)
        path.write_text(text.replace(before, after, 1), encoding="utf-8")

    def test_valid_repository_passes(self) -> None:
        result, output = self.run_validator()
        self.assertEqual(0, result, output)

    def test_incomplete_english_readme_is_rejected(self) -> None:
        self.replace("README.en.md", "allow_implicit_invocation: false", "no policy")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("README.en.md", output)

    def test_implicit_invocation_is_rejected(self) -> None:
        self.replace("agents/openai.yaml", "allow_implicit_invocation: false", "allow_implicit_invocation: true")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("disable implicit invocation", output)

    def test_required_fields_must_be_active_and_unambiguous(self) -> None:
        source = self.root / "SKILL.md"
        content = source.read_text(encoding="utf-8")
        for field, replacement in [
            ("disable-model-invocation: true", "# disable-model-invocation: true"),
            ("disable-model-invocation: true", "disable-model-invocation: true\ndisable-model-invocation: false"),
            ("name: qa-grilling", "name: qa-grilling-other"),
            ("description:", "description:\n#"),
        ]:
            with self.subTest(replacement=replacement):
                source.write_text(content.replace(field, replacement, 1), encoding="utf-8")
                result, output = self.run_validator()
                self.assertEqual(1, result, output)
                self.assertIn("SKILL.md", output)
                self.assertIn(field.split(":")[0], output)

    def test_conflicting_invocation_policies_are_rejected(self) -> None:
        self.replace("agents/openai.yaml", "allow_implicit_invocation: false",
                     "allow_implicit_invocation: false\n  allow_implicit_invocation: true")
        result, output = self.run_validator()
        self.assertEqual(1, result, output)
        self.assertIn("disable implicit invocation", output)

    def test_broken_link_is_rejected(self) -> None:
        (self.root / "references" / "domains" / "agent-skills.md").unlink()
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("broken relative link", output)

    def test_orphaned_reference_is_rejected(self) -> None:
        (self.root / "references" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("orphaned resource", output)

    def test_pair_of_unreachable_documents_is_rejected(self) -> None:
        for name, other in (("first", "second"), ("second", "first")):
            (self.root / "references" / f"{name}.md").write_text(f"[{other}]({other}.md)", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("references/first.md", output)
        self.assertIn("references/second.md", output)

    def test_missing_entry_file_reports_a_relative_path(self) -> None:
        (self.root / "SKILL.md").unlink()
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("SKILL.md", output)
        self.assertNotIn(str(self.root), output)

    def test_reports_the_line_of_a_broken_link(self) -> None:
        path = self.root / "references" / "domains" / "agent-skills.md"
        path.write_text("# Example\n\n[missing](./missing.md)\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("references/domains/agent-skills.md:3", output)

    def test_a_fenced_example_does_not_create_links(self) -> None:
        path = self.root / "references" / "domains" / "agent-skills.md"
        path.write_text("````text\n[demo](demo.md)\n```\n````\n~~~\n![demo](demo.png)\n~~~\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(0, result, output)
        (self.root / "references" / "domains" / "demo.md").write_text("# Example\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("orphaned resource", output)

    def test_a_broken_image_reports_the_line_without_copying_the_target(self) -> None:
        path = self.root / "references" / "domains" / "agent-skills.md"
        path.write_text("```text\n[x](x)\n```\n![](private-draft.png)\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("references/domains/agent-skills.md:4", output)
        self.assertNotIn("private-draft", output)
        self.assertNotIn("agent-skills.md:2", output)

    def test_inline_examples_do_not_count_as_links_to_resources(self) -> None:
        folder = self.root / "references" / "domains"
        path = folder / "agent-skills.md"
        path.write_text(
            "Use `[title](example.md)` or ``[a `label`](example.md)``.\n"
            "Try `![demo](image.png)` beside [`real`](real.md).\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertNotIn("agent-skills.md:1", output)
        self.assertEqual(output.count("agent-skills.md:2"), 1)
        (folder / "real.md").write_text("# Real\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(0, result, output)
        (folder / "example.md").write_text("# Only mentioned in code\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("orphaned resource", output)

    def test_unmatched_backticks_do_not_hide_real_links(self) -> None:
        path = self.root / "references" / "domains" / "agent-skills.md"
        path.write_text("A stray `` before [missing](missing.md) and `text`.\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("agent-skills.md:1", output)

    def test_link_destinations_keep_literal_backticks(self) -> None:
        folder = self.root / "references" / "domains"
        (folder / "agent-skills.md").write_text(
            "[a](a`b`.md) and [`label`](one`tick.md) beside `[demo](missing.md)`.\n"
            "![image](img`1`.png)\n", encoding="utf-8")
        for name in ("a`b`.md", "one`tick.md", "img`1`.png"):
            (folder / name).touch()
        result, output = self.run_validator()
        self.assertEqual(0, result, output)
        (folder / "a`b`.md").unlink()
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertEqual(output.splitlines(), ["ERROR: broken relative link: references/domains/agent-skills.md:1"])

    def test_multiline_examples_preserve_real_links_and_line_numbers(self) -> None:
        path = self.root / "references" / "domains" / "agent-skills.md"
        path.write_text(
            "[before](bad.md) then ``an example\n"
            "[`label`](example.md) and ![image](example.png)\n"
            "end`` beside [`real`](missing.md).\n"
            "Try `another\n[example](demo.md)` then ![real](missing.png).\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertEqual(re.findall(r"agent-skills\.md:(\d+)", output), ["1", "3", "5"])

    def test_code_spans_stop_at_paragraph_and_fence_boundaries(self) -> None:
        path = self.root / "references" / "domains" / "agent-skills.md"
        path.write_text(
            "Unclosed `\n\n[real](missing.md) `\n"
            "~~~\n[example](example.md)\n~~~\n"
            "[real](missing.md) `\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertEqual(re.findall(r"agent-skills\.md:(\d+)", output), ["3", "7"])

    def test_multiline_closer_does_not_hide_a_following_link(self) -> None:
        text = "Use `foo\nbar` [missing](missing.md) `baz`."
        self.assertEqual(list(VALIDATOR.markdown_links(text)), [(2, "missing.md")])

    def test_code_spans_cannot_cross_into_quotes_or_past_underlined_headings(self) -> None:
        for boundary in ["> ", "---\n", "===\n", "* * *\n"]:
            with self.subTest(boundary=boundary):
                text = "Use `foo\n" + boundary + "[real](missing.md) `bar`."
                line = 2 + boundary.count("\n")
                self.assertEqual(list(VALIDATOR.markdown_links(text)), [(line, "missing.md")])

    def test_multiline_code_inside_one_quote_stays_together(self) -> None:
        text = "> Use `foo\n> [example](sample.md)` [real](missing.md) `bar`."
        self.assertEqual(list(VALIDATOR.markdown_links(text)), [(2, "missing.md")])

    def test_escaped_backticks_and_code_inside_link_labels(self) -> None:
        text = (
            r"\\`[example](ignored.md)` [real](one.md)" "\n"
            r"\`[real](two.md)\`" "\n"
            r"[`[example](ignored.md)`](three.md)"
        )
        self.assertEqual(list(VALIDATOR.markdown_links(text)), [(1, "one.md"), (2, "two.md"), (3, "three.md")])

    def test_unpinned_action_is_rejected(self) -> None:
        workflow = self.root / ".github" / "workflows" / "validate.yml"
        text = workflow.read_text(encoding="utf-8")
        text = re.sub(r"actions/checkout@[0-9a-f]{40}", "actions/checkout@v7", text)
        workflow.write_text(text, encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("not pinned to a full commit SHA", output)

    def test_private_case_study_path_is_rejected(self) -> None:
        path = self.root / "case-studies" / "self-review-v1.0.0.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n/Users/example/private\n", encoding="utf-8")
        result, output = self.run_validator()
        self.assertEqual(1, result)
        self.assertIn("public case study contains private", output)


if __name__ == "__main__":
    unittest.main()
