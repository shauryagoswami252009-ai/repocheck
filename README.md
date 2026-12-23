# repocheck

A small, dependency-free command-line tool that audits a repository for the
files and practices that make an open-source project safe and welcoming to use:
README, license, security policy, contributing guide, tests, CI, dependency
updates and issue templates. It prints a score and a hint for every missing item.

Use it on your own projects, or in CI to stop a repository from slipping below a
minimum standard.

## Installation

Requires Python 3.10 or newer. No third-party packages.

```bash
pip install .
```

## Usage

```bash
repocheck                 # audit the current directory
repocheck path/to/repo    # audit another directory
repocheck --json          # machine-readable output
repocheck --min-score 80  # exit with code 1 if score < 80 (for CI)
```

Example output:

```
[PASS] README present
[FAIL] Security policy present
       -> Add SECURITY.md explaining how to report vulnerabilities privately.
...
Score: 72/100
```

Exit codes: `0` success, `1` score below `--min-score`, `2` invalid path.

## Use in GitHub Actions

```yaml
- uses: actions/checkout@v4
- run: pip install repocheck   # or: pip install .
- run: repocheck --min-score 80
```

## Development

```bash
pip install -e .
python -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities as described in
[SECURITY.md](SECURITY.md).

## License

MIT, see [LICENSE](LICENSE).
