import unittest

from md_check_progress.cli import count_tasks


class CountTasksTests(unittest.TestCase):
    def test_counts_checked_and_unchecked_items(self):
        markdown = "- [x] First\n- [ ] Second\n  - [X] Nested\n"
        self.assertEqual(count_tasks(markdown), (2, 3))

    def test_ignores_non_task_checkboxes(self):
        markdown = "Text [x]\n- [xylophone] Not a task\n- [ ] Task\n"
        self.assertEqual(count_tasks(markdown), (0, 1))

    def test_empty_markdown(self):
        self.assertEqual(count_tasks("No tasks here.\n"), (0, 0))


if __name__ == "__main__":
    unittest.main()
