"""Run ty, pyrefly and mypy on one file and compare their errors with `# expect-error` markers."""

import re
import subprocess
import sys
from pathlib import Path

CHECKERS = {
    "mypy": ["mypy", "--strict", "--no-error-summary", "--hide-error-context"],
    "pyrefly": ["pyrefly", "check", "--output-format", "min-text"],
    "ty": ["ty", "check", "--output-format", "concise"],
}


def main(path: Path) -> int:
    lines = path.read_text(encoding="utf-8").splitlines()
    expected = {i for i, line in enumerate(lines, 1) if "# expect-error" in line}
    pattern = re.compile(re.escape(path.name) + r":(\d+):")
    failed = False
    for name, command in CHECKERS.items():
        extra = ["--search-path", str(path.parent)] if name == "pyrefly" else []
        result = subprocess.run(
            ["uv", "run", *command, *extra, str(path)], capture_output=True, text=True, check=False
        )
        output = result.stdout + result.stderr
        messages: dict[int, list[str]] = {}
        for out_line in output.splitlines():
            match = pattern.search(out_line)
            if match and ("error" in out_line.lower()):
                messages.setdefault(int(match.group(1)), []).append(out_line.strip())
        flagged = set(messages)
        missed = sorted(expected - flagged)
        unexpected = sorted(flagged - expected)
        status = "OK " if not missed and not unexpected else "BAD"
        failed |= status == "BAD"
        print(f"[{status}] {name}: {len(expected & flagged)}/{len(expected)} expected errors")
        for line_no in missed:
            print(f"    missed     line {line_no}: {lines[line_no - 1].strip()}")
        for line_no in unexpected:
            print(f"    unexpected line {line_no}: {messages[line_no][0]}")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
