import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from md_check_progress.parser import count_tasks

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CountTasksTests(unittest.TestCase):
    def test_counts_list_types_nested_items_and_blockquotes(self):
        markdown = "- [x] First\n1. [ ] Ordered\n  - [X] Nested\n> - [ ] Quoted\n"
        self.assertEqual(count_tasks(markdown), (2, 4))

    def test_ignores_fenced_code_and_malformed_items(self):
        markdown = (
            "```markdown\n"
            "- [x] Example\n"
            "~~~\n"
            "- [ ] Also an example\n"
            "~~~\n"
            "````\n"
            "- [xy] Not a task\n"
            "- [x]not a task\n"
            "- [ ] Real task\n"
        )
        self.assertEqual(count_tasks(markdown), (0, 1))

    def test_ignores_html_comments_and_counts_empty_tasks(self):
        markdown = "<!--\n- [x] hidden\n-->\n- [ ]\n"
        self.assertEqual(count_tasks(markdown), (0, 1))

    def test_ignores_tilde_fences(self):
        markdown = "~~~markdown\n- [x] example\n~~~\n- [ ] real task\n"
        self.assertEqual(count_tasks(markdown), (0, 1))

    def test_empty_markdown(self):
        self.assertEqual(count_tasks("No tasks here.\n"), (0, 0))


class CliTests(unittest.TestCase):
    def run_cli(self, *args, input_text=None):
        return subprocess.run(
            [sys.executable, "-m", "md_check_progress", *map(str, args)],
            cwd=PROJECT_ROOT,
            input=input_text,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_multiple_files_and_stdin_show_per_file_and_total(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.md"
            file_path.write_text("- [x] Done\n", encoding="utf-8")

            result = self.run_cli(file_path, "-", input_text="- [ ] Todo\n")

        self.assertEqual(result.returncode, 0)
        self.assertIn(f"{file_path}: 1/1 tasks complete (100%)", result.stdout)
        self.assertIn("-: 0/1 tasks complete (0%)", result.stdout)
        self.assertIn("Total: 1/2 tasks complete (50%)", result.stdout)

    def test_json_output_and_fail_under_threshold(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.md"
            file_path.write_text("- [x] Done\n- [ ] Todo\n", encoding="utf-8")
            result = self.run_cli("--format", "json", "--fail-under", "75", file_path)

        self.assertEqual(result.returncode, 1)
        output = json.loads(result.stdout)
        self.assertEqual(output["files"][0]["percentage"], 50)
        self.assertEqual(output["total"]["total"], 2)
        self.assertIn("below the required 75%", result.stderr)

    def test_percentage_rounds_half_up(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "tasks.md"
            file_path.write_text("- [x] Done\n" + "- [ ] Todo\n" * 7, encoding="utf-8")
            result = self.run_cli("--format", "json", file_path)

        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["total"]["percentage"], 13)

    def test_read_error_is_reported_without_partial_output(self):
        with tempfile.TemporaryDirectory() as directory:
            missing_path = Path(directory) / "missing.md"
            result = self.run_cli(missing_path)

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("not a readable file", result.stderr)
        self.assertIn(str(missing_path), result.stderr)

    def test_invalid_utf8_is_reported_without_partial_output(self):
        with tempfile.TemporaryDirectory() as directory:
            invalid_path = Path(directory) / "invalid.md"
            invalid_path.write_bytes(b"- [x] \xff")
            result = self.run_cli(invalid_path)

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("could not read", result.stderr)


if __name__ == "__main__":
    unittest.main()
