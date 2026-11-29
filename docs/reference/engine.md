<a id="module-mcp_divination.engine"></a>

<a id="mcp-divination-engine"></a>

# mcp_divination.engine

The entropy engine: secure and seeded sources, and the draws made from them.

Two sources:

* **Secure**: [`secure_seed()`](#mcp_divination.engine.secure_seed) and [`secure_source()`](#mcp_divination.engine.secure_source), from the operating
  system. Never seeded, never repeatable.
* **Seeded**: [`seeded_source()`](#mcp_divination.engine.seeded_source) gives a fresh generator for one *position*
  of one stream, derived from `(seed, purpose, offset)`. Any position costs
  the same and needs nothing from earlier calls, so a stream can be continued
  across separate requests without keeping state anywhere.

Repeatability across Python versions: CPython guarantees only that a generator
seeded from `str` or `bytes` (seed version 2) produces the same
`getrandbits` output. `randrange`, `choice`, `shuffle` and `sample`
have changed between versions, so every draw here is built on `getrandbits`
alone: our own rejection sampling, Fisher-Yates shuffle, weighted choice and
float. The output of all of it for a given seed is the [`ALGORITHM`](#mcp_divination.engine.ALGORITHM)
contract, pinned by known-output tests; changing any of it, including
[`SHUFFLE_LIMIT`](#mcp_divination.engine.SHUFFLE_LIMIT) or [`FEISTEL_ROUNDS`](#mcp_divination.engine.FEISTEL_ROUNDS), means a new version.

Every draw function takes a [`random.Random`](https://docs.python.org/3/library/random.html#random.Random), and
[`random.SystemRandom`](https://docs.python.org/3/library/random.html#random.SystemRandom) is one, so the secure source uses the same code.

<a id="mcp_divination.engine.ALGORITHM"></a>

### mcp_divination.engine.ALGORITHM *= 'v1'*

The version of every seeded result. Reported with results so that a later
change to any draw is deliberate and visible rather than silent.

<a id="mcp_divination.engine.FEISTEL_ROUNDS"></a>

### mcp_divination.engine.FEISTEL_ROUNDS *= 8*

Rounds of the keyed permutation. Four already make a Feistel network with a
pseudo-random round function a pseudo-random permutation; eight is margin.

<a id="mcp_divination.engine.MAX_KEYED_DECK"></a>

### mcp_divination.engine.MAX_KEYED_DECK *= 13407807929942597099574024998205846127479365820592393377723561443721764030073546976801874298166903427690031858186486050853753882811946569946433649006084096*

The largest deck a seeded deal can deal. The keyed permutation's round
function is one SHA-256 digest, so each half of its width can be at most 256
bits; a wider deck would be mixed only in part, or not at all.

<a id="mcp_divination.engine.SHUFFLE_LIMIT"></a>

### mcp_divination.engine.SHUFFLE_LIMIT *= 1000*

Decks of at most this many items are dealt from a full Fisher-Yates shuffle;
larger ones from a keyed permutation, which costs the same at any position.

<a id="mcp_divination.engine.KeyedPermutation"></a>

### *class* mcp_divination.engine.KeyedPermutation(seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), size: [int](https://docs.python.org/3/builtins/functions.html#int), \*, pass_index: [int](https://docs.python.org/3/builtins/functions.html#int) = 0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A permutation of `range(size)`, keyed by a seed, evaluated one position at a time.

A balanced Feistel network over the smallest even bit width that covers
`size`, with SHA-256 as the round function, made a permutation of
`range(size)` itself by cycle-walking: re-encrypting any value that falls
outside it. The width is at most twice what `size` needs, so the walk
takes fewer than four steps on average.

<a id="mcp_divination.engine.below"></a>

### mcp_divination.engine.below(rng: [Random](https://docs.python.org/3/library/random.html#random.Random), n: [int](https://docs.python.org/3/builtins/functions.html#int)) → [int](https://docs.python.org/3/builtins/functions.html#int)

A uniform integer in `[0, n)`, by rejection sampling on `getrandbits`.

Draws `bit_length(n - 1)` bits and retries any value `>= n`, so fewer
than two draws are needed on average.

<a id="mcp_divination.engine.check_weights"></a>

### mcp_divination.engine.check_weights(weights: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[int](https://docs.python.org/3/builtins/functions.html#int)]) → [int](https://docs.python.org/3/builtins/functions.html#int)

The total of `weights`, once they are known to be fit to choose by.

<a id="mcp_divination.engine.choice"></a>

### mcp_divination.engine.choice(rng: [Random](https://docs.python.org/3/library/random.html#random.Random), items: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)) → T

A uniformly chosen element of `items`.

<a id="mcp_divination.engine.deal"></a>

### mcp_divination.engine.deal(seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), size: [int](https://docs.python.org/3/builtins/functions.html#int), offset: [int](https://docs.python.org/3/builtins/functions.html#int), count: [int](https://docs.python.org/3/builtins/functions.html#int)) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[int](https://docs.python.org/3/builtins/functions.html#int)]

Positions `offset` to `offset + count - 1` of the deck of `size` for `seed`.

The deck is a permutation of `range(size)`: indices into whatever the
caller's items are, so the same items must be passed on every call. Each
seed gives one pass through the deck; dealing past the end is an error and
the caller takes a new seed.

Up to [`SHUFFLE_LIMIT`](#mcp_divination.engine.SHUFFLE_LIMIT) items the permutation is a full shuffle,
rebuilt identically on each call; above it, a [`KeyedPermutation`](#mcp_divination.engine.KeyedPermutation).

<a id="mcp_divination.engine.integer"></a>

### mcp_divination.engine.integer(rng: [Random](https://docs.python.org/3/library/random.html#random.Random), low: [int](https://docs.python.org/3/builtins/functions.html#int), high: [int](https://docs.python.org/3/builtins/functions.html#int)) → [int](https://docs.python.org/3/builtins/functions.html#int)

A uniform integer in `[low, high]`, both ends included.

<a id="mcp_divination.engine.random_stream"></a>

### mcp_divination.engine.random_stream(seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), offset: [int](https://docs.python.org/3/builtins/functions.html#int), count: [int](https://docs.python.org/3/builtins/functions.html#int), draw: [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[Random](https://docs.python.org/3/library/random.html#random.Random)], T]) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[T]

Positions `offset` to `offset + count - 1` of the random stream of `seed`.

With replacement: each position is `draw` applied to its own generator,
so a value depends only on the seed and its position, never on what was
drawn before it or on how the stream was split between calls.

<a id="mcp_divination.engine.secure_deal"></a>

### mcp_divination.engine.secure_deal(size: [int](https://docs.python.org/3/builtins/functions.html#int), count: [int](https://docs.python.org/3/builtins/functions.html#int)) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[int](https://docs.python.org/3/builtins/functions.html#int)]

`count` distinct indices from `range(size)`, in a secure random order.

A partial Fisher-Yates over a sparse table of the swapped positions, so it
costs `O(count)` however large the deck.

<a id="mcp_divination.engine.secure_seed"></a>

### mcp_divination.engine.secure_seed() → [str](https://docs.python.org/3/builtins/stdtypes.html#str)

A new 128-bit seed from the secure source, as 32 hex digits.

A string rather than a number because JSON numbers above 2\*\*53 lose
precision in some clients.

<a id="mcp_divination.engine.secure_source"></a>

### mcp_divination.engine.secure_source() → [Random](https://docs.python.org/3/library/random.html#random.Random)

A generator drawing from the operating system's secure source.

<a id="mcp_divination.engine.seeded_source"></a>

### mcp_divination.engine.seeded_source(seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), purpose: [str](https://docs.python.org/3/builtins/stdtypes.html#str), offset: [int](https://docs.python.org/3/builtins/functions.html#int)) → [Random](https://docs.python.org/3/library/random.html#random.Random)

A fresh generator for position `offset` of the `purpose` stream of `seed`.

Seeded with `bytes`, which takes seed version 2 (SHA-512 of the value),
the form CPython keeps stable across versions.

<a id="mcp_divination.engine.shuffle"></a>

### mcp_divination.engine.shuffle(rng: [Random](https://docs.python.org/3/library/random.html#random.Random), items: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[T]

A shuffled copy of `items`: Fisher-Yates, from the last position down.

<a id="mcp_divination.engine.unit_float"></a>

### mcp_divination.engine.unit_float(rng: [Random](https://docs.python.org/3/library/random.html#random.Random)) → [float](https://docs.python.org/3/builtins/functions.html#float)

A uniform float in `[0, 1)` with 53 random bits, every one representable.

<a id="mcp_divination.engine.weighted_chooser"></a>

### mcp_divination.engine.weighted_chooser(weights: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[int](https://docs.python.org/3/builtins/functions.html#int)]) → [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[Random](https://docs.python.org/3/library/random.html#random.Random)], [int](https://docs.python.org/3/builtins/functions.html#int)]

[`weighted_index()`](#mcp_divination.engine.weighted_index) for `weights`, checked once and drawn many times.

The chosen index is the first whose running total of weights exceeds a
uniform target below the whole total.

<a id="mcp_divination.engine.weighted_index"></a>

### mcp_divination.engine.weighted_index(rng: [Random](https://docs.python.org/3/library/random.html#random.Random), weights: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[int](https://docs.python.org/3/builtins/functions.html#int)]) → [int](https://docs.python.org/3/builtins/functions.html#int)

An index into `weights`, chosen with probability proportional to its weight.

Integer weights only, so that the choice is exact and does not drift with
floating-point rounding. A zero weight is allowed and never chosen.
