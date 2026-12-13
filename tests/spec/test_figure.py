"""Tests for Figure and Size."""

import math
from dataclasses import dataclass

import pytest

from figwright import Figure, Panel, Size
from figwright.marks.base import Mark
from figwright.spec.figure import SINGLE_PANEL_KEY
from figwright.spec.projection import Cartesian


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class FakeMark(Mark[Cartesian]):
    def __init__(self) -> None:
        self._init()


def test_defaults() -> None:
    figure = Figure()
    assert figure._size == Size(8, 5)
    assert figure._size.unit == "in"
    assert figure._dpi == 100
    assert figure._title is None
    assert figure._panel._layers == ()


def test_single_panel_key_is_main() -> None:
    assert SINGLE_PANEL_KEY == "main"


def test_size_tuple_means_inches() -> None:
    assert Figure(size=(6, 4))._size == Size(6, 4, unit="in")


def test_size_with_unit_is_kept() -> None:
    size = Size(12, 8, unit="cm")
    assert Figure(size=size)._size is size


@pytest.mark.parametrize("dpi", [0, -10, math.inf, math.nan])
def test_invalid_dpi_is_rejected(dpi: float) -> None:
    with pytest.raises(ValueError, match=r"dpi must be a positive number, such as 100\."):
        Figure(dpi=dpi)


@pytest.mark.parametrize(("width", "height"), [(0, 5), (8, -1), (math.inf, 5), (8, math.nan)])
def test_invalid_size_is_rejected(width: float, height: float) -> None:
    with pytest.raises(
        ValueError, match=r"width and height must be positive, such as Size\(8, 5\)"
    ):
        Size(width, height)


def test_invalid_size_tuple_is_rejected() -> None:
    with pytest.raises(ValueError, match=r"Size\(width=0, height=5\)"):
        Figure(size=(0, 5))


def test_add_goes_to_the_single_panel() -> None:
    first, second = FakeMark(), FakeMark()
    figure = Figure().add(first).add(second)
    assert figure._panel._layers == (first, second)


def test_panel_replaces_the_single_panel() -> None:
    panel = Panel().x_label("Time")
    assert Figure().add(FakeMark()).panel(panel)._panel is panel


def test_add_after_panel_keeps_its_configuration() -> None:
    mark = FakeMark()
    figure = Figure().panel(Panel().x_label("Time")).add(mark)
    assert figure._panel._x._label == "Time"
    assert figure._panel._layers == (mark,)


def test_panel_rejects_non_panels_with_a_hint() -> None:
    expected = r"Figure\.panel\(\) takes a Panel; got FakeMark\. Add marks with Figure\.add\(\)"
    with pytest.raises(TypeError, match=expected):
        Figure().panel(FakeMark())  # type: ignore[arg-type]  # ty: ignore[invalid-argument-type]


def test_title_and_original_unchanged() -> None:
    figure = Figure()
    titled = figure.title("Signal")
    assert titled._title == "Signal"
    assert figure._title is None
    assert titled.title(None)._title is None


def test_figures_are_slotted_and_compare_by_identity() -> None:
    assert not hasattr(Figure(), "__dict__")
    assert Figure() != Figure()
