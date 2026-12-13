"""Hard rules about imports, checked on the source code.

1. Only `figwright.render`, `figwright.theme.compile` and `figwright.output` import matplotlib.
2. pyplot is imported only in `figwright/output/interactive.py`.
"""

import ast
from pathlib import Path

import figwright

PACKAGE = Path(figwright.__file__).parent
MATPLOTLIB_ALLOWED = ("render/", "theme/compile.py", "output/")
PYPLOT_ALLOWED = ("output/interactive.py",)


def imported_modules(path: Path) -> set[str]:
    """Return every module name a file imports, at any depth (including inside functions)."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def source_files() -> dict[str, set[str]]:
    return {
        path.relative_to(PACKAGE).as_posix(): imported_modules(path)
        for path in sorted(PACKAGE.rglob("*.py"))
    }


def test_only_render_theme_compile_and_output_import_matplotlib() -> None:
    offenders = [
        name
        for name, modules in source_files().items()
        if any(module == "matplotlib" or module.startswith("matplotlib.") for module in modules)
        and not name.startswith(MATPLOTLIB_ALLOWED)
    ]
    assert offenders == []


def test_pyplot_is_imported_only_for_interactive_display() -> None:
    offenders = [
        name
        for name, modules in source_files().items()
        if "matplotlib.pyplot" in modules and name not in PYPLOT_ALLOWED
    ]
    assert offenders == []


def test_the_scan_sees_render_importing_matplotlib() -> None:
    assert "matplotlib.figure" in source_files()["render/pipeline.py"]
