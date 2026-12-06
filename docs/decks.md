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

### Rolling by notation

To roll several dice at once, or a die of any size, use `kind="dice"` with `random` or
`secure_random` and give the roll in dice notation as `dice`:

* `NdM` is `N` dice of `M` sides each. `N` can be left out for one die, so `d20` is `1d20`.
* `d%` is a die of 100 sides, so `3d%` is three of them.
* A whole number on its own is added as it is.
* Terms are joined by `+` or `-`, and the first may carry a sign too. Spaces may go around the
  signs but not inside a term: `2d6 + 1d8 - 1` reads, but `3 d6` does not.
* Use a lower-case `d`. `D` is not accepted.

A roll may throw at most 1000 dice, and sides and numbers may be at most 1,000,000.

Each value is one roll. It gives the `notation` written out without spaces, each dice term with
its `rolls` and `subtotal` (negative for a term taken away), the `modifier` (the numbers added
together) and the roll's `total`. The result also gives `total`, the sum of every roll, so
`count` rolls can be added up without the caller doing it.

A roll takes one position of the stream, however many dice it throws, so `next_offset`
moves on by `count`. Within a roll, the dice are thrown in the order they are written, so
`random(seed, kind="dice", dice="d6")` gives the same number as the `d6` deck at the same
position.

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
`relating` is `null` when no line changes. Each hexagram gives its King Wen `number`, its
`name`, `pinyin`, `legge` and `english` names (see [the hexagrams](#the-hexagrams)), its `glyph`,
and its `lower` and `upper` trigrams.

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

The 64 hexagrams in King Wen order. Each hexagram has four names:

- `name`, in traditional Chinese characters, as in the received text of the *Zhouyi*.
- `pinyin`, the standard modern romanisation. Some hexagrams share one, such as 1 Qian and
  15 Qian, or 2 Kun and 47 Kun.
- `legge`, as James Legge spelt it in the contents of *The Yî King* (Sacred Books of the East,
  vol. 16, Oxford, 1882), which is in the public domain. Legge marks some sounds with an italic
  letter, which the data writes between asterisks as markdown does, so that 51 *K*ăn and 52 Kăn
  stay apart. He writes another sound with a black-letter Z, given as ℨ.
- `english`, a literal rendering of the characters, written for this package rather than taken
  from any translation.

A hexagram made of one trigram doubled has that trigram's name. The trigrams are Heaven (乾
Qian ☰), Lake (兌 Dui ☱), Fire (離 Li ☲), Thunder (震 Zhen ☳), Wind (巽 Xun ☴), Water (坎 Kan
☵), Mountain (艮 Gen ☶) and Earth (坤 Kun ☷); each gives its `name`, `pinyin`, `english` and
`glyph`. Each trigram's lines are given bottom first, as a hexagram's are.

| No. | Glyph | Name | Pinyin | Legge | English | Lower | Upper |
| ---: | :---: | :---: | --- | --- | --- | --- | --- |
| 1 | ䷀ | 乾 | Qian | *Kh*ien | Heaven | Heaven | Heaven |
| 2 | ䷁ | 坤 | Kun | Khwăn | Earth | Earth | Earth |
| 3 | ䷂ | 屯 | Zhun | *K*un | Sprouting | Thunder | Water |
| 4 | ䷃ | 蒙 | Meng | Măng | Ignorance | Water | Mountain |
| 5 | ䷄ | 需 | Xu | Hsü | Waiting | Heaven | Water |
| 6 | ䷅ | 訟 | Song | Sung | Dispute | Water | Heaven |
| 7 | ䷆ | 師 | Shi | Sze | The Army | Water | Earth |
| 8 | ䷇ | 比 | Bi | Pî | Closeness | Earth | Water |
| 9 | ䷈ | 小畜 | Xiao Chu | Hsiâo *Kh*û | Small Restraint | Heaven | Wind |
| 10 | ䷉ | 履 | Lü | Lî | Stepping | Lake | Heaven |
| 11 | ䷊ | 泰 | Tai | Thâi | Flourishing | Heaven | Earth |
| 12 | ䷋ | 否 | Pi | Phî | Blockage | Earth | Heaven |
| 13 | ䷌ | 同人 | Tong Ren | Thung *Z*ăn | Like-minded People | Fire | Heaven |
| 14 | ䷍ | 大有 | Da You | Tâ Yû | Having Much | Heaven | Fire |
| 15 | ䷎ | 謙 | Qian | *Kh*ien | Humility | Mountain | Earth |
| 16 | ䷏ | 豫 | Yu | Yü | Delight | Earth | Thunder |
| 17 | ䷐ | 隨 | Sui | Sui | Following | Thunder | Lake |
| 18 | ䷑ | 蠱 | Gu | Kû | Decay | Wind | Mountain |
| 19 | ䷒ | 臨 | Lin | Lin | Approach | Lake | Earth |
| 20 | ䷓ | 觀 | Guan | Kwân | Watching | Earth | Wind |
| 21 | ䷔ | 噬嗑 | Shi He | Shih Ho | Biting Shut | Thunder | Fire |
| 22 | ䷕ | 賁 | Bi | Pî | Adornment | Fire | Mountain |
| 23 | ䷖ | 剝 | Bo | Po | Stripping Away | Earth | Mountain |
| 24 | ䷗ | 復 | Fu | Fû | Return | Thunder | Earth |
| 25 | ䷘ | 無妄 | Wu Wang | Wû Wang | Without Falsehood | Thunder | Heaven |
| 26 | ䷙ | 大畜 | Da Chu | Tâ *Kh*û | Great Restraint | Heaven | Mountain |
| 27 | ䷚ | 頤 | Yi | Î | The Jaws | Thunder | Mountain |
| 28 | ䷛ | 大過 | Da Guo | Tâ Kwo | Great Excess | Wind | Lake |
| 29 | ䷜ | 坎 | Kan | Khân | Water | Water | Water |
| 30 | ䷝ | 離 | Li | Lî | Fire | Fire | Fire |
| 31 | ䷞ | 咸 | Xian | Hsien | Sensing | Mountain | Lake |
| 32 | ䷟ | 恆 | Heng | Hăng | Constancy | Wind | Thunder |
| 33 | ䷠ | 遯 | Dun | Thun | Withdrawal | Mountain | Heaven |
| 34 | ䷡ | 大壯 | Da Zhuang | Tâ *K*wang | Great Vigour | Heaven | Thunder |
| 35 | ䷢ | 晉 | Jin | ℨin | Advance | Earth | Fire |
| 36 | ䷣ | 明夷 | Ming Yi | Ming Î | Light Injured | Fire | Earth |
| 37 | ䷤ | 家人 | Jia Ren | *K*iâ *Z*ăn | The Household | Fire | Wind |
| 38 | ䷥ | 睽 | Kui | Khwei | Estrangement | Lake | Fire |
| 39 | ䷦ | 蹇 | Jian | *K*ien | Halting | Mountain | Water |
| 40 | ䷧ | 解 | Xie | *K*ieh | Release | Water | Thunder |
| 41 | ䷨ | 損 | Sun | Sun | Diminishing | Lake | Mountain |
| 42 | ䷩ | 益 | Yi | Yî | Benefit | Thunder | Wind |
| 43 | ䷪ | 夬 | Guai | Kwâi | Resolution | Heaven | Lake |
| 44 | ䷫ | 姤 | Gou | Kâu | Encounter | Wind | Heaven |
| 45 | ䷬ | 萃 | Cui | ℨhui | Gathering | Earth | Lake |
| 46 | ䷭ | 升 | Sheng | Shăng | Rising | Wind | Earth |
| 47 | ䷮ | 困 | Kun | Khwăn | Confinement | Water | Lake |
| 48 | ䷯ | 井 | Jing | ℨing | The Well | Wind | Water |
| 49 | ䷰ | 革 | Ge | Ko | Shedding | Fire | Lake |
| 50 | ䷱ | 鼎 | Ding | Ting | The Cauldron | Wind | Fire |
| 51 | ䷲ | 震 | Zhen | *K*ăn | Thunder | Thunder | Thunder |
| 52 | ䷳ | 艮 | Gen | Kăn | Mountain | Mountain | Mountain |
| 53 | ䷴ | 漸 | Jian | *K*ien | Gradual Progress | Mountain | Wind |
| 54 | ䷵ | 歸妹 | Gui Mei | Kwei Mei | The Younger Sister Marries | Lake | Thunder |
| 55 | ䷶ | 豐 | Feng | Făng | Fullness | Fire | Thunder |
| 56 | ䷷ | 旅 | Lü | Lü | The Traveller | Mountain | Fire |
| 57 | ䷸ | 巽 | Xun | Sun | Wind | Wind | Wind |
| 58 | ䷹ | 兌 | Dui | Tui | Lake | Lake | Lake |
| 59 | ䷺ | 渙 | Huan | Hwân | Dispersal | Water | Wind |
| 60 | ䷻ | 節 | Jie | *K*ieh | Measure | Lake | Water |
| 61 | ䷼ | 中孚 | Zhong Fu | *K*ung Fû | Sincerity Within | Lake | Wind |
| 62 | ䷽ | 小過 | Xiao Guo | Hsiâo Kwo | Small Excess | Mountain | Thunder |
| 63 | ䷾ | 既濟 | Ji Ji | *K*î ℨî | Already Across | Fire | Water |
| 64 | ䷿ | 未濟 | Wei Ji | Wei ℨî | Not Yet Across | Water | Fire |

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
