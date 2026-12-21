"""Resolve a mark's channels to the values passed to matplotlib.

Values are returned as given, never converted (ADR 0005). This module never imports matplotlib.
"""

import difflib
from typing import Any

from figwright.data.refs import Channel, ColumnRef
from figwright.data.sources import DataSource
from figwright.errors import ColumnNotFoundError

__all__ = ["resolve_position"]

_MAX_LISTED = 20


def resolve_position(owner: str, channel: str, value: Channel, data: DataSource | None) -> Any:
    """Return the values of a positional channel such as ``x`` or ``y``.

    ``col("name")`` and a bare string both name a column (ADR 0013), which is read from ``data``.
    Any other value is returned unchanged.

    Args:
        owner: The mark, as it appears in messages, for example ``"Line"``.
        channel: The channel name, for example ``"x"``.
        value: The channel's value, as stored in the mark.
        data: The data in scope, or ``None`` if there is none.

    Returns:
        The values, or the column as the data's own object. Typed ``Any``: it goes to matplotlib
        as given, and matplotlib accepts more than its type hints describe (dates, categories and
        units through its units registry).

    Raises:
        TypeError: If ``value`` names a column and there is no data in scope.
        ColumnNotFoundError: If ``data`` has no such column.
    """
    if isinstance(value, ColumnRef):
        name = value._name
    elif isinstance(value, str):
        name = value
    else:
        return value
    if data is None:
        msg = (
            f"{owner}({channel}={value!r}) names a column, but there is no data to read it "
            f"from. Pass data= to the {owner}, its Panel or the Figure, or pass the values instead"
        )
        if isinstance(value, str):
            msg += f"; for a single category, pass a list: {channel}=[{value!r}]"
        raise TypeError(msg + ".")
    if not data.has(name):
        raise ColumnNotFoundError(_missing_column(owner, channel, value, name, data))
    return data.column(name)


def _missing_column(owner: str, channel: str, value: Channel, name: str, data: DataSource) -> str:
    names = list(data.names())
    close = difflib.get_close_matches(name, names, n=1)
    hint = f" Did you mean {close[0]!r}?" if close else ""
    listed = ", ".join(repr(each) for each in names[:_MAX_LISTED])
    if len(names) > _MAX_LISTED:
        listed += f" and {len(names) - _MAX_LISTED} more"
    available = f"Available columns: {listed}." if names else "The data has no columns."
    return f"{owner}({channel}={value!r}): there is no column {name!r}.{hint} {available}"
