<a id="module-divinatory.server"></a>

<a id="divinatory-server"></a>

# divinatory.server

Expose divinatory's tools through an MCP server over stdio.

<a id="divinatory.server.SeedResult"></a>

### *class* divinatory.server.SeedResult(\*, seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str))

Bases: `_Result`

<a id="divinatory.server.SeedResult.seed"></a>

#### seed *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='A new 128-bit seed, as 32 hex digits')]*

<a id="divinatory.server.SeedResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="divinatory.server.DeckSummary"></a>

### *class* divinatory.server.DeckSummary(\*, id: [str](https://docs.python.org/3/builtins/stdtypes.html#str), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str), description: [str](https://docs.python.org/3/builtins/stdtypes.html#str), size: [int](https://docs.python.org/3/builtins/functions.html#int), attributes: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]], interpretations: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)], items: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]] | [None](https://docs.python.org/3/builtins/constants.html#None) = None)

Bases: `_Result`

<a id="divinatory.server.DeckSummary.id"></a>

#### id *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='The name to pass as deck')]*

<a id="divinatory.server.DeckSummary.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.server.DeckSummary.description"></a>

#### description *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.server.DeckSummary.size"></a>

#### size *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int), Field(description='Items in the deck')]*

<a id="divinatory.server.DeckSummary.attributes"></a>

#### attributes *: Annotated[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any]], Field(description='Drawn with each item: name, possible values, and any item ids it skips (given as null for those)')]*

<a id="divinatory.server.DeckSummary.interpretations"></a>

#### interpretations *: Annotated[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)], Field(description='The books whose interpretations interpret=true adds, if any')]*

<a id="divinatory.server.DeckSummary.items"></a>

#### items *: Annotated[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any]] | [None](https://docs.python.org/3/builtins/constants.html#None), Field(description='Every item in deck order, when one deck was asked for')]*

<a id="divinatory.server.DeckSummary.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="divinatory.server.DecksResult"></a>

### *class* divinatory.server.DecksResult(\*, decks: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[DeckSummary](#divinatory.server.DeckSummary)])

Bases: `_Result`

<a id="divinatory.server.DecksResult.decks"></a>

#### decks *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[DeckSummary](#divinatory.server.DeckSummary)]*

<a id="divinatory.server.DecksResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="divinatory.server.SecureResult"></a>

### *class* divinatory.server.SecureResult(\*, values: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)], total: [int](https://docs.python.org/3/builtins/functions.html#int) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, sources: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None)

Bases: `_Result`

<a id="divinatory.server.SecureResult.values"></a>

#### values *: Annotated[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[Any], Field(description='The values drawn')]*

<a id="divinatory.server.SecureResult.total"></a>

#### total *: Total*

<a id="divinatory.server.SecureResult.sources"></a>

#### sources *: Sources*

<a id="divinatory.server.SecureResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="divinatory.server.SeededResult"></a>

### *class* divinatory.server.SeededResult(\*, values: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)], seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), next_offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), algorithm: [str](https://docs.python.org/3/builtins/stdtypes.html#str), total: [int](https://docs.python.org/3/builtins/functions.html#int) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, sources: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None)

Bases: `_Result`

<a id="divinatory.server.SeededResult.values"></a>

#### values *: Annotated[[list](https://docs.python.org/3/builtins/stdtypes.html#list)[Any], Field(description='The values drawn')]*

<a id="divinatory.server.SeededResult.seed"></a>

#### seed *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='The seed drawn from')]*

<a id="divinatory.server.SeededResult.offset"></a>

#### offset *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Position of the first value')]*

<a id="divinatory.server.SeededResult.next_offset"></a>

#### next_offset *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='The offset that continues this stream')]*

<a id="divinatory.server.SeededResult.algorithm"></a>

#### algorithm *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Version of the algorithm; results repeat only within one')]*

<a id="divinatory.server.SeededResult.total"></a>

#### total *: Total*

<a id="divinatory.server.SeededResult.sources"></a>

#### sources *: Sources*

<a id="divinatory.server.SeededResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="divinatory.server.InterpretResult"></a>

### *class* divinatory.server.InterpretResult(\*, of: [str](https://docs.python.org/3/builtins/stdtypes.html#str), sources: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], item: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, interpretations: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None)

Bases: `_Result`

<a id="divinatory.server.InterpretResult.of"></a>

#### of *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='The deck or system interpreted')]*

<a id="divinatory.server.InterpretResult.sources"></a>

#### sources *: Annotated[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any], Field(description='Each book that interprets it: credit, provenance and fields')]*

<a id="divinatory.server.InterpretResult.item"></a>

#### item *: Annotated[[str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None), Field(description='The item looked up')]*

<a id="divinatory.server.InterpretResult.interpretations"></a>

#### interpretations *: Annotated[[dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), Any] | [None](https://docs.python.org/3/builtins/constants.html#None), Field(description="Each book's text for the item, by source; null where it has none")]*

<a id="divinatory.server.InterpretResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="divinatory.server.DealResult"></a>

### *class* divinatory.server.DealResult(\*, values: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Any](https://docs.python.org/3/library/typing.html#typing.Any)], seed: [str](https://docs.python.org/3/builtins/stdtypes.html#str), offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), next_offset: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), algorithm: [str](https://docs.python.org/3/builtins/stdtypes.html#str), total: [int](https://docs.python.org/3/builtins/functions.html#int) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, sources: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, size: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), remaining: [int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str))

Bases: [`SeededResult`](#divinatory.server.SeededResult)

<a id="divinatory.server.DealResult.size"></a>

#### size *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Items in the deck')]*

<a id="divinatory.server.DealResult.remaining"></a>

#### remaining *: Annotated[[int](https://docs.python.org/3/builtins/functions.html#int) | [str](https://docs.python.org/3/builtins/stdtypes.html#str), Field(description='Items still to deal for this seed')]*

<a id="divinatory.server.DealResult.model_config"></a>

#### model_config *= {'extra': 'forbid'}*

Configuration for the model, should be a dictionary conforming to [ConfigDict][pydantic.config.ConfigDict].

<a id="divinatory.server.build_server"></a>

### divinatory.server.build_server() → MCPServer

Build the server with its tools registered, ready to run.

<a id="divinatory.server.main"></a>

### divinatory.server.main(argv: [Sequence](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [int](https://docs.python.org/3/builtins/functions.html#int)

Parse the command line and serve over stdio until the client disconnects.

The marker `divinatory init` writes into Codex's entry, so a later run
can recognise it, is dropped before parsing.
