"""Failures and refusals that the command line renders as one sentence.

A failure *about the request* - a configuration file that will not parse, say -
is a :class:`DivinationError`, and is an answer rather than a bug, so the
command line prints it as a line rather than a traceback. Anything else
reaching the top is a bug, and a traceback is the right output for one.

An error carries a ``code`` and the ``details`` its message needs, never prose:
the wording lives in :mod:`mcp_divination.messages`, so one table renders both
an error and a refusal recorded from one.

A :class:`Refusal` is the same facts recorded instead of raised, for a command
that must report **every** reason it will not proceed rather than the first.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


class DivinationError(Exception):
    """A failure a caller should be told about in a sentence."""

    def __init__(self, code: str, **details: Any) -> None:
        super().__init__(code, details)
        self.code = code
        self.details: Mapping[str, Any] = details

    def __str__(self) -> str:
        inside = ", ".join(f"{name}={value!r}" for name, value in self.details.items())
        return f"{type(self).__name__}({self.code!r}{', ' if inside else ''}{inside})"

    __repr__ = __str__


class Refusal:
    """One reason a command will not proceed, recorded rather than raised."""

    __slots__ = ("code", "details", "overridable")

    def __init__(self, code: str, *, overridable: bool = True, **details: Any) -> None:
        self.code = code
        self.details: Mapping[str, Any] = details
        self.overridable = overridable
        """Whether ``--force`` can proceed past this one.

        False for a file that does not parse: nothing can rewrite one key of a
        file it cannot read. A refusal about *content* - something valid that
        the command declines to destroy - is the caller's to override.
        """

    @classmethod
    def of(cls, error: DivinationError, *, overridable: bool = False) -> Refusal:
        """Record ``error`` as a refusal instead of letting it propagate."""
        return cls(error.code, overridable=overridable, **dict(error.details))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Refusal):
            return NotImplemented
        return (self.code, dict(self.details), self.overridable) == (
            other.code,
            dict(other.details),
            other.overridable,
        )

    def __hash__(self) -> int:
        return hash((self.code, tuple(sorted(self.details.items(), key=str)), self.overridable))

    def __repr__(self) -> str:
        inside = ", ".join(f"{name}={value!r}" for name, value in self.details.items())
        return f"Refusal({self.code!r}{', ' if inside else ''}{inside})"


__all__ = ["DivinationError", "Refusal"]
