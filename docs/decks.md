# The built-in decks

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
