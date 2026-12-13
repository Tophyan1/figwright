"""Check the typing cases under ty, pyrefly and mypy.

Every case file in this folder is type-checked by all three checkers. A line marked
``# expect-error`` must be flagged by every checker; every other line must be clean.

Run with ``uv run python typing_tests/check.py``.
"""

import re
import subprocess
import sys
from pathlib import Path

CHECKERS = {
    "mypy": ["mypy", "--strict", "--no-error-summary", "--hide-error-context"],
    "pyrefly": ["pyrefly", "check", "--output-format", "min-text"],
    "ty": ["ty", "check", "--output-format", "concise"],
}
MARKER = "# expect-error"


def case_files() -> list[Path]:
    """Return the case files: every Python file in this folder except this script."""
    here = Path(__file__).resolve()
    return sorted(path for path in here.parent.glob("*.py") if path != here)


def flagged_lines(output: str, path: Path) -> dict[int, str]:
    """Return the line numbers of ``path`` that a checker's output reports an error on."""
    pattern = re.compile(re.escape(path.name) + r":(\d+):")
    found: dict[int, str] = {}
    for line in output.splitlines():
        match = pattern.search(line)
        if match and "error" in line.lower():
            found.setdefault(int(match.group(1)), line.strip())
    return found


def main() -> int:
    """Run every checker on every case file and report missed and unexpected errors."""
    files = case_files()
    failed = False
    for name, command in CHECKERS.items():
        result = subprocess.run(
            [*command, *map(str, files)], capture_output=True, text=True, check=False
        )
        output = result.stdout + result.stderr
        for path in files:
            lines = path.read_text(encoding="utf-8").splitlines()
            expected = {number for number, line in enumerate(lines, 1) if MARKER in line}
            flagged = flagged_lines(output, path)
            missed = sorted(expected - flagged.keys())
            unexpected = sorted(flagged.keys() - expected)
            ok = not missed and not unexpected
            failed |= not ok
            hits = len(expected & flagged.keys())
            print(f"[{'OK ' if ok else 'BAD'}] {name} {path.name}: {hits}/{len(expected)} expected")
            for number in missed:
                print(f"    missed     line {number}: {lines[number - 1].strip()}")
            for number in unexpected:
                print(f"    unexpected line {number}: {flagged[number]}")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
