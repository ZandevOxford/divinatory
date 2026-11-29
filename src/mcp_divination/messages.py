"""The sentence for every error and refusal code.

Kept apart from the code that raises, so that the layers below the command line
carry facts and never compose prose; ``tests/test_messages.py`` checks that
every code raised has a sentence here.
"""

from __future__ import annotations

from .errors import DivinationError, Refusal

MESSAGES: dict[str, str] = {
    "config-not-json": "{path} is not valid JSON ({reason}), so it was left alone",
    "config-not-an-object": "{path} does not hold a JSON object, so it was left alone",
    "config-not-toml": "{path} is not valid TOML ({reason}), so it was left alone",
    "config-field-not-an-object": "{field!r} in {path} is not an object, so it was left alone",
    "config-field-not-a-table": "{field!r} in {path} is not a table, so it was left alone",
    "config-server-not-an-object": (
        "the {server!r} server in {path} is not an object, so it was left alone"
    ),
    "config-server-not-a-table": (
        "the {server!r} server in {path} is not a table, so it was left alone"
    ),
    "entry-unknown-field": (
        "the server entry in {path} has a field {field!r} that mcp-divination did not write"
    ),
    "entry-unknown-argument": (
        "the server entry in {path} has an argument {argument!r} that mcp-divination did not write"
    ),
    "entry-args-unreadable": "the server entry in {path} has 'args' that is not a list of strings",
    "codex-table-extra-key": (
        "the {server!r} table in {path} holds {key!r}, which mcp-divination did not write"
    ),
}


def render(problem: DivinationError | Refusal) -> str:
    """The sentence for ``problem``, with its details filled in."""
    return MESSAGES[problem.code].format(**problem.details)


__all__ = ["MESSAGES", "render"]
