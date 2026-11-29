"""Every error and refusal code in the package has a sentence."""

from __future__ import annotations

import re
from pathlib import Path

from mcp_divination.messages import MESSAGES

SRC = Path(__file__).resolve().parent.parent / "src" / "mcp_divination"

#: A code is the first argument of a DivinationError or Refusal.
CODE = re.compile(r"(?:DivinationError|Refusal)\(\s*\"([a-z-]+)\"")


def test_every_code_has_a_message():
    used = {code for path in SRC.glob("*.py") for code in CODE.findall(path.read_text())}
    assert used, "the pattern found no codes at all"
    assert used <= set(MESSAGES), sorted(used - set(MESSAGES))
