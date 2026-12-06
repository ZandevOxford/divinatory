<a id="module-divinatory.draws"></a>

<a id="divinatory-draws"></a>

# divinatory.draws

The requests the tools answer, checked and drawn, with JSON-ready results.

Between the MCP server and [`divinatory.engine`](engine.md#module-divinatory.engine), with no MCP in it, so
that what a tool does can be tested without a server. The server's job is only
to declare the arguments and render a `DivinationError` as a sentence.

A request names a *kind* of draw and the arguments that kind takes:

* `integer`: `low` and `high`, both included.
* `float`: nothing; a float in `[0, 1)`.
* `choice`: `items` or a built-in `deck`, and optionally integer
  `weights`, one per item.
* `dice`: `dice`, notation such as `3d6+10` ([`divinatory.dice`](dice.md#module-divinatory.dice)).
  Each value is one roll: every die, each term's subtotal and the total; the
  result also gives `total`, the sum of every roll's total. A roll is one
  position of the stream, however many dice it throws.
* `deal`: a deck, either `items`, the integers `low` to `high` or a
  built-in `deck`, dealt without repeats. Seeded deals are their own tool, so
  this kind is only for the secure source.

A built-in deck ([`divinatory.decks`](decks.md#module-divinatory.decks)) gives each value as an object: the
item's fields and any attributes drawn with it, such as a tarot card's
orientation. In a seeded result an attribute comes from a stream of its own at
the item's position, so it repeats with the seed, continues across calls like
the items, and never changes which items are drawn.

With `interpret`, each value from a built-in deck, and each hexagram or
figure of a cast, also carries an `interpretation`: every source's text for
it ([`divinatory.interpretations`](interpretations.md#module-divinatory.interpretations)), keyed by source. The result then names
the `sources`, crediting each book and saying what its fields hold. Asking
for one where no source has anything to say, for a caller's own items, dice or
runes, is refused rather than answered with nothing.

An argument that does not belong to the kind is refused rather than ignored: a
caller who sent one meant something by it, and silently dropping it would
answer a different question from the one asked.

Integers in JSON lose precision above 2\*\*53 in some clients, so a bound or an
offset may be given as a string of decimal digits, and one given as a JSON
integer beyond 2\*\*53 - 1 is refused: it may already have been rounded on the
way, and nothing here could tell. When a range reaches
beyond that a result gives *every* value in it as a string, along with a
deck's size, remaining count and offsets: the type of a result depends on the
request, never on the luck of the draw. Bounds are limited to
[`BOUND_LIMIT`](#divinatory.draws.BOUND_LIMIT), which keeps every value writable as a string.

<a id="divinatory.draws.BOUND_LIMIT"></a>

### divinatory.draws.BOUND_LIMIT *= 179769313486231590772930519078902473361797697894230657273430081157732675805500963132708477322407536021120113879871393357658789768814416622492847430639474124377767893424865485276302219601246094119453082952085005768838150682342462881473913110540827237163350510684586298239947245938479716304835356329624224137216*

The largest magnitude of a bound. Far beyond any real use, and well inside
the digits Python will convert to and from a string.

<a id="divinatory.draws.MAX_CASTS"></a>

### divinatory.draws.MAX_CASTS *= 20*

The most casts one call returns. A cast reports all its working, and a
geomantic chart is a few kilobytes of JSON.

<a id="divinatory.draws.MAX_COUNT"></a>

### divinatory.draws.MAX_COUNT *= 1000*

The most values one call returns: a result lands in a context window.

<a id="divinatory.draws.SAFE_INTEGER"></a>

### divinatory.draws.SAFE_INTEGER *= 9007199254740991*

The largest integer every JSON client reads exactly.

<a id="divinatory.draws.STREAM_KINDS"></a>

### divinatory.draws.STREAM_KINDS *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['integer', 'float', 'choice', 'dice', 'deal'], ...]* *= ('integer', 'float', 'choice', 'dice')*

The kinds a random stream draws; a seeded deal is the `deal` tool instead.

<a id="divinatory.draws.cast"></a>

### divinatory.draws.cast(seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), method: [str](https://docs.python.org/3/builtins/stdtypes.html#str), \*, offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) = 0, count: [int](https://docs.python.org/3/builtins/functions.html#int) = 1, interpret: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

Positions `offset` onwards of the `method` casts of `seed`.

Each position is one whole cast from its own generator, so a cast depends
only on the seed, the method and its position, like a value of a random
stream. The methods' streams are separate: one seed's third yarrow cast and
third coin cast share nothing.

With `interpret`, the primary hexagram carries each source's judgement and
its text for every changing line (and, when all six change in a hexagram
whose book has a text for that, the text on all the lines together); the
relating hexagram carries its judgement. In a geomantic chart every figure
carries its signification.

<a id="divinatory.draws.deal"></a>

### divinatory.draws.deal(seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), \*, offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) = 0, count: [int](https://docs.python.org/3/builtins/functions.html#int) = 1, items: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, low: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, high: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, deck: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, interpret: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

Positions `offset` onwards of the deck shuffled by `seed`, without repeats.

<a id="divinatory.draws.list_decks"></a>

### divinatory.draws.list_decks(deck: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

The built-in decks, or the one named by `deck` with all its items.

<a id="divinatory.draws.secure_random"></a>

### divinatory.draws.secure_random(kind: [Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['integer', 'float', 'choice', 'dice', 'deal'], \*, count: [int](https://docs.python.org/3/builtins/functions.html#int) = 1, low: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, high: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, items: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, weights: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[int](https://docs.python.org/3/builtins/functions.html#int)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, deck: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, dice: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, interpret: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

`count` one-off values of `kind` from the secure source.

<a id="divinatory.draws.secure_seed"></a>

### divinatory.draws.secure_seed() → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

A new seed for the seeded tools.

<a id="divinatory.draws.seeded_random"></a>

### divinatory.draws.seeded_random(seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), kind: [Literal](https://docs.python.org/3/library/typing.html#typing.Literal)['integer', 'float', 'choice', 'dice', 'deal'], \*, offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) = 0, count: [int](https://docs.python.org/3/builtins/functions.html#int) = 1, low: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, high: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, items: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, weights: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[int](https://docs.python.org/3/builtins/functions.html#int)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, deck: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, dice: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, interpret: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

Positions `offset` onwards of the random stream of `seed`, with replacement.
