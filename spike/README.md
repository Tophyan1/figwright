# Spike

Throwaway experiments that settle the expensive design decisions before `src/` exists. Nothing here
is imported by the library. Results are recorded as ADRs in `docs/adr/`.

Run the typing cases under all three checkers:

```bash
uv run python spike/check_types.py spike/projection/generics_old_style.py
```

Lines marked `# expect-error` must be flagged by every checker; all other lines must be clean.

Run each test folder in its own pytest session (one asserts that matplotlib is not imported):

```bash
uv run pytest spike/specs --rootdir spike/specs
uv run pytest spike/aesthetics --rootdir spike/aesthetics
```

`spike/` is excluded from the repository-wide Ruff, type-checker and pytest runs, and will be
deleted once `typing_tests/` replaces it.
