<a id="module-divinatory.interpretations"></a>

<a id="divinatory-interpretations"></a>

# divinatory.interpretations

Traditional interpretations of built-in items, from public-domain books.

Each source is a JSON file in `data/interpretations`, holding one book's
text for one kind of item, keyed as the item is: a built-in deck's item ids,
the hexagram numbers of the I Ching as strings, or the geomantic figure ids.
Beside the text it records where the text came from (`source`: author,
title, publisher, year, pages, the scan it was read from, why it is free to
use, and how it was transcribed) and what each field of an entry holds
(`fields`). The texts are as printed, misprints included; a source's
`transcription` note says where anything was changed.

A source names what it `applies_to`: deck ids, `iching` or `geomancy`.
It need not cover every item; an item it leaves out gets `None`. Foli gives no
reading of the jokers, so his source carries a `note` for them instead, which
its `fields` and `transcription` mark as the package's words, not the book's.

A malformed file is a bug in the package rather than a request to refuse, so
loading raises [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError) and the suite loads every source.

<a id="divinatory.interpretations.SYSTEMS"></a>

### divinatory.interpretations.SYSTEMS *= ('iching', 'geomancy')*

What a source can apply to besides a built-in deck: the casting systems.

<a id="divinatory.interpretations.Source"></a>

### *class* divinatory.interpretations.Source(id: [str](https://docs.python.org/3/builtins/stdtypes.html#str), applies_to: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...], source: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], fields: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)], general: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None), items: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]])

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One book's interpretations of the items of one or more decks or systems.

<a id="divinatory.interpretations.Source.id"></a>

#### id *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.interpretations.Source.applies_to"></a>

#### applies_to *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), ...]*

<a id="divinatory.interpretations.Source.source"></a>

#### source *: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="divinatory.interpretations.Source.fields"></a>

#### fields *: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]*

<a id="divinatory.interpretations.Source.general"></a>

#### general *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="divinatory.interpretations.Source.items"></a>

#### items *: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]]*

<a id="divinatory.interpretations.Source.credit"></a>

#### credit() → [str](https://docs.python.org/3/builtins/stdtypes.html#str)

The book, as a reader would cite it.

<a id="divinatory.interpretations.Source.summary"></a>

#### summary() → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

What a result says about the source: its credit, provenance and fields.

<a id="divinatory.interpretations.Source.entry"></a>

#### entry(item: [str](https://docs.python.org/3/builtins/stdtypes.html#str)) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None)

The text for `item`, or `None` where the book gives none.

<a id="divinatory.interpretations.builtin"></a>

### divinatory.interpretations.builtin() → [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Source](#divinatory.interpretations.Source)]

Every source by id, in id order.

<a id="divinatory.interpretations.interpret"></a>

### divinatory.interpretations.interpret(of: [object](https://docs.python.org/3/builtins/functions.html#object), item: [object](https://docs.python.org/3/builtins/functions.html#object) = None) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

The sources for `of` and, given an `item`, each one's text for it.

<a id="divinatory.interpretations.require"></a>

### divinatory.interpretations.require(target: [str](https://docs.python.org/3/builtins/stdtypes.html#str)) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Source](#divinatory.interpretations.Source)]

The sources for `target`, or the refusal saying which things have some.

<a id="divinatory.interpretations.sources_for"></a>

### divinatory.interpretations.sources_for(target: [str](https://docs.python.org/3/builtins/stdtypes.html#str)) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Source](#divinatory.interpretations.Source)]

The sources that interpret `target`, a deck id or a casting system.

<a id="divinatory.interpretations.targets"></a>

### divinatory.interpretations.targets() → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]

Everything some source interprets, in name order.
