<a id="module-divinatory.dice"></a>

<a id="divinatory-dice"></a>

# divinatory.dice

Dice notation, such as `3d6+10`: read once, then rolled from any generator.

Notation is a sum of *terms*, each `NdM` (`N` dice of `M` sides, `N`
defaulting to 1) or a whole number, joined by `+` or `-`; the first may
carry a sign too. `d%` is a die of 100 sides, as in `3d%`. A term is
written without spaces inside it, but spaces may surround the signs, so
`2d6 + 1d8 - 1` reads, while `3 d6` and `1 0` do not. `D` is refused:
it is not standard.

Limits keep every total exact as a JSON number: at most [`MAX_DICE`](#divinatory.dice.MAX_DICE) dice
in one roll, and sides and numbers of at most [`MAX_SIDES`](#divinatory.dice.MAX_SIDES). Notation with
no dice at all is refused, since it would roll nothing.

A roll draws each die with [`divinatory.engine.integer()`](engine.md#divinatory.engine.integer) in the order the
terms are written, all from the one generator given, so `1d6` rolled at a
stream position gives what `integer` from 1 to 6 would there. That order is
part of the seeded contract.

<a id="divinatory.dice.MAX_DICE"></a>

### divinatory.dice.MAX_DICE *= 1000*

The most dice one roll may throw; each is listed in the result.

<a id="divinatory.dice.MAX_SIDES"></a>

### divinatory.dice.MAX_SIDES *= 1000000*

The most sides a die may have, and the largest number a term may be.

<a id="divinatory.dice.Dice"></a>

### *class* divinatory.dice.Dice(notation: [str](https://docs.python.org/3/builtins/stdtypes.html#str), terms: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Term](#divinatory.dice.Term), ...], modifier: [int](https://docs.python.org/3/builtins/functions.html#int))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Notation once read: its dice terms in order, and the sum of its numbers.

<a id="divinatory.dice.Dice.notation"></a>

#### notation *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.dice.Dice.terms"></a>

#### terms *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Term](#divinatory.dice.Term), ...]*

<a id="divinatory.dice.Dice.modifier"></a>

#### modifier *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="divinatory.dice.Dice.roll"></a>

#### roll(rng: [Random](https://docs.python.org/3/library/random.html#random.Random)) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

One roll: every die, each term's subtotal, the modifier and the total.

<a id="divinatory.dice.Term"></a>

### *class* divinatory.dice.Term(sign: [int](https://docs.python.org/3/builtins/functions.html#int), count: [int](https://docs.python.org/3/builtins/functions.html#int), sides: [int](https://docs.python.org/3/builtins/functions.html#int), percentile: [bool](https://docs.python.org/3/builtins/functions.html#bool))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

`count` dice of `sides` each, added (`sign` 1) or taken away (-1).

<a id="divinatory.dice.Term.sign"></a>

#### sign *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="divinatory.dice.Term.count"></a>

#### count *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="divinatory.dice.Term.sides"></a>

#### sides *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="divinatory.dice.Term.percentile"></a>

#### percentile *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="divinatory.dice.Term.text"></a>

#### *property* text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.dice.Term.roll"></a>

#### roll(rng: [Random](https://docs.python.org/3/library/random.html#random.Random)) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

<a id="divinatory.dice.parse"></a>

### divinatory.dice.parse(notation: [object](https://docs.python.org/3/builtins/functions.html#object)) → [Dice](#divinatory.dice.Dice)

Read `notation`, refusing anything that is not dice notation within the limits.
