<a id="module-divinatory.messages"></a>

<a id="divinatory-messages"></a>

# divinatory.messages

The sentence for every error and refusal code.

Kept apart from the code that raises, so that the layers below the command line
carry facts and never compose prose; `tests/test_messages.py` checks that
every code raised has a sentence here.

<a id="divinatory.messages.render"></a>

### divinatory.messages.render(problem: [DivinationError](errors.md#divinatory.errors.DivinationError) | [Refusal](errors.md#divinatory.errors.Refusal)) → [str](https://docs.python.org/3/builtins/stdtypes.html#str)

The sentence for `problem`, with its details filled in.
