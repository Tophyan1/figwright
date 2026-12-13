"""Resolve a mark's channels to the values passed to matplotlib.

Values are returned as given, never converted (ADR 0005). This module never imports matplotlib.
"""

from typing import Any

from figwright.data.refs import Channel

__all__ = ["resolve_position"]


def resolve_position(owner: str, channel: str, value: Channel) -> Any:
    """Return the values of a positional channel such as ``x`` or ``y``.

    A string in a positional channel names a column (ADR 0013). Columns need data in scope, which
    marks, panels and figures cannot take yet, so a string is rejected with a hint.

    Args:
        owner: The mark, as it appears in messages, for example ``"Line"``.
        channel: The channel name, for example ``"x"``.
        value: The channel's value, as stored in the mark.

    Returns:
        The value itself, unchanged. Typed ``Any``: it goes to matplotlib as given, and matplotlib
        accepts more than its type hints describe (dates, categories and units through its units
        registry).

    Raises:
        TypeError: If ``value`` is a string.
    """
    if isinstance(value, str):
        msg = (
            f"{owner}({channel}={value!r}): a string in a position channel names a column, and "
            f"figwright cannot read columns from data yet. Pass the values instead; for a single "
            f"category, pass a list: {channel}=[{value!r}]."
        )
        raise TypeError(msg)
    return value
