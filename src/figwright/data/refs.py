"""Types for the data a mark's channels take."""

from typing import Any, Protocol

__all__ = ["ArrayLike", "Channel"]


class ArrayLike(Protocol):
    """Anything with a length and indexing.

    Lists, tuples, NumPy and masked arrays, pandas and polars Series, xarray DataArrays, pint
    quantities and sequences of dates all qualify. figwright stores the object as given and passes
    it to matplotlib unchanged, so matplotlib's unit handling (dates, categories, units) applies.
    """

    def __len__(self) -> int:
        """Return the number of values."""
        ...

    def __getitem__(self, key: Any, /) -> Any:
        """Return one value or a slice."""
        ...


type Channel = ArrayLike
"""The values of a positional channel such as ``x`` or ``y``."""
