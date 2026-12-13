"""Tests for Axis and Limits."""

from figwright import Axis, Limits


def test_defaults_are_automatic_and_unlabelled() -> None:
    axis = Axis()
    assert axis._label is None
    assert axis._limits == Limits(None, None)


def test_constructor_takes_label_and_limits() -> None:
    axis = Axis(label="Time (s)", limits=(0, None))
    assert axis._label == "Time (s)"
    assert axis._limits == Limits(0, None)
    assert type(axis._limits) is Limits


def test_limits_accepts_a_limits_value() -> None:
    assert Axis(limits=Limits(high=5))._limits == Limits(None, 5)


def test_builders_return_copies() -> None:
    axis = Axis(label="a")
    changed = axis.label("b").limits(1, 2)
    assert (axis._label, axis._limits) == ("a", Limits())
    assert (changed._label, changed._limits) == ("b", Limits(1, 2))


def test_limits_builder_defaults_to_automatic() -> None:
    assert Axis(limits=(1, 2)).limits()._limits == Limits(None, None)


def test_label_none_removes_the_label() -> None:
    assert Axis(label="a").label(None)._label is None


def test_axes_compare_by_value_and_hash_alike() -> None:
    a = Axis(label="t", limits=(0, 10))
    b = Axis().label("t").limits(0, 10)
    assert a == b
    assert hash(a) == hash(b)
    assert a != b.label("u")
