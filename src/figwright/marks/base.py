"""Base class of every mark."""

from dataclasses import dataclass
from typing import Generic, TypeVar

from figwright.spec.base import Spec
from figwright.spec.projection import Projection

__all__ = ["Mark"]

# Explicitly contravariant: PEP 695 syntax would infer covariance from an unused parameter
# (ADR 0010).
P_contra = TypeVar("P_contra", bound=Projection, contravariant=True)


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Mark(Spec, Generic[P_contra]):  # noqa: UP046
    """A layer that can be drawn on panels of the projections ``P_contra``.

    A mark is contravariant in its projection: ``Line`` is a ``Mark[Cartesian | Polar]`` and is
    accepted wherever a ``Mark[Cartesian]`` or a ``Mark[Polar]`` is. Marks hold data, so they
    compare by identity (ADR 0012).
    """
