<a id="module-mcp_divination.messages"></a>

<a id="mcp-divination-messages"></a>

# mcp_divination.messages

The sentence for every error and refusal code.

Kept apart from the code that raises, so that the layers below the command line
carry facts and never compose prose; `tests/test_messages.py` checks that
every code raised has a sentence here.

<a id="mcp_divination.messages.render"></a>

### mcp_divination.messages.render(problem: [DivinationError](errors.md#mcp_divination.errors.DivinationError) | [Refusal](errors.md#mcp_divination.errors.Refusal)) → [str](https://docs.python.org/3/builtins/stdtypes.html#str)

The sentence for `problem`, with its details filled in.
