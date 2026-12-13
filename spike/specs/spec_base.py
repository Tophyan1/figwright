"""Spec base: private fields, explicit public __init__, and a copy helper replacing dataclasses.replace."""

import difflib
from collections.abc import Collection, Mapping
from dataclasses import Field, fields
from typing import Any, ClassVar, Self


class Spec:
    """Base of all specs. Subclasses are frozen, slotted, keyword-only dataclasses."""

    __slots__ = ()
    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]  # set by @dataclass on each subclass

    def _init(self, **values: object) -> None:
        """Set every field once from a public __init__ (frozen dataclasses forbid normal setattr)."""
        names = {f.name for f in fields(self)}
        unknown = values.keys() - names
        missing = names - values.keys()
        if unknown or missing:
            msg = f"{type(self).__name__}: unknown fields {sorted(unknown)}, missing {sorted(missing)}"
            raise TypeError(msg)
        for name, value in values.items():
            object.__setattr__(self, name, value)

    def _evolve(self, **changes: object) -> Self:
        """Return a shallow copy with some fields replaced. Field values are shared, never copied."""
        names = [f.name for f in fields(self)]
        unknown = changes.keys() - set(names)
        if unknown:
            msg = f"{type(self).__name__}: unknown fields {sorted(unknown)}"
            raise TypeError(msg)
        new = object.__new__(type(self))
        for name in names:
            object.__setattr__(new, name, changes[name] if name in changes else getattr(self, name))
        return new


def check_keywords(owner: str, given: Mapping[str, object], allowed: Collection[str]) -> None:
    """Reject unknown style keywords at runtime: ty does not check keys of Unpack[TypedDict]."""
    for name in given:
        if name not in allowed:
            close = difflib.get_close_matches(name, list(allowed), n=1)
            hint = f" Did you mean {close[0]!r}?" if close else f" Valid keywords: {', '.join(sorted(allowed))}."
            msg = f"{owner} got an unknown keyword {name!r}.{hint}"
            raise TypeError(msg)
