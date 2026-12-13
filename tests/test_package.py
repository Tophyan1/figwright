"""Packaging checks for the installed `figwright` distribution."""

from importlib.resources import files


def test_package_ships_py_typed_marker() -> None:
    """The PEP 561 marker is installed, so type checkers use the inline types."""
    assert files("figwright").joinpath("py.typed").is_file()
