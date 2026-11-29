<a id="module-mcp_divination.server"></a>

<a id="mcp-divination-server"></a>

# mcp_divination.server

Expose mcp-divination's tools through an MCP server over stdio.

<a id="mcp_divination.server.SeedResult"></a>

### *class* mcp_divination.server.SeedResult(\*, seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str))

Bases: `_Result`

<a id="mcp_divination.server.SeedResult.seed"></a>

#### seed *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='A new 128-bit seed, as 32 hex digits')]*

<a id="mcp_divination.server.SeedResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="mcp_divination.server.SecureResult"></a>

### *class* mcp_divination.server.SecureResult(\*, values: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)])

Bases: `_Result`

<a id="mcp_divination.server.SecureResult.values"></a>

#### values *: Annotated[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[Any], Field(description='The values drawn')]*

<a id="mcp_divination.server.SecureResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="mcp_divination.server.SeededResult"></a>

### *class* mcp_divination.server.SeededResult(\*, values: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)], seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), next_offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), algorithm: [str](https://docs.python.org/3/builtins/stdtypes.html#str))

Bases: `_Result`

<a id="mcp_divination.server.SeededResult.values"></a>

#### values *: Annotated[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[Any], Field(description='The values drawn')]*

<a id="mcp_divination.server.SeededResult.seed"></a>

#### seed *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='The seed drawn from')]*

<a id="mcp_divination.server.SeededResult.offset"></a>

#### offset *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Position of the first value')]*

<a id="mcp_divination.server.SeededResult.next_offset"></a>

#### next_offset *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='The offset that continues this stream')]*

<a id="mcp_divination.server.SeededResult.algorithm"></a>

#### algorithm *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Version of the algorithm; results repeat only within one')]*

<a id="mcp_divination.server.SeededResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="mcp_divination.server.DealResult"></a>

### *class* mcp_divination.server.DealResult(\*, values: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)], seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), next_offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), algorithm: [str](https://docs.python.org/3/builtins/stdtypes.html#str), size: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), remaining: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str))

Bases: [`SeededResult`](#mcp_divination.server.SeededResult)

<a id="mcp_divination.server.DealResult.size"></a>

#### size *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Items in the deck')]*

<a id="mcp_divination.server.DealResult.remaining"></a>

#### remaining *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Items still to deal for this seed')]*

<a id="mcp_divination.server.DealResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="mcp_divination.server.build_server"></a>

### mcp_divination.server.build_server() → MCPServer

Build the server with its tools registered, ready to run.

<a id="mcp_divination.server.main"></a>

### mcp_divination.server.main(argv: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [int](https://docs.python.org/3/builtins/functions.html#int)

Parse the command line and serve over stdio until the client disconnects.

The marker `mcp-divination init` writes into Codex's entry, so a later run
can recognise it, is dropped before parsing.
