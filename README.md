# mcp-divination

An MCP server providing AI agents with an entropy source modelled on
traditional divination.

## Getting started

Set up a 3.12 or later Python environment, then:

`pip install mcp-divination`

and register the `mcp-divination` command as a stdio MCP server in your
harness.

## Development

```sh
conda env create -f environment.yml
conda activate mcp-divination
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```
