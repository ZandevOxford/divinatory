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

How the dice of one roll are drawn: a seeded roll is one position of the
stream, and [`divinatory.engine.seeded_source()`](engine.md#divinatory.engine.seeded_source) gives that position a
generator of its own. The first die is the first draw from it, and each die
after takes the next draws from the same generator, so the dice of one roll
never use the stream's later positions. Rolling `5d6` at offset 3 therefore
leaves offsets 4 onwards exactly as they were, and its second die has nothing
to do with the first die at offset 4: the two come from generators seeded
from different hashes. Two things follow from sharing one generator:

* At one seed and offset, rolls share their opening dice: `2d6` is the first
  two dice of `3d6`, and dice of different sides are made from the same
  bits. Give each roll meant to be independent its own position or seed.
* How many draws a die uses varies, since
  [`divinatory.engine.below()`](engine.md#divinatory.engine.below) rejects some draws and retries, and a
  one-sided die uses none. Each die starts where the one before it stopped, so
  changing an earlier term changes every die after it.

The secure source has no positions: every die is a fresh draw from the
operating system.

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
