"""Base class of every mark."""

import numbers
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Generic, Self, TypeVar

from figwright.data.sources import DataLike, DataSource, as_source
from figwright.spec.base import Spec, check_number
from figwright.spec.projection import Projection
from figwright.spec.style import Color

__all__ = ["Mark", "check_color"]

# Explicitly contravariant: PEP 695 syntax would infer covariance from an unused parameter
# (ADR 0010).
P_contra = TypeVar("P_contra", bound=Projection, contravariant=True)


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Mark(Spec, Generic[P_contra]):  # noqa: UP046
    """A layer that can be drawn on panels of the projections ``P_contra``.

    A mark is contravariant in its projection: ``Line`` is a ``Mark[Cartesian | Polar]`` and is
    accepted wherever a ``Mark[Cartesian]`` or a ``Mark[Polar]`` is. Marks hold data, so they
    compare by identity (ADR 0012).

    Every mark has a legend label, a drawing order, optional ``data`` that its column references
    are read from, and ``mpl_kwargs``, a last-resort passthrough of matplotlib keyword arguments
    applied after figwright's own.
    """

    _label: str | None
    _z_order: float | None
    _data: DataSource | None
    _mpl_kwargs: Mapping[str, object]

    @staticmethod
    def _common_fields(
        owner: str,
        label: str | None,
        z_order: float | None,
        data: DataLike | None,
        mpl_kwargs: Mapping[str, object] | None,
    ) -> dict[str, object]:
        """Validate the arguments every mark takes and return them as field values.

        ``mpl_kwargs`` is copied once into a read-only mapping, so later changes to the caller's
        dict have no effect (ADR 0012). It holds options, not data. ``data`` is held by reference.
        """
        if z_order is not None:
            check_number(owner, "z_order", z_order, minimum=-float("inf"))
        options = dict(mpl_kwargs or {})
        for key in options:
            if not isinstance(key, str):
                msg = (
                    f"{owner}(mpl_kwargs=...): keys must be matplotlib parameter names; "
                    f"got {key!r}."
                )
                raise TypeError(msg)
        return {
            "_label": label,
            "_z_order": z_order,
            "_data": None if data is None else as_source(owner, data),
            "_mpl_kwargs": MappingProxyType(options),
        }

    def label(self, text: str | None) -> Self:
        """Return a copy with a new legend label.

        Args:
            text: The label, or ``None`` to leave the mark out of the legend.

        Returns:
            A new mark.
        """
        return self._evolve(_label=text)

    def z_order(self, value: float | None) -> Self:
        """Return a copy with a new drawing order.

        Args:
            value: Marks with a higher value are drawn on top; ``None`` uses matplotlib's default.

        Returns:
            A new mark.

        Raises:
            ValueError: If ``value`` is infinite or NaN.
        """
        if value is not None:
            check_number(f"{type(self).__name__}.z_order", "value", value, minimum=-float("inf"))
        return self._evolve(_z_order=value)


def check_color(owner: str, name: str, value: Color | None) -> None:
    """Reject a value that cannot be one colour.

    Only the shape is checked here: a string, or a tuple of 3 or 4 numbers. Whether a string names
    a colour is checked at render time, where matplotlib is available (ADR 0013).

    Args:
        owner: How the caller appears in the message, for example ``"Scatter"``.
        name: The parameter name.
        value: The value received.

    Raises:
        TypeError: If ``value`` is neither ``None``, a string nor an RGB(A) tuple.
    """
    if value is None or isinstance(value, str):
        return
    if (
        isinstance(value, tuple)
        and len(value) in (3, 4)
        and all(isinstance(part, numbers.Real) for part in value)
    ):
        return
    msg = (
        f"{owner}({name}={value!r}): {name} must be one colour: a name such as 'steelblue', a hex "
        f"string such as '#4682b4', or an RGB(A) tuple such as (0.1, 0.2, 0.5)."
    )
    raise TypeError(msg)
