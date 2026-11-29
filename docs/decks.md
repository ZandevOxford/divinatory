# Decks and casting methods

The server has two kinds of built-in divination. *Decks* are things to draw from. *Casting
methods* are whole procedures that `cast` carries out step by step.

Instead of passing its own list of items, a caller can name one of these decks with the `deck`
argument:

* `deal` deals the deck without repeats. Each seed deals it once.
* `random`, with `kind` set to `choice`, draws from it with replacement, which is what dice
  and coins are for.
* `secure_random` does either from the secure source, with `kind` set to `choice` or `deal`.

`list_decks` describes the decks to a client, and lists any one deck's items in full.

- [What a draw returns](#what-a-draw-returns)
- [Tarot](#tarot-tarot)
- [Elder Futhark runes](#elder-futhark-runes-runes)
- [Playing cards](#playing-cards-cards-and-cards-jokers)
- [Dice](#dice-d4-d6-d8-d10-d12-d20)
- [Coin](#coin-coin)
- [Casting](#casting)
  - [I Ching by yarrow stalks](#i-ching-by-yarrow-stalks-iching-yarrow)
  - [I Ching by three coins](#i-ching-by-three-coins-iching-coins)
  - [The hexagrams](#the-hexagrams)
  - [Geomancy](#geomancy-geomancy)
  - [The geomantic figures](#the-geomantic-figures)

## What a draw returns

A value drawn from a deck is an object: the item's fields, followed by any *attributes* drawn
with it. Every value in one result has the same fields, even where a field is `null`, as a tarot
major arcanum's `suit` is:

```json
{"id": "major-16", "name": "The Tower", "arcana": "major", "number": 16,
 "suit": null, "rank": null, "orientation": "reversed"}
```

The `id` is stable and is the field to key on. The `name` is for reading.

**Attributes.** Tarot cards and runes have an `orientation`, either `upright` or `reversed`,
with even odds. It is drawn every time; a reading that does not use reversals can just ignore
it. It repeats like the items do:

* The same seed, offset and arguments always give the same orientations as well as the same
  cards.
* A deal split across several calls, each continuing from the last `next_offset`, gives the
  same cards and orientations as one call for all of them.
* The orientations are drawn separately from the cards, so they never change which cards a
  seed deals. Dealing `tarot` gives the same cards, in the same order, as dealing a list of 78
  items.

**Order is part of the contract.** A seeded deal shuffles positions in the deck, so the order
the items are listed in below is part of what a seed gives. It will not change within an
algorithm version (`v1`, which every seeded result reports).

## Tarot (`tarot`)

The 78 cards of the Rider–Waite–Smith tarot, under the names in A. E. Waite's *Pictorial Key to
the Tarot*. Every card has an `orientation`.

| Field | Major arcana | Minor arcana |
| --- | --- | --- |
| `arcana` | `"major"` | `"minor"` |
| `number` | 0 to 21 | 1 (Ace) to 10, then Page 11, Knight 12, Queen 13, King 14 |
| `suit` | `null` | `"wands"`, `"cups"`, `"swords"` or `"pentacles"` |
| `rank` | `null` | `"ace"`, `"2"` to `"10"`, `"page"`, `"knight"`, `"queen"`, `"king"` |

### Major arcana

The deck starts with these, numbered as Waite numbered them: Strength is 8 and Justice is 11,
where older Marseille-pattern decks swap the two. The id is `major-` followed by the number.

| Number | Name | Id |
| ---: | --- | --- |
| 0 | The Fool | `major-0` |
| 1 | The Magician | `major-1` |
| 2 | The High Priestess | `major-2` |
| 3 | The Empress | `major-3` |
| 4 | The Emperor | `major-4` |
| 5 | The Hierophant | `major-5` |
| 6 | The Lovers | `major-6` |
| 7 | The Chariot | `major-7` |
| 8 | Strength | `major-8` |
| 9 | The Hermit | `major-9` |
| 10 | Wheel of Fortune | `major-10` |
| 11 | Justice | `major-11` |
| 12 | The Hanged Man | `major-12` |
| 13 | Death | `major-13` |
| 14 | Temperance | `major-14` |
| 15 | The Devil | `major-15` |
| 16 | The Tower | `major-16` |
| 17 | The Star | `major-17` |
| 18 | The Moon | `major-18` |
| 19 | The Sun | `major-19` |
| 20 | Judgement | `major-20` |
| 21 | The World | `major-21` |

### Minor arcana

Next come the four suits, in the order Wands, Cups, Swords, Pentacles. Each runs from Ace to
King. A card's name is its rank, then "of", then its suit: *Ace of Wands*, *Two of Cups*, *Page
of Swords*. Its id is the suit and the rank joined by a hyphen:

| Rank | Wands | Cups | Swords | Pentacles |
| --- | --- | --- | --- | --- |
| Ace | `wands-ace` | `cups-ace` | `swords-ace` | `pentacles-ace` |
| Two to Ten | `wands-2` … `wands-10` | `cups-2` … `cups-10` | `swords-2` … `swords-10` | `pentacles-2` … `pentacles-10` |
| Page | `wands-page` | `cups-page` | `swords-page` | `pentacles-page` |
| Knight | `wands-knight` | `cups-knight` | `swords-knight` | `pentacles-knight` |
| Queen | `wands-queen` | `cups-queen` | `swords-queen` | `pentacles-queen` |
| King | `wands-king` | `cups-king` | `swords-king` | `pentacles-king` |

## Elder Futhark runes (`runes`)

The 24 runes of the Elder Futhark, in futhark order and in their three *aettir* (families of
eight). Each aett is named for its first rune's traditional association. Runic names vary from
source to source; these are the reconstructed Proto-Germanic forms, as widely used. Fields:
`glyph` (the Unicode rune), `aett` (`"Freyr"`, `"Heimdall"` or `"Tyr"`), and `orientation`.

**Nine runes never come out reversed.** These look the same turned over, so drawing one
inverted (*merkstave*) means nothing, and their `orientation` is always `null`. Every other rune
is `upright` or `reversed`.

| Aett | Glyph | Name | Id | Can reverse |
| --- | :---: | --- | --- | :---: |
| Freyr | ᚠ | Fehu | `fehu` | yes |
| Freyr | ᚢ | Uruz | `uruz` | yes |
| Freyr | ᚦ | Thurisaz | `thurisaz` | yes |
| Freyr | ᚨ | Ansuz | `ansuz` | yes |
| Freyr | ᚱ | Raidho | `raidho` | yes |
| Freyr | ᚲ | Kenaz | `kenaz` | yes |
| Freyr | ᚷ | Gebo | `gebo` | no |
| Freyr | ᚹ | Wunjo | `wunjo` | yes |
| Heimdall | ᚺ | Hagalaz | `hagalaz` | no |
| Heimdall | ᚾ | Naudiz | `naudiz` | no |
| Heimdall | ᛁ | Isa | `isa` | no |
| Heimdall | ᛃ | Jera | `jera` | no |
| Heimdall | ᛇ | Eihwaz | `eihwaz` | no |
| Heimdall | ᛈ | Perthro | `perthro` | yes |
| Heimdall | ᛉ | Algiz | `algiz` | yes |
| Heimdall | ᛊ | Sowilo | `sowilo` | no |
| Tyr | ᛏ | Tiwaz | `tiwaz` | yes |
| Tyr | ᛒ | Berkano | `berkano` | yes |
| Tyr | ᛖ | Ehwaz | `ehwaz` | yes |
| Tyr | ᛗ | Mannaz | `mannaz` | yes |
| Tyr | ᛚ | Laguz | `laguz` | yes |
| Tyr | ᛜ | Ingwaz | `ingwaz` | no |
| Tyr | ᛞ | Dagaz | `dagaz` | no |
| Tyr | ᛟ | Othala | `othala` | yes |

Rune readers don't all agree on which runes can be read merkstave. The rule here is simply the
shape: a rune that looks the same rotated a half turn has no orientation.

## Playing cards (`cards` and `cards-jokers`)

`cards` is the standard 52-card deck. `cards-jokers` is the same 52 cards in the same order,
followed by two jokers, 54 cards in all. Playing cards have no orientation.

The suits run Clubs, Diamonds, Hearts, Spades. Each suit runs from Ace to King. A card's name is
its rank, then "of", then its suit (*Ace of Clubs*, *Seven of Hearts*, *Queen of Spades*). Its
id is the suit and the rank joined by a hyphen, as in `clubs-ace`, `hearts-7` and
`spades-queen`. Fields:

| Field | Values |
| --- | --- |
| `suit` | `"clubs"`, `"diamonds"`, `"hearts"`, `"spades"`; `null` for a joker |
| `rank` | `"ace"`, `"2"` to `"10"`, `"jack"`, `"queen"`, `"king"`; `"joker"` for a joker |
| `value` | Ace 1, 2 to 10, Jack 11, Queen 12, King 13; `null` for a joker |

The two jokers, at the end of `cards-jokers`:

| Name | Id |
| --- | --- |
| Red Joker | `joker-red` |
| Black Joker | `joker-black` |

## Dice (`d4`, `d6`, `d8`, `d10`, `d12`, `d20`)

A die with faces 1 up to the number of sides: `d10` gives 1 to 10, not 0 to 9. Each face has
`id` and `name` set to the number as a string, and `value` set to it as an integer. Roll dice
with `random`; `count` rolls that many at once.

`random(seed, kind="choice", deck="d6")` rolls exactly as `random(seed, kind="integer", low=1,
high=6)` would, giving the same numbers as objects. Dealing a die gives each face once, which
is occasionally what is wanted.

## Coin (`coin`)

Two faces: *Heads* (`heads`) and *Tails* (`tails`), in that order. Toss it with `random`.

## Casting

`cast(seed, method, offset, count)` carries out a whole divination. It reports the outcome
together with every step that produced it, so the working can be followed or checked by hand.
Casts are seeded like `random`:

* The same seed, method and offset always give the same cast, working and all.
* Each cast is one position in its method's stream, and `next_offset` continues the stream.
* Each method has its own stream: a seed's yarrow casts and coin casts are unrelated.

One call makes at most 20 casts, since each one carries its full working.

### I Ching by yarrow stalks (`iching-yarrow`)

This is the older of the two methods, in the form Zhu Xi set out. Fifty stalks are taken and one is set aside,
so 49 are used. Each line takes three *changes*. In each change:

1. The stalks are divided into a left heap and a right heap.
2. One stalk is taken from the right heap and hung between the fingers.
3. Each heap is counted off by fours, keeping what is left over. That is 1 to 4 stalks, since
   a heap that counts out exactly leaves 4.
4. The hung stalk and both remainders are set aside.

The first change sets aside 5 or 9 stalks, and each later change 4 or 8. After three changes
24, 28, 32 or 36 stalks remain, and a quarter of that is the line: 6, 7, 8 or 9.

Every stalk falls into the left or the right heap independently, with even odds, which is the
natural central split a hand makes. That split gives the classical odds of a line, to within 2
parts in 100,000:

| Line | Meaning | Odds |
| :---: | --- | :---: |
| 6 | old yin, changing to yang | 1 in 16 |
| 7 | young yang | 5 in 16 |
| 8 | young yin | 7 in 16 |
| 9 | old yang, changing to yin | 3 in 16 |

If the split point were chosen uniformly instead, the odds would drift away from the classical
ones; a 6, for example, would come up about a sixth less often. A split that leaves the left heap
empty, or the right heap with fewer than two stalks (one to hang and one to count), is made
again.

Each of the six lines, listed bottom first, reports:

| Field | Meaning |
| --- | --- |
| `position` | 1 (bottom) to 6 (top) |
| `value` | 6, 7, 8 or 9 |
| `yang` | `true` for 7 and 9 |
| `changing` | `true` for 6 and 9 |
| `changes` | the three changes. Each gives the `stalks` it started with, the `left` and `right` heaps, the `left_remainder` and `right_remainder`, and the stalks `set_aside` |
| `remaining` | the stalks left after the third change: four times the value |

The cast as a whole reports its `lines`, the positions of the `changing` lines, the `primary`
hexagram, and the `relating` hexagram, which is the primary with every changing line flipped.
`relating` is `null` when no line changes. Each hexagram gives its King Wen `number`, `name`,
`pinyin` and `glyph`, plus its `lower` and `upper` trigrams.

### I Ching by three coins (`iching-coins`)

This is the quicker method that came later. Three coins are tossed for each line. Heads count 3
and tails 2, and the three are added together, so a line comes out 6, 7, 8 or 9 with odds of
exactly 1, 3, 3 and 1 in 8. Coin odds differ from yarrow odds: coins give an old line, 6 or 9,
one time in four, as often for yin as for yang. Yarrow also gives an old line one time in four,
but makes old yang three times as likely as old yin.

Some traditions count the faces the other way round. Here heads is 3, the yang value. Each line
reports its three `coins` (`"heads"` or `"tails"`) in place of `changes` and `remaining`.
Everything else is as for yarrow.

### The hexagrams

The 64 hexagrams in King Wen order. The names are Richard Wilhelm's, in Cary F. Baynes's English
translation, shortened to their main title where Wilhelm gives alternatives. The pinyin
romanisation is standard, and some names share a romanisation, such as 15 Qian and 1 Qian, or
47 Kun and 2 Kun. The trigrams are Heaven (Qian ☰), Lake (Dui ☱), Fire (Li ☲), Thunder (Zhen
☳), Wind (Xun ☴), Water (Kan ☵), Mountain (Gen ☶) and Earth (Kun ☷). Each trigram's lines are
given bottom first, as a hexagram's are.

| No. | Glyph | Pinyin | Name | Lower | Upper |
| ---: | :---: | --- | --- | --- | --- |
| 1 | ䷀ | Qian | The Creative | Heaven | Heaven |
| 2 | ䷁ | Kun | The Receptive | Earth | Earth |
| 3 | ䷂ | Zhun | Difficulty at the Beginning | Thunder | Water |
| 4 | ䷃ | Meng | Youthful Folly | Water | Mountain |
| 5 | ䷄ | Xu | Waiting | Heaven | Water |
| 6 | ䷅ | Song | Conflict | Water | Heaven |
| 7 | ䷆ | Shi | The Army | Water | Earth |
| 8 | ䷇ | Bi | Holding Together | Earth | Water |
| 9 | ䷈ | Xiao Chu | The Taming Power of the Small | Heaven | Wind |
| 10 | ䷉ | Lü | Treading | Lake | Heaven |
| 11 | ䷊ | Tai | Peace | Heaven | Earth |
| 12 | ䷋ | Pi | Standstill | Earth | Heaven |
| 13 | ䷌ | Tong Ren | Fellowship with Men | Fire | Heaven |
| 14 | ䷍ | Da You | Possession in Great Measure | Heaven | Fire |
| 15 | ䷎ | Qian | Modesty | Mountain | Earth |
| 16 | ䷏ | Yu | Enthusiasm | Earth | Thunder |
| 17 | ䷐ | Sui | Following | Thunder | Lake |
| 18 | ䷑ | Gu | Work on What Has Been Spoiled | Wind | Mountain |
| 19 | ䷒ | Lin | Approach | Lake | Earth |
| 20 | ䷓ | Guan | Contemplation | Earth | Wind |
| 21 | ䷔ | Shi He | Biting Through | Thunder | Fire |
| 22 | ䷕ | Bi | Grace | Fire | Mountain |
| 23 | ䷖ | Bo | Splitting Apart | Earth | Mountain |
| 24 | ䷗ | Fu | Return | Thunder | Earth |
| 25 | ䷘ | Wu Wang | Innocence | Thunder | Heaven |
| 26 | ䷙ | Da Chu | The Taming Power of the Great | Heaven | Mountain |
| 27 | ䷚ | Yi | The Corners of the Mouth | Thunder | Mountain |
| 28 | ䷛ | Da Guo | Preponderance of the Great | Wind | Lake |
| 29 | ䷜ | Kan | The Abysmal | Water | Water |
| 30 | ䷝ | Li | The Clinging | Fire | Fire |
| 31 | ䷞ | Xian | Influence | Mountain | Lake |
| 32 | ䷟ | Heng | Duration | Wind | Thunder |
| 33 | ䷠ | Dun | Retreat | Mountain | Heaven |
| 34 | ䷡ | Da Zhuang | The Power of the Great | Heaven | Thunder |
| 35 | ䷢ | Jin | Progress | Earth | Fire |
| 36 | ䷣ | Ming Yi | Darkening of the Light | Fire | Earth |
| 37 | ䷤ | Jia Ren | The Family | Fire | Wind |
| 38 | ䷥ | Kui | Opposition | Lake | Fire |
| 39 | ䷦ | Jian | Obstruction | Mountain | Water |
| 40 | ䷧ | Xie | Deliverance | Water | Thunder |
| 41 | ䷨ | Sun | Decrease | Lake | Mountain |
| 42 | ䷩ | Yi | Increase | Thunder | Wind |
| 43 | ䷪ | Guai | Break-through | Heaven | Lake |
| 44 | ䷫ | Gou | Coming to Meet | Wind | Heaven |
| 45 | ䷬ | Cui | Gathering Together | Earth | Lake |
| 46 | ䷭ | Sheng | Pushing Upward | Wind | Earth |
| 47 | ䷮ | Kun | Oppression | Water | Lake |
| 48 | ䷯ | Jing | The Well | Wind | Water |
| 49 | ䷰ | Ge | Revolution | Fire | Lake |
| 50 | ䷱ | Ding | The Caldron | Wind | Fire |
| 51 | ䷲ | Zhen | The Arousing | Thunder | Thunder |
| 52 | ䷳ | Gen | Keeping Still | Mountain | Mountain |
| 53 | ䷴ | Jian | Development | Mountain | Wind |
| 54 | ䷵ | Gui Mei | The Marrying Maiden | Lake | Thunder |
| 55 | ䷶ | Feng | Abundance | Fire | Thunder |
| 56 | ䷷ | Lü | The Wanderer | Mountain | Fire |
| 57 | ䷸ | Xun | The Gentle | Wind | Wind |
| 58 | ䷹ | Dui | The Joyous | Lake | Lake |
| 59 | ䷺ | Huan | Dispersion | Water | Wind |
| 60 | ䷻ | Jie | Limitation | Lake | Water |
| 61 | ䷼ | Zhong Fu | Inner Truth | Lake | Wind |
| 62 | ䷽ | Xiao Guo | Preponderance of the Small | Mountain | Thunder |
| 63 | ䷾ | Ji Ji | After Completion | Fire | Water |
| 64 | ䷿ | Wei Ji | Before Completion | Water | Fire |

### Geomancy (`geomancy`)

Geomancy builds a *shield chart* of fifteen figures, plus a sixteenth, the Reconciler. Each
figure is four rows (head, neck, body and feet), and each row holds one point or two.

**The rows.** Sixteen rows of marks are struck without counting. Each row here has between 10
and 25 marks, every count equally likely, so odd and even are exactly even odds. An odd row
gives one point and an even row two. Each row is reported with its `row` number, its `marks`
and its `points`.

**The chart.** The rest follows by rule:

* **The four Mothers** come from the rows themselves. Rows 1 to 4 are the First Mother's head,
  neck, body and feet, rows 5 to 8 the Second Mother's, and so on.
* **The four Daughters** read across the Mothers. The First Daughter is the four Mothers' heads
  in order, the Second their necks, the Third their bodies and the Fourth their feet.
* **The four Nieces** each *add* two figures, row by row. An odd total gives one point and an
  even total two. The First Niece adds Mothers 1 and 2, the Second Mothers 3 and 4, the Third
  Daughters 1 and 2, and the Fourth Daughters 3 and 4.
* **The Witnesses.** The Right Witness adds Nieces 1 and 2, and the Left Witness adds Nieces 3
  and 4.
* **The Judge** adds the two Witnesses. It always has an even number of points, so it is always
  one of eight figures: Via, Populus, Conjunctio, Carcer, Fortuna Major, Fortuna Minor,
  Acquisitio or Amissio.
* **The Reconciler** adds the Judge and the First Mother.

A cast reports `rows`, `mothers`, `daughters`, `nieces`, `right_witness`, `left_witness`,
`judge` and `reconciler`. Each figure gives its `id`, `name`, `english` name and `points`, from
head to feet.

### The geomantic figures

| Figure | English | Id | Head | Neck | Body | Feet |
| --- | --- | --- | :---: | :---: | :---: | :---: |
| Via | The Way | `via` | • | • | • | • |
| Populus | The People | `populus` | • • | • • | • • | • • |
| Conjunctio | Conjunction | `conjunctio` | • • | • | • | • • |
| Carcer | Prison | `carcer` | • | • • | • • | • |
| Fortuna Major | Greater Fortune | `fortuna-major` | • • | • • | • | • |
| Fortuna Minor | Lesser Fortune | `fortuna-minor` | • | • | • • | • • |
| Acquisitio | Gain | `acquisitio` | • • | • | • • | • |
| Amissio | Loss | `amissio` | • | • • | • | • • |
| Laetitia | Joy | `laetitia` | • | • • | • • | • • |
| Tristitia | Sorrow | `tristitia` | • • | • • | • • | • |
| Puella | The Girl | `puella` | • | • • | • | • |
| Puer | The Boy | `puer` | • | • | • • | • |
| Albus | White | `albus` | • • | • • | • | • • |
| Rubeus | Red | `rubeus` | • • | • | • • | • • |
| Caput Draconis | Head of the Dragon | `caput-draconis` | • • | • | • | • |
| Cauda Draconis | Tail of the Dragon | `cauda-draconis` | • | • | • | • • |
