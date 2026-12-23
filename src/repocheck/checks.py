"""Health checks for a source repository. Standard library only."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}


@dataclass(frozen=True)
class Result:
    id: str
    title: str
    passed: bool
    weight: int
    hint: str


def _find_file(root: Path, names: set[str]) -> Path | None:
    """Look for a file by case-insensitive name in the root, .github/ and docs/."""
    for base in (root, root / ".github", root / "docs"):
        if not base.is_dir():
            continue
        for p in base.iterdir():
            if p.is_file() and p.name.lower() in names:
                return p
    return None


def _variants(stem: str) -> set[str]:
    return {stem, f"{stem}.md", f"{stem}.txt", f"{stem}.rst"}


def _read(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _has_tests(root: Path) -> bool:
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        name = p.name.lower()
        if p.is_dir() and name in {"tests", "test", "spec", "__tests__"}:
            return True
        if p.is_file() and (
            name.startswith("test_") or ".test." in name or ".spec." in name
            or name.endswith("_test.go")
        ):
            return True
    return False


def _has_ci(root: Path) -> bool:
    wf = root / ".github" / "workflows"
    if wf.is_dir() and any(p.suffix in {".yml", ".yaml"} for p in wf.iterdir()):
        return True
    return (root / ".gitlab-ci.yml").is_file() or (root / ".circleci" / "config.yml").is_file()


def run_checks(root: str | Path) -> list[Result]:
    root = Path(root)
    if not root.is_dir():
        raise NotADirectoryError(f"{root} is not a directory")

    readme = _find_file(root, _variants("readme"))
    readme_text = _read(readme).lower()
    gh = root / ".github"

    return [
        Result("readme", "README present", readme is not None, 15,
               "Add a README.md explaining what the project is and why it exists."),
        Result("readme-usage", "README has install and usage sections",
               "install" in readme_text and "usage" in readme_text, 10,
               "Add 'Installation' and 'Usage' headings to the README."),
        Result("license", "License file present",
               _find_file(root, _variants("license") | _variants("copying")) is not None, 15,
               "Add a LICENSE file (see https://choosealicense.com)."),
        Result("contributing", "Contributing guide present",
               _find_file(root, _variants("contributing")) is not None, 10,
               "Add CONTRIBUTING.md so newcomers know how to help."),
        Result("security", "Security policy present",
               _find_file(root, _variants("security")) is not None, 10,
               "Add SECURITY.md explaining how to report vulnerabilities privately."),
        Result("conduct", "Code of conduct present",
               _find_file(root, _variants("code_of_conduct")) is not None, 5,
               "Add CODE_OF_CONDUCT.md."),
        Result("gitignore", ".gitignore present", (root / ".gitignore").is_file(), 5,
               "Add a .gitignore so build and editor files are not committed."),
        Result("tests", "Automated tests present", _has_tests(root), 10,
               "Add a tests/ directory with automated tests."),
        Result("ci", "Continuous integration configured", _has_ci(root), 10,
               "Add a CI workflow, e.g. .github/workflows/ci.yml."),
        Result("deps", "Automated dependency updates configured",
               any((gh / n).is_file() for n in ("dependabot.yml", "dependabot.yaml"))
               or (root / "renovate.json").is_file(), 5,
               "Add .github/dependabot.yml to keep dependencies current."),
        Result("templates", "Issue templates present",
               (gh / "ISSUE_TEMPLATE").is_dir() or (gh / "issue_template.md").is_file(), 5,
               "Add .github/ISSUE_TEMPLATE/ so bug reports contain useful details."),
    ]


def score(results: list[Result]) -> int:
    """Weighted percentage (0-100) of checks passed."""
    total = sum(r.weight for r in results)
    if total == 0:
        return 0
    return round(100 * sum(r.weight for r in results if r.passed) / total)
