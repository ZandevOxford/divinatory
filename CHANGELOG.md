# Changelog

Notable changes to `divinatory`. This project follows [semantic versioning](https://semver.org).

## 1.1.1 - 2026-12-10

Fixed:

`divinatory desktop` on Windows now also finds the Store build's
`%LOCALAPPDATA%\Claude-Data\claude_<id>` folder, which some installs read
instead of the one under `Packages`. Since which file an install reads cannot
be told from outside, the entry is now written to every Claude Desktop
configuration folder that exists, and `--remove` takes it out of all of them.

## 1.1.0 - 2026-12-09

Added:

`divinatory desktop` registers the server with the Claude Desktop app, in its
`claude_desktop_config.json`: under `~/Library/Application Support/Claude` on
macOS, `%APPDATA%\Claude` on Windows (or the Store build's own folder, which
it reads instead, when there is one) and `~/.config/Claude` elsewhere.
`--config` names the file instead. The entry is marked, so it is found again
if renamed, and `divinatory desktop --remove` takes it out, refusing as
`uninit` does when it holds something divinatory did not write.

## 1.0.0 - 2026-12-06

First stable release with intended initial functionality.
Existing tool interfaces should now be stable, so too should
the random number generator and seeds.

Added:

Dice by notation. `random` and `secure_random` take `kind: "dice"` with
`dice` in dice notation, such as `3d6+10` or `2d6 + 1d8 - 1`, and `d%` for a
die of 100 sides. Each value is one roll, listing every die and each term's
subtotal along with the roll's total, and the result totals all the rolls. A
roll takes one position of the stream, however many dice it throws, so `d6`
gives the same number as the `d6` deck does at the same position. A roll
throws at most 1000 dice, of at most 1,000,000 sides. The `d4` to `d20` decks
are unchanged.

## 0.2.0 - 2026-11-30

Built-in decks. `deal`, `random` and `secure_random` take a `deck` in place
of a list: `tarot` (Rider-Waite-Smith), `runes` (Elder Futhark), `cards` and
`cards-jokers`, the dice `d4` to `d20`, and `coin`. A value drawn from a deck
is an object with the item's fields. Tarot cards and runes also carry an
`orientation`, upright or reversed, which repeats with the seed like the card
itself and continues across calls; runes that look the same turned over have
an orientation of `null`. Naming a deck never changes which items a seed
draws, only how they are given. The new `list_decks` tool describes the decks,
and lists one deck's items in full.

Casting. The new `cast` tool performs a whole divination, simulated step by
step with every step reported: `iching-yarrow` (Zhu Xi's yarrow-stalk method,
each stalk falling left or right evenly, which gives the classical odds of a
line) and `iching-coins` (three coins, heads 3 and tails 2) give six lines,
the changing lines, and the primary and relating hexagrams in King Wen order;
`geomancy` strikes sixteen rows of marks and builds the shield chart from the
Mothers to the Judge and Reconciler. Casts are seeded and continue from
`next_offset` like `random`, at most 20 to a call. Each hexagram is named in
Chinese characters, with its pinyin, James Legge's romanisation (1882), and a
literal English rendering of the package's own.

Interpretations. `deal`, `random`, `secure_random` and `cast` take
`interpret: true` to add what the tradition says each result means, word for
word from public-domain books, and credit them: Waite's *Pictorial Key to the
Tarot* for tarot, Foli's *Fortune-Telling by Cards* for playing cards, Legge's
*Yî King* for the I Ching (each hexagram's judgement, and the text of each
changing line), and Hartmann's *Astrological Geomancy* for the geomantic
figures. The new `interpret` tool looks up any item's texts, and `list_decks`
names the books for each deck. There are none for runes, dice or the coin.
Foli is silent on the jokers, so each carries a `note` of the package's own,
marked as not his.

The published schema for `offset` no longer allows a minus sign, which the
tools always refused.

## 0.1.0 - 2026-11-29

First release: an MCP server giving AI agents an entropy source, in two
halves.

The secure source is the operating system's. `secure_seed` returns a fresh
128-bit seed as hex, and `secure_random` gives one-off integers, floats,
choices from a list (optionally weighted), or a deal without repeats.

The seeded tools are repeatable and keep no state between calls. `random`
draws integers, floats or choices with replacement, and `deal` shuffles a
deck, either a list or the integers `low` to `high`, and deals it without
repeats; each seed deals a deck once. The same seed, offset and arguments
always give the same values, and a stream continues across calls from the
`next_offset` each result returns. Results name their algorithm, `v1`, which
is built on `getrandbits` alone so that it does not move with the Python
version; a change to any seeded value will come with a new algorithm version.

Integers beyond 2^53 travel intact: bounds and offsets are taken as decimal
strings, and values that may exceed 2^53 are returned as strings.

`divinatory init` registers the server with Claude Code and GitHub Copilot
CLI (`.mcp.json`), Codex (`.codex/config.toml`) and Cursor
(`.cursor/mcp.json`), and `divinatory uninit` takes the entries out again.
