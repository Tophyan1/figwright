"""Tests for Panel."""

from dataclasses import dataclass

import numpy as np
import pytest

from figwright import Axis, Limits, Panel
from figwright.marks.base import Mark
from figwright.spec.projection import Cartesian


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class FakeMark(Mark[Cartesian]):
    _x: object

    def __init__(self, x: object) -> None:
        self._init(_x=x)


def test_new_panel_is_empty_with_default_axes() -> None:
    panel = Panel()
    assert panel._title is None
    assert panel._layers == ()
    assert panel._x == Axis()
    assert panel._y == Axis()


def test_add_appends_layers_in_order() -> None:
    first, second, third = FakeMark(1), FakeMark(2), FakeMark(3)
    panel = Panel().add(first).add(second, third)
    assert panel._layers == (first, second, third)


def test_add_leaves_the_original_unchanged() -> None:
    panel = Panel()
    panel.add(FakeMark(1))
    assert panel._layers == ()


def test_add_keeps_marks_and_their_data_by_reference() -> None:
    x = np.arange(10)
    mark = FakeMark(x)
    layer = Panel().add(mark).title("t").x_label("x")._layers[0]
    assert layer is mark
    assert layer._x is x


def test_add_rejects_non_marks_with_a_hint() -> None:
    expected = r"Panel\.add\(\) takes marks such as Line or Scatter; argument 2 is Axis\."
    with pytest.raises(TypeError, match=expected):
        Panel().add(FakeMark(1), Axis())  # type: ignore[arg-type]  # ty: ignore[invalid-argument-type]


def test_title() -> None:
    panel = Panel().title("Raw")
    assert panel._title == "Raw"
    assert panel.title(None)._title is None


def test_axis_shortcuts_change_one_axis_only() -> None:
    panel = Panel().x_label("Time").y_label("Value").x_limits(0, None).y_limits(high=5)
    assert panel._x == Axis(label="Time", limits=(0, None))
    assert panel._y == Axis(label="Value", limits=(None, 5))


def test_shortcuts_keep_other_axis_settings() -> None:
    panel = Panel().x_axis(Axis(label="Time", limits=(0, 1))).x_label("Duration")
    assert panel._x._limits == Limits(0, 1)


def test_axis_replaces_all_settings() -> None:
    panel = Panel().x_label("Time").x_axis(Axis(limits=(0, 1)))
    assert panel._x == Axis(limits=(0, 1))
    assert panel.y_axis(Axis(label="v"))._y._label == "v"


def test_panels_compare_by_identity() -> None:
    assert Panel() != Panel()
    assert len({Panel(), Panel()}) == 2
