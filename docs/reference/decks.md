<a id="module-divinatory.decks"></a>

<a id="divinatory-decks"></a>

# divinatory.decks

The built-in decks: data files in the package, loaded and checked once.

Each deck is a JSON file in `data/decks`: an `id`, a `name`, a
`description`, its `items` and optionally `attributes`. An item is an
object with at least a unique `id` and a `name`; a draw returns it with its
fields as given, so the order of `items` is part of the seeded contract: a
deal of a deck is a permutation of item positions, as for a caller's own list.

An *attribute* is something drawn alongside each item, such as a tarot card's
orientation. It has `values` and integer `weights`, and may list item ids
in `except` that it does not apply to, whose value is then `null`: a rune
that looks the same turned over cannot come out reversed. Each attribute is
drawn from a generator of its own, given by the caller per position, so adding
or reading one never moves the items drawn.

A malformed file is a bug in the package rather than a request to refuse, so
loading raises [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError) and the suite loads every deck.

<a id="divinatory.decks.Attribute"></a>

### *class* divinatory.decks.Attribute(name: [str](https://docs.python.org/3/builtins/stdtypes.html#str), values: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...], weights: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[int](https://docs.python.org/3/builtins/functions.html#int), ...], excluded: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)])

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A value drawn with each item: `values` chosen by `weights`.

<a id="divinatory.decks.Attribute.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.decks.Attribute.values"></a>

#### values *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

<a id="divinatory.decks.Attribute.weights"></a>

#### weights *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[int](https://docs.python.org/3/builtins/functions.html#int), ...]*

<a id="divinatory.decks.Attribute.excluded"></a>

#### excluded *: [frozenset](https://docs.python.org/3/builtins/stdtypes.html#frozenset)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="divinatory.decks.Attribute.draw"></a>

#### draw(rng: [Random](https://docs.python.org/3/library/random.html#random.Random)) → [str](https://docs.python.org/3/builtins/stdtypes.html#str)

<a id="divinatory.decks.Attribute.summary"></a>

#### summary() → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

<a id="divinatory.decks.Deck"></a>

### *class* divinatory.decks.Deck(id: [str](https://docs.python.org/3/builtins/stdtypes.html#str), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str), description: [str](https://docs.python.org/3/builtins/stdtypes.html#str), items: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], ...], attributes: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Attribute](#divinatory.decks.Attribute), ...])

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A built-in deck: its items in order, and the attributes drawn with each.

<a id="divinatory.decks.Deck.id"></a>

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.decks.Deck.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.decks.Deck.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.decks.Deck.items"></a>

#### items *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], ...]*

<a id="divinatory.decks.Deck.attributes"></a>

#### attributes *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Attribute](#divinatory.decks.Attribute), ...]*

<a id="divinatory.decks.Deck.value"></a>

#### value(index: [int](https://docs.python.org/3/builtins/functions.html#int), source: [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[str](https://docs.python.org/3/builtins/stdtypes.html#str)], [Random](https://docs.python.org/3/library/random.html#random.Random)]) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

The item at `index` with its attributes, each drawn from `source(name)`.

`source` is called only for the attributes that apply, and each call
must give a generator of its own for this position.

<a id="divinatory.decks.Deck.summary"></a>

#### summary() → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

<a id="divinatory.decks.builtin"></a>

### divinatory.decks.builtin() → [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Deck](#divinatory.decks.Deck)]

Every built-in deck by id, in id order.

<a id="divinatory.decks.get"></a>

### divinatory.decks.get(name: [object](https://docs.python.org/3/builtins/functions.html#object)) → [Deck](#divinatory.decks.Deck)

The built-in deck called `name`, or the refusal naming those there are.
