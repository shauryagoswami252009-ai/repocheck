# Contributing to repocheck

Thanks for helping! Bug reports, new checks, docs fixes and tests are all welcome.

## Getting set up

```bash
git clone <your fork>
cd repocheck
pip install -e .
python -m unittest discover -s tests -v
```

## Making a change

1. Open an issue first for anything bigger than a small fix, so we can agree on the approach.
2. Create a branch, make your change, and add or update tests.
3. Make sure all tests pass, then open a pull request describing what and why.

## Adding a new check

Checks live in `src/repocheck/checks.py` inside `run_checks`. Each check is a
`Result` with an id, a title, a pass/fail value, a weight and a hint telling the
user how to fix it. Keep the tool dependency-free and avoid network access.

## Conduct

Be respectful. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
