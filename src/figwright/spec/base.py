"""Base class and helpers shared by all specs.

Specs are frozen, slotted, keyword-only dataclasses with private (underscore) fields, an explicit
public ``__init__`` and builder methods that return a modified copy (ADR 0011). Data is held by
reference and never copied (ADR 0012).
"""

import difflib
import math
import numbers
from collections.abc import Collection, Mapping
from dataclasses import Field, fields
from typing import Any, ClassVar, Self

__all__ = ["Spec", "check_choice", "check_keywords", "check_number"]


class Spec:
    """Base class of every spec.

    Subclasses are declared with ``@dataclass(frozen=True, slots=True, kw_only=True)``, plus
    ``eq=False`` when they hold data. Their fields start with an underscore; the public API is an
    explicit ``__init__`` that calls :meth:`_init`, and builder methods that call :meth:`_evolve`.

    Example:
        ```python
        @dataclass(frozen=True, slots=True, kw_only=True)
        class Axis(Spec):
            _label: str | None

            def __init__(self, *, label: str | None = None) -> None:
                self._init(_label=label)

            def label(self, text: str | None) -> Self:
                return self._evolve(_label=text)
        ```
    """

    __slots__ = ()
    # Set by @dataclass on each subclass; declared here so `fields(self)` type-checks.
    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]

    def _init(self, **values: object) -> None:
        """Set every field once, from the subclass's public ``__init__``.

        Frozen dataclasses forbid normal attribute assignment, so the values are set with
        ``object.__setattr__``. Every field must be given exactly once.

        Args:
            **values: One value per field, keyed by the field's underscore name.

        Raises:
            TypeError: If a field is missing or a name is not a field.
        """
        names = _field_names(self)
        unknown = values.keys() - names
        missing = [name for name in names if name not in values]
        if unknown or missing:
            raise TypeError(_field_error(self, "_init()", unknown, names, missing))
        for name, value in values.items():
            object.__setattr__(self, name, value)

    def _evolve(self, **changes: object) -> Self:
        """Return a copy with some fields replaced.

        Builders use this instead of ``dataclasses.replace``, which would call the public
        ``__init__`` with the underscore field names. The copy is shallow: unchanged fields, data
        included, are the same objects as in the original.

        Args:
            **changes: New values for some fields, keyed by the field's underscore name.

        Returns:
            A new instance of the same class.

        Raises:
            TypeError: If a name is not a field.
        """
        names = _field_names(self)
        unknown = changes.keys() - names
        if unknown:
            raise TypeError(_field_error(self, "_evolve()", unknown, names, []))
        new = object.__new__(type(self))
        for name in names:
            value = changes[name] if name in changes else getattr(self, name)
            object.__setattr__(new, name, value)
        return new


def check_keywords(owner: str, given: Mapping[str, object], allowed: Collection[str]) -> None:
    """Reject unknown keyword arguments, suggesting the closest valid name.

    Marks take style options as ``**options: Unpack[SomeTypedDict]``. Not every type checker
    reports unknown keys there, and at runtime a misspelt keyword would be silently ignored, so
    every mark checks its keywords with this function (ADR 0011).

    Args:
        owner: How the caller appears in the message, for example ``"Line()"``.
        given: The keyword arguments received.
        allowed: The valid keyword names.

    Raises:
        TypeError: On the first unknown keyword, with the closest valid name if there is one,
            otherwise the list of valid names.
    """
    for name in given:
        if name not in allowed:
            close = difflib.get_close_matches(name, list(allowed), n=1)
            if close:
                hint = f"Did you mean {close[0]!r}?"
            else:
                hint = f"Valid keywords: {', '.join(sorted(allowed))}."
            msg = f"{owner} got an unknown keyword {name!r}. {hint}"
            raise TypeError(msg)


def check_choice(owner: str, name: str, value: object, choices: Collection[str]) -> None:
    """Reject a value that is not one of the allowed names, suggesting the closest one.

    Type checkers catch these through ``Literal`` types; this check covers untyped callers.

    Args:
        owner: How the caller appears in the message, for example ``"Line"``.
        name: The parameter name.
        value: The value received.
        choices: The valid values.

    Raises:
        ValueError: If ``value`` is not one of ``choices``.
    """
    if isinstance(value, str) and value in choices:
        return
    close = difflib.get_close_matches(value, list(choices), n=1) if isinstance(value, str) else []
    hint = f"Did you mean {close[0]!r}? " if close else ""
    msg = f"{owner}({name}={value!r}) is not valid. {hint}Valid values: {', '.join(choices)}."
    raise ValueError(msg)


def check_number(
    owner: str, name: str, value: float, *, minimum: float, maximum: float | None = None
) -> None:
    """Reject a value that is not a finite number in ``[minimum, maximum]``.

    Args:
        owner: How the caller appears in the message, for example ``"Line"``.
        name: The parameter name.
        value: The value received.
        minimum: The smallest valid value.
        maximum: The largest valid value, or ``None`` for no upper bound.

    Raises:
        TypeError: If ``value`` is not a real number.
        ValueError: If ``value`` is out of range, infinite or NaN.
    """
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        msg = f"{owner}({name}={value!r}): {name} must be a number."
        raise TypeError(msg)
    if math.isfinite(value) and value >= minimum and (maximum is None or value <= maximum):
        return
    if maximum is not None:
        expected = f"a number from {minimum:g} to {maximum:g}"
    elif math.isinf(minimum):
        expected = "a finite number"
    else:
        expected = f"a number of {minimum:g} or more"
    msg = f"{owner}({name}={value!r}): {name} must be {expected}."
    raise ValueError(msg)


def _field_names(spec: Spec) -> list[str]:
    return [field.name for field in fields(spec)]


def _field_error(
    spec: Spec, method: str, unknown: Collection[str], names: list[str], missing: list[str]
) -> str:
    problems: list[str] = []
    for name in sorted(unknown):
        close = difflib.get_close_matches(name, names, n=1)
        hint = f" (did you mean {close[0]!r}?)" if close else ""
        problems.append(f"unknown field {name!r}{hint}")
    problems.extend(f"missing field {name!r}" for name in missing)
    return f"{type(spec).__name__}.{method}: {'; '.join(problems)}. Fields: {', '.join(names)}."
