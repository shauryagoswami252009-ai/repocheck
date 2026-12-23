import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from repocheck.checks import run_checks, score
from repocheck.cli import main


def make_repo(files: dict[str, str]) -> Path:
    root = Path(tempfile.mkdtemp())
    for name, text in files.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return root


class ChecksTest(unittest.TestCase):
    def test_empty_repo_scores_zero(self):
        self.assertEqual(score(run_checks(make_repo({}))), 0)

    def test_full_repo_scores_100(self):
        root = make_repo({
            "README.md": "# X\n## Installation\n## Usage\n",
            "LICENSE": "MIT",
            "CONTRIBUTING.md": "x",
            "SECURITY.md": "x",
            "CODE_OF_CONDUCT.md": "x",
            ".gitignore": "x",
            "tests/test_a.py": "x",
            ".github/workflows/ci.yml": "x",
            ".github/dependabot.yml": "x",
            ".github/ISSUE_TEMPLATE/bug.md": "x",
        })
        self.assertEqual(score(run_checks(root)), 100)

    def test_readme_without_sections_fails_usage_check(self):
        results = {r.id: r for r in run_checks(make_repo({"README.md": "hello"}))}
        self.assertTrue(results["readme"].passed)
        self.assertFalse(results["readme-usage"].passed)

    def test_files_found_in_github_dir_case_insensitive(self):
        results = {r.id: r for r in run_checks(make_repo({".github/Security.MD": "x"}))}
        self.assertTrue(results["security"].passed)

    def test_node_modules_tests_ignored(self):
        results = {r.id: r for r in run_checks(make_repo({"node_modules/a/test_x.py": "x"}))}
        self.assertFalse(results["tests"].passed)

    def test_not_a_directory_raises(self):
        with self.assertRaises(NotADirectoryError):
            run_checks("/definitely/not/here")


class CliTest(unittest.TestCase):
    def test_json_output(self):
        buf = StringIO()
        with redirect_stdout(buf):
            code = main([str(make_repo({"LICENSE": "x"})), "--json"])
        self.assertEqual(code, 0)
        self.assertIn("score", json.loads(buf.getvalue()))

    def test_min_score_fails(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(main([str(make_repo({})), "--min-score", "50"]), 1)

    def test_bad_path_exit_code(self):
        self.assertEqual(main(["/definitely/not/here"]), 2)


if __name__ == "__main__":
    unittest.main()
