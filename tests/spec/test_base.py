"""Tests for the spec base class (ADR 0011) and data held by reference (ADR 0012)."""

import dataclasses
import importlib
import pkgutil
import subprocess
import sys
from collections.abc import Iterator
from typing import Self

import numpy as np
import pandas as pd
import polars as pl
import pytest

from figwright.spec.base import Spec, check_keywords


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class DataSpec(Spec):
    """A data-holding spec, like a mark: compares by identity."""

    _x: object
    _label: str | None
    _width: float

    def __init__(self, x: object, *, label: str | None = None, width: float = 1.0) -> None:
        self._init(_x=x, _label=label, _width=width)

    def label(self, text: str | None) -> Self:
        return self._evolve(_label=text)

    def width(self, value: float) -> Self:
        return self._evolve(_width=value)


@dataclasses.dataclass(frozen=True, slots=True, kw_only=True)
class ConfigSpec(Spec):
    """A pure configuration spec, like an axis: value equality, hashable."""

    _label: str | None
    _limits: tuple[float | None, float | None]

    def __init__(
        self, *, label: str | None = None, limits: tuple[float | None, float | None] = (None, None)
    ) -> None:
        self._init(_label=label, _limits=limits)

    def label(self, text: str | None) -> Self:
        return self._evolve(_label=text)


def data_cases() -> list[object]:
    x = np.linspace(0, 1, 1_000)
    return [x, pd.Series(x), pl.Series(x), [1.0, 2.0], np.ma.masked_invalid([1.0, np.nan])]


DATA_IDS = ["numpy", "pandas", "polars", "list", "masked"]


# --- _init -----------------------------------------------------------------------------------


def test_init_sets_every_field() -> None:
    spec = DataSpec([1.0], label="a", width=2.0)
    assert (spec._x, spec._label, spec._width) == ([1.0], "a", 2.0)


def test_init_rejects_unknown_fields_with_a_suggestion() -> None:
    spec = object.__new__(DataSpec)
    with pytest.raises(
        TypeError, match=r"DataSpec\._init\(\): unknown field '_lable' \(did you mean '_label'\?\)"
    ):
        spec._init(_x=1, _lable="a", _label="a", _width=1.0)


def test_init_rejects_missing_fields() -> None:
    spec = object.__new__(DataSpec)
    with pytest.raises(TypeError, match=r"missing field '_width'\. Fields: _x, _label, _width\."):
        spec._init(_x=1, _label="a")


# --- _evolve ---------------------------------------------------------------------------------


def test_builders_return_a_new_instance_and_leave_the_original_unchanged() -> None:
    spec = DataSpec([1.0], label="a")
    changed = spec.label("b").width(3.0)
    assert changed is not spec
    assert type(changed) is DataSpec
    assert (spec._label, spec._width) == ("a", 1.0)
    assert (changed._label, changed._width) == ("b", 3.0)


def test_evolve_shares_unchanged_fields() -> None:
    limits = (0.0, None)
    spec = ConfigSpec(limits=limits)
    assert spec.label("t")._limits is limits


def test_evolve_rejects_unknown_fields_with_a_suggestion() -> None:
    with pytest.raises(
        TypeError,
        match=r"DataSpec\._evolve\(\): unknown field '_lable' \(did you mean '_label'\?\)",
    ):
        DataSpec([1.0])._evolve(_lable="a")


def test_dataclasses_replace_cannot_be_used() -> None:
    """Why `_evolve` exists: `replace` calls the public __init__ with the underscore names."""
    with pytest.raises(TypeError):
        dataclasses.replace(DataSpec([1.0]), _label="a")


# --- data by reference (ADR 0012) ------------------------------------------------------------


@pytest.mark.parametrize("x", data_cases(), ids=DATA_IDS)
def test_data_is_held_by_reference_through_builders(x: object) -> None:
    spec = DataSpec(x).label("a").width(2.0).label("b")
    assert spec._x is x
    if isinstance(x, np.ndarray):
        assert np.shares_memory(spec._x, x)


@pytest.mark.parametrize("x", data_cases(), ids=DATA_IDS)
def test_data_specs_compare_and_hash_by_identity(x: object) -> None:
    a, b = DataSpec(x), DataSpec(x)
    assert a != b
    assert len({a, b}) == 2


def test_config_specs_have_value_equality_and_are_hashable() -> None:
    a = ConfigSpec(label="t", limits=(0.0, None))
    b = ConfigSpec(limits=(0.0, None)).label("t")
    assert a == b
    assert hash(a) == hash(b)
    assert a != a.label("u")


# --- frozen, slotted, introspectable ---------------------------------------------------------


def test_specs_are_frozen_and_slotted() -> None:
    spec = DataSpec([1.0])
    field = "_label"
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(spec, field, "x")
    assert not hasattr(spec, "__dict__")


def test_repr_and_fields_still_work() -> None:
    spec = DataSpec(np.arange(3), label="a")
    assert repr(spec) == "DataSpec(_x=array([0, 1, 2]), _label='a', _width=1.0)"
    assert [field.name for field in dataclasses.fields(spec)] == ["_x", "_label", "_width"]


# --- check_keywords --------------------------------------------------------------------------


def test_check_keywords_accepts_valid_keywords() -> None:
    check_keywords("Line()", {"line_width": 2}, {"line_width", "line_style"})


def test_check_keywords_suggests_the_closest_name() -> None:
    with pytest.raises(
        TypeError,
        match=r"Line\(\) got an unknown keyword 'line_widht'\. Did you mean 'line_width'\?",
    ):
        check_keywords("Line()", {"line_widht": 2}, {"line_width", "line_style"})


def test_check_keywords_lists_valid_names_when_nothing_is_close() -> None:
    with pytest.raises(
        TypeError, match=r"unknown keyword 'zorder'\. Valid keywords: line_style, line_width\."
    ):
        check_keywords("Line()", {"zorder": 3}, {"line_width", "line_style"})


# --- invariants for every spec in the package (hard rule 3) ----------------------------------


def spec_problems(cls: type[Spec]) -> list[str]:
    """List the ways a Spec subclass breaks the frozen, slotted, keyword-only rule."""
    params = vars(cls).get("__dataclass_params__")  # set on the class by its own @dataclass
    if params is None:
        return ["not decorated with @dataclass"]
    problems: list[str] = []
    if not params.frozen:
        problems.append("not frozen")
    if "__slots__" not in vars(cls):
        problems.append("not slotted")
    for field in dataclasses.fields(cls):
        if not field.name.startswith("_"):
            problems.append(f"field {field.name!r} is public")
        if not field.kw_only:
            problems.append(f"field {field.name!r} is not keyword-only")
    return problems


# The packages that hold specs and must never import matplotlib (hard rule 1).
SPEC_PACKAGES = ("figwright.spec", "figwright.marks", "figwright.data")


def figwright_specs() -> Iterator[type[Spec]]:
    for package_name in SPEC_PACKAGES:
        package = importlib.import_module(package_name)
        for module in pkgutil.walk_packages(package.__path__, f"{package_name}."):
            importlib.import_module(module.name)
    pending = list(Spec.__subclasses__())
    while pending:
        cls = pending.pop()
        pending.extend(cls.__subclasses__())
        # @dataclass(slots=True) replaces the class; the original may linger in __subclasses__().
        owner = sys.modules.get(cls.__module__)
        if cls.__module__.startswith("figwright.") and getattr(owner, cls.__name__, None) is cls:
            yield cls


def test_spec_problems_detects_a_mutable_unslotted_spec() -> None:
    @dataclasses.dataclass
    class Loose(Spec):
        label: str

    assert spec_problems(Loose) == [
        "not frozen",
        "not slotted",
        "field 'label' is public",
        "field 'label' is not keyword-only",
    ]
    assert spec_problems(DataSpec) == []


def test_every_figwright_spec_is_frozen_slotted_and_keyword_only() -> None:
    problems = {cls.__qualname__: spec_problems(cls) for cls in figwright_specs()}
    assert {"Axis", "ColumnRef", "Figure", "Mark", "Panel"} <= problems.keys()
    assert {name: found for name, found in problems.items() if found} == {}


def test_figwright_spec_marks_and_data_import_without_matplotlib() -> None:
    modules = ["figwright"]
    for package_name in SPEC_PACKAGES:
        package = importlib.import_module(package_name)
        modules += [
            info.name for info in pkgutil.walk_packages(package.__path__, f"{package_name}.")
        ]
    code = f"import sys, {', '.join(modules)}; sys.exit('matplotlib' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code], check=False).returncode == 0
