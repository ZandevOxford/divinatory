# mcp-divination

An MCP server providing AI agents with an entropy source modelled on
traditional divination.

## Getting started

Set up a 3.12 or later Python environment, then:

`pip install mcp-divination`

Then, from the root of a project:

`mcp-divination init`

That registers the server with Claude Code and GitHub Copilot CLI
(`.mcp.json`), Codex (`.codex/config.toml`) and Cursor (`.cursor/mcp.json`),
using an absolute path into the environment it was installed in. Only the
server's own entry is written. Re-run it after moving or rebuilding the
environment; `--dry-run` shows what would change. `mcp-divination uninit`
takes the entries out again.

## Development

```sh
conda env create -f environment.yml
conda activate mcp-divination
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```
