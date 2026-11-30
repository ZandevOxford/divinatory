<a id="module-divinatory.casting"></a>

<a id="divinatory-casting"></a>

# divinatory.casting

Casting procedures: I Ching by yarrow stalks or coins, and geomancy.

These are procedures rather than draws: each simulates what a diviner does
by hand, step by step, and reports every step along with the outcome, so a
reader can follow the working as well as the answer. A cast takes one
generator and draws from it in a fixed order, so the same generator state
always gives the same cast, working and all.

**I Ching.** Each method builds six lines, bottom first, each one of:

* 6, old yin: yin, changing to yang;
* 7, young yang;
* 8, young yin;
* 9, old yang: yang, changing to yin.

The lines make the *primary* hexagram. Flipping the changing lines gives the
*relating* hexagram, or none if no line changes. Hexagrams are numbered in the
King Wen sequence. Each is named in Chinese characters, with its pinyin, James
Legge's romanisation from *The Yî King* (1882; his italic letters in markdown
`*...*` and his black-letter Z as `ℨ`), and a literal English rendering of
this package's own. Trigrams have the characters, pinyin and English.

* **Yarrow stalks** follows Zhu Xi's procedure. Of 50 stalks, one is set aside
  and 49 used. Each line takes three *changes*, and each change:
  1. divides the stalks into a left and a right heap;
  2. hangs one stalk from the right heap between the fingers;
  3. counts each heap off by fours, keeping the remainder of each (1 to 4,
     where an exact count leaves 4);
  4. sets the hung stalk and both remainders aside.

  The stalks left after the third change number 24, 28, 32 or 36, and a
  quarter of that is the line. Each stalk falls into the left or the right heap
  independently with even odds, which is the even-handed central split a hand
  makes, and gives the classical odds of 1, 5, 7 and 3 in 16 for 6, 7, 8 and 9
  to within 2 parts in 100,000. A uniform choice of split point would not: it
  makes a 6 rarer by a sixth. A split leaving the left heap empty, or the right
  heap fewer than two stalks (one to hang and one to count), is made again.
* **Three coins**: heads count 3 and tails 2, and the three are summed. Exactly
  1, 3, 3 and 1 in 8 for 6, 7, 8 and 9.

**Geomancy.** Sixteen rows of marks are struck, each of `MARKS_LOW` to
[`MARKS_HIGH`](#divinatory.casting.MARKS_HIGH) marks, every count equally likely, so odd and even are even
odds. An odd row is one point and an even row two. Rows 1 to 4 are the First
Mother's head, neck, body and feet, rows 5 to 8 the Second's, and so on. Then
the rest of the shield chart follows by rule:

* each Daughter takes one rank of the Mothers: the First Daughter is the four
  Mothers' heads, the Second their necks, and so on;
* each Niece adds a pair of figures, row by row, an odd total being one point
  and an even total two: First Mothers 1 and 2, Second Mothers 3 and 4, Third
  Daughters 1 and 2, Fourth Daughters 3 and 4;
* the Right Witness adds Nieces 1 and 2, the Left Witness Nieces 3 and 4;
* the Judge adds the Witnesses, and the Reconciler adds the Judge and the
  First Mother.

The data, the hexagrams and the geomantic figures, are package files read
once. Their contents and every count and order here are part of the seeded
contract, pinned by known-output tests.

<a id="divinatory.casting.MARKS_HIGH"></a>

### divinatory.casting.MARKS_HIGH *= 25*

The range of marks struck in a geomantic row: sixteen counts, half of them odd.

<a id="divinatory.casting.METHODS"></a>

### divinatory.casting.METHODS *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[Random](https://docs.python.org/3/library/random.html#random.Random)], [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]]]* *= {'geomancy': <function \_geomancy>, 'iching-coins': <function \_iching.<locals>.cast>, 'iching-yarrow': <function \_iching.<locals>.cast>}*

Each casting method by name, as a cast from one generator.

<a id="divinatory.casting.SYSTEM"></a>

### divinatory.casting.SYSTEM *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)]* *= {'geomancy': 'geomancy', 'iching-coins': 'iching', 'iching-yarrow': 'iching'}*

The divination system each method casts in, as interpretations are keyed.

<a id="divinatory.casting.YARROW_STALKS"></a>

### divinatory.casting.YARROW_STALKS *= 49*

The stalks used: fifty, less the one set aside before the cast begins.

<a id="divinatory.casting.figures"></a>

### divinatory.casting.figures() → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]]

The sixteen geomantic figures, with their points head to feet.

<a id="divinatory.casting.hexagrams"></a>

### divinatory.casting.hexagrams() → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]]

All 64 hexagrams in King Wen order, with their lines bottom first.

<a id="divinatory.casting.method"></a>

### divinatory.casting.method(name: [object](https://docs.python.org/3/builtins/functions.html#object)) → [Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[Random](https://docs.python.org/3/library/random.html#random.Random)], [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]]

The casting method called `name`, or the refusal naming those there are.
