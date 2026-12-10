# divinatory

An MCP server providing AI agents with an entropy source modelled on
traditional divination.

## Features

* Secure random number generation.
* Seed-based random generation of numbers or draws from a deck.
* Built-in standard decks and divination techniques.
* Optional interpretation text for the divination results.
* Easy setup for CLI harnesses with a single init call.
* Explicit support for command-line coding agents: Claude Code, OpenAI Codex CLI, Cursor Agent, and GitHub Copilot CLI.
* One command to add it to the Claude Desktop app.

## Introduction

LLM agents can suffer from being predictable by generating
the most likely responses. To aid random exploration of additional
ideas, this MCP server provides tools which can provide either
simple randomness, or more usefully results based on traditional
divination.

## Getting started

Set up a 3.12 or later Python environment, then:

`pip install divinatory`

Then, from the root of a project:

`divinatory init`

That registers the server with Claude Code and GitHub Copilot CLI
(`.mcp.json`), Codex (`.codex/config.toml`) and Cursor (`.cursor/mcp.json`),
using an absolute path into the environment it was installed in. Only the
server's own entry is written. Re-run it after moving or rebuilding the
environment; `--dry-run` shows what would change. `divinatory uninit`
takes the entries out again.

For the Claude Desktop app, from anywhere:

`divinatory desktop`

That registers the server in the app's `claude_desktop_config.json`, found
where the app keeps it on macOS, Windows (every folder the Store build may
read, since it varies) or Linux, or given with `--config`. Restart the app afterwards.
`divinatory desktop --remove` takes the entry out again.

## Tools

* `secure_seed`: a fresh 128-bit seed, as hex.
* `secure_random`: one-off integers, floats, choices from a list, dice, or a
  deal without repeats, from the operating system's secure source.
* `random`: integers, floats, choices or dice from a seed and offset, with
  replacement. Dice are rolled by notation such as `3d6+10` or
  `2d6 + 1d8 - 1`, with every die listed and each roll totalled. Repeatable, and continued across calls from the `next_offset`
  each result gives.
* `deal`: a deck (a list, the integers `low` to `high`, or a built-in deck)
  shuffled by a seed and dealt without repeats, continued the same way.
* `list_decks`: the built-in decks, which `deal`, `random` and `secure_random`
  take as `deck`: tarot, Elder Futhark runes, playing cards, dice and a coin.
  Tarot cards and runes come upright or reversed, repeatably.
* `cast`: a whole divination by a traditional procedure, simulated step by
  step with all the working reported: the I Ching by yarrow stalks or three
  coins, or a geomantic shield chart. Seeded, like `random`.

## Documentation

* **[The MCP tools](https://github.com/ZandevOxford/divinatory/blob/main/docs/tools.md)**: every tool's parameters, defaults and
  results, and the instructions the server gives a client.
* **[The command line](https://github.com/ZandevOxford/divinatory/blob/main/docs/cli.md)**: `divinatory init`, `uninit` and `desktop`.
* **[Decks and casting methods](https://github.com/ZandevOxford/divinatory/blob/main/docs/decks.md)**: every deck's items,
  how reversals are drawn, and how each casting method works, with the
  hexagrams and geomantic figures.
* **[Interpretations](https://github.com/ZandevOxford/divinatory/blob/main/docs/interpretations.md)**: the public-domain books
  whose texts `interpret` adds, where each text came from, and how it was checked.
* **[The API reference](https://github.com/ZandevOxford/divinatory/blob/main/docs/reference.md)**: the Python package, module by
  module.

The tools, command line and API reference are generated from the source and
committed; the decks page is written by hand, and tested against the deck data. After changing a
docstring, a tool or the command line, regenerate them; the tests fail until
they match:

```sh
pip install -e ".[docs]"
make -C docs documents
```

## Development

```sh
conda env create -f environment.yml
conda activate divinatory
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```
