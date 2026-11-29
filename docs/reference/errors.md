<a id="module-mcp_divination.errors"></a>

<a id="mcp-divination-errors"></a>

# mcp_divination.errors

Failures and refusals that the command line renders as one sentence.

A failure *about the request* - a configuration file that will not parse, say -
is a [`DivinationError`](#mcp_divination.errors.DivinationError), and is an answer rather than a bug, so the
command line prints it as a line rather than a traceback. Anything else
reaching the top is a bug, and a traceback is the right output for one.

An error carries a `code` and the `details` its message needs, never prose:
the wording lives in [`mcp_divination.messages`](messages.md#module-mcp_divination.messages), so one table renders both
an error and a refusal recorded from one.

A [`Refusal`](#mcp_divination.errors.Refusal) is the same facts recorded instead of raised, for a command
that must report **every** reason it will not proceed rather than the first.

<a id="mcp_divination.errors.DivinationError"></a>

### *exception* mcp_divination.errors.DivinationError(code: [str](https://docs.python.org/3/builtins/stdtypes.html#str), \*\*details: [Any](https://docs.python.org/3/library/typing.html#typing.Any))

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

A failure a caller should be told about in a sentence.

<a id="mcp_divination.errors.Refusal"></a>

### *class* mcp_divination.errors.Refusal(code: [str](https://docs.python.org/3/builtins/stdtypes.html#str), \*, overridable: [bool](https://docs.python.org/3/builtins/functions.html#bool) = True, \*\*details: [Any](https://docs.python.org/3/library/typing.html#typing.Any))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One reason a command will not proceed, recorded rather than raised.

<a id="mcp_divination.errors.Refusal.code"></a>

#### code

<a id="mcp_divination.errors.Refusal.details"></a>

#### details *: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

<a id="mcp_divination.errors.Refusal.overridable"></a>

#### overridable

Whether `--force` can proceed past this one.

False for a file that does not parse: nothing can rewrite one key of a
file it cannot read. A refusal about *content* - something valid that
the command declines to destroy - is the caller's to override.

<a id="mcp_divination.errors.Refusal.of"></a>

#### *classmethod* of(error: [DivinationError](#mcp_divination.errors.DivinationError), \*, overridable: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Refusal](#mcp_divination.errors.Refusal)

Record `error` as a refusal instead of letting it propagate.
