<a id="module-mcp_divination.install"></a>

<a id="mcp-divination-install"></a>

# mcp_divination.install

Register the MCP server with a project's coding harnesses, and take it out again.

An MCP client launches the server as a subprocess, so it needs an absolute path
to an entry point inside whichever environment mcp-divination is installed in.
That path is only reliably known from inside the environment, which is why
writing the configuration is a command rather than something done by hand.

One entry is written to three files:

* `.mcp.json` - read by Claude Code, and by GitHub Copilot CLI.
* `.codex/config.toml` - Codex, as an `[mcp_servers.<name>]` table.
* `.cursor/mcp.json` - Cursor, in `.mcp.json`'s shape plus `"type"`.

Only the server's own entry is touched; everything else in each file is
written back as it was found, and a file is not rewritten when it already
holds the current entry. **Every file is planned before any is written**, so a
file that will not parse stops the run rather than leaving a project half set
up.

## Codex's entry carries a marker

A JSON entry is found by its name, which cannot be duplicated in an object.
A TOML table can be renamed by hand, and a second one beside it would register
the server twice, so the Codex entry carries [`SERVER_MARKER`](#mcp_divination.install.SERVER_MARKER) as its first
argument and a table carrying it is ours under whatever name it has. The
server drops the marker before parsing its arguments. It is an argument rather
than a comment or an unknown key because an argument survives whoever rewrites
the file, and Codex may not tolerate an unknown key.

## Cursor's entry carries `"type": "stdio"`

Cursor documents `type` as required beside `command`. Writing it is
harmless if Cursor would infer it, and a server that is silently not launched
leaves nothing to diagnose, so it is written.

## A re-run keeps what somebody added

A field the new entry does not carry - `env` or `cwd`, typically - is
inherited from the entry already there, and so is any argument after the
launch command. `command` always comes from this run, since correcting the
absolute path is what a re-run is for. Nothing can be removed by leaving it
out; that is an edit to the file.

## Removal refuses to destroy what it did not write

`uninit` deletes the whole entry, so anything on it that no `init` could
have produced - an extra field or argument, a key Codex wrote into its table -
is reported as a [`Refusal`](errors.md#mcp_divination.errors.Refusal), every one of them at
once, and nothing at all is written until `--force` says to go ahead. A file
that cannot be read refuses in a way `--force` cannot reach. Files and
containers left empty stay where they are.

<a id="mcp_divination.install.MARKER"></a>

### mcp_divination.install.MARKER *= 'mcp-divination-managed:mcp-server'*

What marks the Codex entry as ours, minus the version.

<a id="mcp_divination.install.SCRIPT_NAME"></a>

### mcp_divination.install.SCRIPT_NAME *= 'mcp-divination-server'*

The console script that starts the server, and the module fallback for it.

<a id="mcp_divination.install.SERVER_MARKER"></a>

### mcp_divination.install.SERVER_MARKER *= 'mcp-divination-managed:mcp-server:v1'*

The complete marker written as the first server argument.

<a id="mcp_divination.install.SERVER_NAME"></a>

### mcp_divination.install.SERVER_NAME *= 'divination'*

The name the server is registered under in every harness.

<a id="mcp_divination.install.Change"></a>

### *class* mcp_divination.install.Change(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), label: [str](https://docs.python.org/3/builtins/stdtypes.html#str), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str), action: [str](https://docs.python.org/3/builtins/stdtypes.html#str), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], previous: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None), refusals: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#mcp_divination.errors.Refusal), ...] = ())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

What writing or removing one server entry would do, or did.

<a id="mcp_divination.install.Change.path"></a>

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="mcp_divination.install.Change.label"></a>

#### label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Which harness reads the file, for the report.

<a id="mcp_divination.install.Change.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="mcp_divination.install.Change.action"></a>

#### action *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`created`, `updated` or `unchanged` when writing; `removed`,
`absent` or `refused` when removing.

<a id="mcp_divination.install.Change.entry"></a>

#### entry *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

<a id="mcp_divination.install.Change.previous"></a>

#### previous *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="mcp_divination.install.Change.refusals"></a>

#### refusals *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#mcp_divination.errors.Refusal), ...]*

<a id="mcp_divination.install.Change.writes"></a>

#### *property* writes *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="mcp_divination.install.Edit"></a>

### *class* mcp_divination.install.Edit(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), document: [Any](https://docs.python.org/3/library/typing.html#typing.Any), original: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None), toml: [bool](https://docs.python.org/3/builtins/functions.html#bool))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One file a run will write, decided and ready to apply.

<a id="mcp_divination.install.Edit.path"></a>

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="mcp_divination.install.Edit.document"></a>

#### document *: [Any](https://docs.python.org/3/library/typing.html#typing.Any)*

<a id="mcp_divination.install.Edit.original"></a>

#### original *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="mcp_divination.install.Edit.toml"></a>

#### toml *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="mcp_divination.install.Plan"></a>

### *class* mcp_divination.install.Plan(project_dir: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), changes: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#mcp_divination.install.Change), ...], edits: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Edit](#mcp_divination.install.Edit), ...], forced: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Everything `init` or `uninit` would do to a project.

<a id="mcp_divination.install.Plan.project_dir"></a>

#### project_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="mcp_divination.install.Plan.changes"></a>

#### changes *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#mcp_divination.install.Change), ...]*

<a id="mcp_divination.install.Plan.edits"></a>

#### edits *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Edit](#mcp_divination.install.Edit), ...]*

<a id="mcp_divination.install.Plan.forced"></a>

#### forced *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="mcp_divination.install.Plan.refusals"></a>

#### *property* refusals *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#mcp_divination.errors.Refusal), ...]*

<a id="mcp_divination.install.Plan.blocking"></a>

#### *property* blocking *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#mcp_divination.errors.Refusal), ...]*

The refusals still standing, which under force is those no flag reaches.

<a id="mcp_divination.install.Plan.writes"></a>

#### *property* writes *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="mcp_divination.install.apply"></a>

### mcp_divination.install.apply(plan: [Plan](#mcp_divination.install.Plan)) → [None](https://docs.python.org/3/builtins/constants.html#None)

Carry out a plan, from the plan alone, so it does exactly what was reported.

<a id="mcp_divination.install.cursor_entry"></a>

### mcp_divination.install.cursor_entry(entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

`entry` with the `type` Cursor requires, first as Cursor documents it.

<a id="mcp_divination.install.entry_refusals"></a>

### mcp_divination.install.entry_refusals(entry: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Refusal](errors.md#mcp_divination.errors.Refusal)]

Everything on `entry` that `init` did not write, as refusals.

<a id="mcp_divination.install.init"></a>

### mcp_divination.install.init(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, dry_run: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#mcp_divination.install.Plan)

Register the server in each harness's project configuration.

<a id="mcp_divination.install.is_server_marker"></a>

### mcp_divination.install.is_server_marker(value: [Any](https://docs.python.org/3/library/typing.html#typing.Any)) → [bool](https://docs.python.org/3/builtins/functions.html#bool)

Whether `value` is our server marker, of any version.

<a id="mcp_divination.install.launch_command"></a>

### mcp_divination.install.launch_command(executable: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]

The absolute command that starts the server in this environment.

The console script beside the interpreter where there is one, since it
names the environment unambiguously; otherwise `<python> -m
mcp_divination`, which cannot be missing.

<a id="mcp_divination.install.merge_entry"></a>

### mcp_divination.install.merge_entry(previous: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

Fold `entry` onto the one already in the file, keeping what it omits.

Fields `entry` does not carry are inherited, after its own, and so are
the arguments somebody added after the launch. `command` and the launch
arguments always come from `entry`.

<a id="mcp_divination.install.plan_codex"></a>

### mcp_divination.install.plan_codex(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#mcp_divination.install.Change), TOMLDocument, [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What writing a marked `entry` into Codex's `config.toml` would change.

The table replaced is the one carrying the marker, else the one called
`name`. Only its `command` and `args` are written, so a key Codex
keeps there, and every other table and comment, survive.

<a id="mcp_divination.install.plan_codex_removal"></a>

### mcp_divination.install.plan_codex_removal(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#mcp_divination.install.Change), TOMLDocument | [None](https://docs.python.org/3/builtins/constants.html#None), [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What taking the server's table out of Codex's `config.toml` would change.

A table holding anything besides `command` and `args` refuses: Codex
writes its own keys there, a tool's approval mode among them. Never raises.

<a id="mcp_divination.install.plan_init"></a>

### mcp_divination.install.plan_init(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [Plan](#mcp_divination.install.Plan)

Work out everything setting a project up would write.

Raises [`DivinationError`](errors.md#mcp_divination.errors.DivinationError) for a file that
cannot be read, before anything is written.

<a id="mcp_divination.install.plan_json"></a>

### mcp_divination.install.plan_json(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), label: [str](https://docs.python.org/3/builtins/stdtypes.html#str), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#mcp_divination.install.Change), [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What writing `entry` into a JSON `mcpServers` file would change.

<a id="mcp_divination.install.plan_json_removal"></a>

### mcp_divination.install.plan_json_removal(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), label: [str](https://docs.python.org/3/builtins/stdtypes.html#str), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#mcp_divination.install.Change), [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None), [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What taking the entry out of a JSON file would change. Never raises.

<a id="mcp_divination.install.plan_uninit"></a>

### mcp_divination.install.plan_uninit(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, force: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#mcp_divination.install.Plan)

Work out everything removing the server would do. Never writes or raises.

<a id="mcp_divination.install.server_entry"></a>

### mcp_divination.install.server_entry(command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, marked: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

The configuration entry that launches the server.

<a id="mcp_divination.install.uninit"></a>

### mcp_divination.install.uninit(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, dry_run: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False, force: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#mcp_divination.install.Plan)

Remove the server from each harness, or nothing at all if anything refuses.
