<a id="module-divinatory.install"></a>

<a id="divinatory-install"></a>

# divinatory.install

Register the MCP server with a project's coding harnesses, and take it out again.

An MCP client launches the server as a subprocess, so it needs an absolute path
to an entry point inside whichever environment divinatory is installed in.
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
the server twice, so the Codex entry carries [`SERVER_MARKER`](#divinatory.install.SERVER_MARKER) as its first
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

## Claude Desktop is the user's, not the project's

The Claude Desktop app reads one `claude_desktop_config.json` for its user,
in `.mcp.json`'s shape, so [`desktop()`](#divinatory.install.desktop) writes there and leaves every
project alone. Where the file is depends on the system
([`desktop_config_paths()`](#divinatory.install.desktop_config_paths)):

* macOS: `~/Library/Application Support/Claude`.
* Windows: `%APPDATA%\Claude` per the documentation, but the packaged
  (MSIX) build has been seen reading two other places instead, and a file
  written anywhere else is silently ignored: its own user-data folder,
  `%LOCALAPPDATA%\Claude-Data\claude_<id>`, and a copy of the roaming
  folder under its package,
  `%LOCALAPPDATA%\Packages\Claude_<id>\LocalCache\Roaming\Claude`. Which
  one a given install reads cannot be told from outside, so the entry is
  written to every one of these folders that exists, and removed from all of
  them.
* Anything else: `$XDG_CONFIG_HOME/Claude`, else `~/.config/Claude`.

A missing folder most likely means the app is not installed, so writing
refuses rather than create one; a path given explicitly is used as it is.
The entry carries [`SERVER_MARKER`](#divinatory.install.SERVER_MARKER), as Codex's does, so it is found
whatever it has been renamed to. The app reads the file when it starts, and
may write it back, so it needs restarting after a change.

## Removal refuses to destroy what it did not write

`uninit` deletes the whole entry, so anything on it that no `init` could
have produced - an extra field or argument, a key Codex wrote into its table -
is reported as a [`Refusal`](errors.md#divinatory.errors.Refusal), every one of them at
once, and nothing at all is written until `--force` says to go ahead. A file
that cannot be read refuses in a way `--force` cannot reach. Files and
containers left empty stay where they are.

<a id="divinatory.install.DESKTOP_APP_DIR"></a>

### divinatory.install.DESKTOP_APP_DIR *= 'Claude'*

The app's folder, and the start of its Windows package's folder name.

<a id="divinatory.install.MARKER"></a>

### divinatory.install.MARKER *= 'divinatory-managed:mcp-server'*

What marks the Codex entry as ours, minus the version.

<a id="divinatory.install.SCRIPT_NAME"></a>

### divinatory.install.SCRIPT_NAME *= 'divinatory-server'*

The console script that starts the server, and the module fallback for it.

<a id="divinatory.install.SERVER_MARKER"></a>

### divinatory.install.SERVER_MARKER *= 'divinatory-managed:mcp-server:v1'*

The complete marker written as the first server argument.

<a id="divinatory.install.SERVER_NAME"></a>

### divinatory.install.SERVER_NAME *= 'divinatory'*

The name the server is registered under in every harness.

<a id="divinatory.install.Change"></a>

### *class* divinatory.install.Change(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), label: [str](https://docs.python.org/3/builtins/stdtypes.html#str), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str), action: [str](https://docs.python.org/3/builtins/stdtypes.html#str), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], previous: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None), refusals: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#divinatory.errors.Refusal), ...] = ())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

What writing or removing one server entry would do, or did.

<a id="divinatory.install.Change.path"></a>

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="divinatory.install.Change.label"></a>

#### label *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

Which harness reads the file, for the report.

<a id="divinatory.install.Change.name"></a>

#### name *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="divinatory.install.Change.action"></a>

#### action *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

`created`, `updated` or `unchanged` when writing; `removed`,
`absent` or `refused` when removing.

<a id="divinatory.install.Change.entry"></a>

#### entry *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]*

<a id="divinatory.install.Change.previous"></a>

#### previous *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="divinatory.install.Change.refusals"></a>

#### refusals *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#divinatory.errors.Refusal), ...]*

<a id="divinatory.install.Change.writes"></a>

#### *property* writes *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="divinatory.install.Edit"></a>

### *class* divinatory.install.Edit(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), document: [Any](https://docs.python.org/3/library/typing.html#typing.Any), original: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None), toml: [bool](https://docs.python.org/3/builtins/functions.html#bool))

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One file a run will write, decided and ready to apply.

<a id="divinatory.install.Edit.path"></a>

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="divinatory.install.Edit.document"></a>

#### document *: [Any](https://docs.python.org/3/library/typing.html#typing.Any)*

<a id="divinatory.install.Edit.original"></a>

#### original *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="divinatory.install.Edit.toml"></a>

#### toml *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="divinatory.install.Plan"></a>

### *class* divinatory.install.Plan(project_dir: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), changes: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#divinatory.install.Change), ...], edits: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Edit](#divinatory.install.Edit), ...], forced: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Everything `init` or `uninit` would do to a project, or `desktop` to the app.

<a id="divinatory.install.Plan.project_dir"></a>

#### project_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

The project, or for Claude Desktop the folder holding its configuration.

<a id="divinatory.install.Plan.changes"></a>

#### changes *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#divinatory.install.Change), ...]*

<a id="divinatory.install.Plan.edits"></a>

#### edits *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Edit](#divinatory.install.Edit), ...]*

<a id="divinatory.install.Plan.forced"></a>

#### forced *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="divinatory.install.Plan.refusals"></a>

#### *property* refusals *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#divinatory.errors.Refusal), ...]*

<a id="divinatory.install.Plan.blocking"></a>

#### *property* blocking *: [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Refusal](errors.md#divinatory.errors.Refusal), ...]*

The refusals still standing, which under force is those no flag reaches.

<a id="divinatory.install.Plan.writes"></a>

#### *property* writes *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

<a id="divinatory.install.apply"></a>

### divinatory.install.apply(plan: [Plan](#divinatory.install.Plan)) → [None](https://docs.python.org/3/builtins/constants.html#None)

Carry out a plan, from the plan alone, so it does exactly what was reported.

<a id="divinatory.install.cursor_entry"></a>

### divinatory.install.cursor_entry(entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

`entry` with the `type` Cursor requires, first as Cursor documents it.

<a id="divinatory.install.desktop"></a>

### divinatory.install.desktop(config: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, dry_run: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#divinatory.install.Plan)

Register the server with the Claude Desktop app.

<a id="divinatory.install.desktop_config_path"></a>

### divinatory.install.desktop_config_path(\*, platform: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, environ: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, home: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)

The most likely of [`desktop_config_paths()`](#divinatory.install.desktop_config_paths).

<a id="divinatory.install.desktop_config_paths"></a>

### divinatory.install.desktop_config_paths(\*, platform: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None) = None, environ: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, home: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), ...]

Every file the Claude Desktop app may read its configuration from, most likely first.

`platform`, `environ` and `home` default to this system's, and are
there to be given for another. Only Windows has more than one candidate:
those whose folder exists are returned, or when none does, the documented
one alone. The files themselves need not exist.

<a id="divinatory.install.desktop_remove"></a>

### divinatory.install.desktop_remove(config: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, dry_run: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False, force: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#divinatory.install.Plan)

Remove the server from the Claude Desktop app, unless the removal refuses.

<a id="divinatory.install.entry_refusals"></a>

### divinatory.install.entry_refusals(entry: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Refusal](errors.md#divinatory.errors.Refusal)]

Everything on `entry` that `init` did not write, as refusals.

<a id="divinatory.install.init"></a>

### divinatory.install.init(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, dry_run: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#divinatory.install.Plan)

Register the server in each harness's project configuration.

<a id="divinatory.install.is_server_marker"></a>

### divinatory.install.is_server_marker(value: [Any](https://docs.python.org/3/library/typing.html#typing.Any)) → [bool](https://docs.python.org/3/builtins/functions.html#bool)

Whether `value` is our server marker, of any version.

<a id="divinatory.install.launch_command"></a>

### divinatory.install.launch_command(executable: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)]

The absolute command that starts the server in this environment.

The console script beside the interpreter where there is one, since it
names the environment unambiguously; otherwise `<python> -m
divinatory`, which cannot be missing.

<a id="divinatory.install.merge_entry"></a>

### divinatory.install.merge_entry(previous: [Mapping](https://docs.python.org/3/library/collections.abc.html#collections.abc.Mapping)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

Fold `entry` onto the one already in the file, keeping what it omits.

Fields `entry` does not carry are inherited, after its own, and so are
the arguments somebody added after the launch. `command` and the launch
arguments always come from `entry`.

<a id="divinatory.install.plan_codex"></a>

### divinatory.install.plan_codex(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#divinatory.install.Change), TOMLDocument, [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What writing a marked `entry` into Codex's `config.toml` would change.

The table replaced is the one carrying the marker, else the one called
`name`. Only its `command` and `args` are written, so a key Codex
keeps there, and every other table and comment, survive.

<a id="divinatory.install.plan_codex_removal"></a>

### divinatory.install.plan_codex_removal(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#divinatory.install.Change), TOMLDocument | [None](https://docs.python.org/3/builtins/constants.html#None), [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What taking the server's table out of Codex's `config.toml` would change.

A table holding anything besides `command` and `args` refuses: Codex
writes its own keys there, a tool's approval mode among them. Never raises.

<a id="divinatory.install.plan_desktop"></a>

### divinatory.install.plan_desktop(config: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [Plan](#divinatory.install.Plan)

Work out what registering the server with Claude Desktop would write.

Raises [`DivinationError`](errors.md#divinatory.errors.DivinationError) when the app's folder
is missing and no `config` was given, or the file cannot be read.

<a id="divinatory.install.plan_desktop_removal"></a>

### divinatory.install.plan_desktop_removal(config: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, force: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#divinatory.install.Plan)

Work out what removing the server from Claude Desktop would do. Never raises.

<a id="divinatory.install.plan_init"></a>

### divinatory.install.plan_init(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None) → [Plan](#divinatory.install.Plan)

Work out everything setting a project up would write.

Raises [`DivinationError`](errors.md#divinatory.errors.DivinationError) for a file that
cannot be read, before anything is written.

<a id="divinatory.install.plan_json"></a>

### divinatory.install.plan_json(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), label: [str](https://docs.python.org/3/builtins/stdtypes.html#str), entry: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#divinatory.install.Change), [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)], [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What writing `entry` into a JSON `mcpServers` file would change.

A marked `entry` replaces the server carrying the marker, under whatever
name it has, else the one called `name`.

<a id="divinatory.install.plan_json_removal"></a>

### divinatory.install.plan_json_removal(path: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path), label: [str](https://docs.python.org/3/builtins/stdtypes.html#str), name: [str](https://docs.python.org/3/builtins/stdtypes.html#str) = SERVER_NAME) → [tuple](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[Change](#divinatory.install.Change), [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)] | [None](https://docs.python.org/3/builtins/constants.html#None), [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)]

What taking the entry out of a JSON file would change. Never raises.

The entry removed is the one carrying the marker, else the one called
`name`.

<a id="divinatory.install.plan_uninit"></a>

### divinatory.install.plan_uninit(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, force: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#divinatory.install.Plan)

Work out everything removing the server would do. Never writes or raises.

<a id="divinatory.install.server_entry"></a>

### divinatory.install.server_entry(command: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, marked: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Any](https://docs.python.org/3/library/typing.html#typing.Any)]

The configuration entry that launches the server.

<a id="divinatory.install.uninit"></a>

### divinatory.install.uninit(project_dir: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [PathLike](https://docs.python.org/3/library/os.html#os.PathLike)[[str](https://docs.python.org/3/builtins/stdtypes.html#str)] | [None](https://docs.python.org/3/builtins/constants.html#None) = None, \*, dry_run: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False, force: [bool](https://docs.python.org/3/builtins/functions.html#bool) = False) → [Plan](#divinatory.install.Plan)

Remove the server from each harness, or nothing at all if anything refuses.
