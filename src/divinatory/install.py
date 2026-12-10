"""Register the MCP server with a project's coding harnesses, and take it out again.

An MCP client launches the server as a subprocess, so it needs an absolute path
to an entry point inside whichever environment divinatory is installed in.
That path is only reliably known from inside the environment, which is why
writing the configuration is a command rather than something done by hand.

One entry is written to three files:

* ``.mcp.json`` - read by Claude Code, and by GitHub Copilot CLI.
* ``.codex/config.toml`` - Codex, as an ``[mcp_servers.<name>]`` table.
* ``.cursor/mcp.json`` - Cursor, in ``.mcp.json``'s shape plus ``"type"``.

Only the server's own entry is touched; everything else in each file is
written back as it was found, and a file is not rewritten when it already
holds the current entry. **Every file is planned before any is written**, so a
file that will not parse stops the run rather than leaving a project half set
up.

## Codex's entry carries a marker

A JSON entry is found by its name, which cannot be duplicated in an object.
A TOML table can be renamed by hand, and a second one beside it would register
the server twice, so the Codex entry carries :data:`SERVER_MARKER` as its first
argument and a table carrying it is ours under whatever name it has. The
server drops the marker before parsing its arguments. It is an argument rather
than a comment or an unknown key because an argument survives whoever rewrites
the file, and Codex may not tolerate an unknown key.

## Cursor's entry carries ``"type": "stdio"``

Cursor documents ``type`` as required beside ``command``. Writing it is
harmless if Cursor would infer it, and a server that is silently not launched
leaves nothing to diagnose, so it is written.

## A re-run keeps what somebody added

A field the new entry does not carry - ``env`` or ``cwd``, typically - is
inherited from the entry already there, and so is any argument after the
launch command. ``command`` always comes from this run, since correcting the
absolute path is what a re-run is for. Nothing can be removed by leaving it
out; that is an edit to the file.

## Claude Desktop is the user's, not the project's

The Claude Desktop app reads one ``claude_desktop_config.json`` for its user,
in ``.mcp.json``'s shape, so :func:`desktop` writes there and leaves every
project alone. Where the file is depends on the system
(:func:`desktop_config_paths`):

* macOS: ``~/Library/Application Support/Claude``.
* Windows: ``%APPDATA%\\Claude`` per the documentation, but the packaged
  (MSIX) build has been seen reading two other places instead, and a file
  written anywhere else is silently ignored: its own user-data folder,
  ``%LOCALAPPDATA%\\Claude-Data\\claude_<id>``, and a copy of the roaming
  folder under its package,
  ``%LOCALAPPDATA%\\Packages\\Claude_<id>\\LocalCache\\Roaming\\Claude``. Which
  one a given install reads cannot be told from outside, so the entry is
  written to every one of these folders that exists, and removed from all of
  them.
* Anything else: ``$XDG_CONFIG_HOME/Claude``, else ``~/.config/Claude``.

A missing folder most likely means the app is not installed, so writing
refuses rather than create one; a path given explicitly is used as it is.
The entry carries :data:`SERVER_MARKER`, as Codex's does, so it is found
whatever it has been renamed to. The app reads the file when it starts, and
may write it back, so it needs restarting after a change.

## Removal refuses to destroy what it did not write

``uninit`` deletes the whole entry, so anything on it that no ``init`` could
have produced - an extra field or argument, a key Codex wrote into its table -
is reported as a :class:`~divinatory.errors.Refusal`, every one of them at
once, and nothing at all is written until ``--force`` says to go ahead. A file
that cannot be read refuses in a way ``--force`` cannot reach. Files and
containers left empty stay where they are.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import tomlkit
import tomlkit.exceptions

from .errors import DivinationError, Refusal

#: The name the server is registered under in every harness.
SERVER_NAME = "divinatory"

#: The console script that starts the server, and the module fallback for it.
SCRIPT_NAME = "divinatory-server"
MODULE_NAME = "divinatory"

#: The key holding the servers in both JSON files.
SERVERS_FIELD = "mcpServers"

PROJECT_CONFIG_NAME = ".mcp.json"
CODEX_CONFIG_NAME = Path(".codex") / "config.toml"
CODEX_SERVERS_FIELD = "mcp_servers"
CURSOR_CONFIG_NAME = Path(".cursor") / "mcp.json"
CURSOR_SERVER_TYPE = "stdio"

DESKTOP_CONFIG_NAME = "claude_desktop_config.json"
DESKTOP_LABEL = "Claude Desktop"
#: The app's folder, and the start of its Windows package's folder name.
DESKTOP_APP_DIR = "Claude"

#: What marks the Codex entry as ours, minus the version.
MARKER = "divinatory-managed:mcp-server"

#: The complete marker written as the first server argument.
SERVER_MARKER = f"{MARKER}:v1"

#: The fields an entry written here can have, Cursor's included.
KNOWN_FIELDS = frozenset({"type", "command", "args"})

#: Actions that mean the file is written. The rest are answers, not work.
WRITING_ACTIONS = frozenset({"created", "updated", "removed"})

_DEFAULT_INDENT = 2


@dataclass(frozen=True, slots=True)
class Change:
    """What writing or removing one server entry would do, or did."""

    path: Path
    label: str
    """Which harness reads the file, for the report."""
    name: str
    action: str
    """``created``, ``updated`` or ``unchanged`` when writing; ``removed``,
    ``absent`` or ``refused`` when removing."""
    entry: dict[str, Any]
    previous: dict[str, Any] | None
    refusals: tuple[Refusal, ...] = ()

    @property
    def writes(self) -> bool:
        return self.action in WRITING_ACTIONS


@dataclass(frozen=True, slots=True)
class Edit:
    """One file a run will write, decided and ready to apply."""

    path: Path
    document: Any
    original: str | None
    toml: bool


@dataclass(frozen=True, slots=True)
class Plan:
    """Everything ``init`` or ``uninit`` would do to a project, or ``desktop`` to the app."""

    project_dir: Path
    """The project, or for Claude Desktop the folder holding its configuration."""
    changes: tuple[Change, ...]
    edits: tuple[Edit, ...]
    forced: bool = False

    @property
    def refusals(self) -> tuple[Refusal, ...]:
        return tuple(refusal for change in self.changes for refusal in change.refusals)

    @property
    def blocking(self) -> tuple[Refusal, ...]:
        """The refusals still standing, which under force is those no flag reaches."""
        return tuple(r for r in self.refusals if not (self.forced and r.overridable))

    @property
    def writes(self) -> bool:
        return bool(self.edits)


# -- the entry ------------------------------------------------------------


def _path_text(path: str | os.PathLike[str]) -> str:
    """A path as JSON should carry it: forward slashes on Windows too."""
    text = str(path)
    return text.replace("\\", "/") if sys.platform == "win32" else text


def launch_command(executable: str | os.PathLike[str] | None = None) -> list[str]:
    """The absolute command that starts the server in this environment.

    The console script beside the interpreter where there is one, since it
    names the environment unambiguously; otherwise ``<python> -m
    divinatory``, which cannot be missing.
    """
    python = Path(executable or sys.executable)
    for candidate in (python.parent / SCRIPT_NAME, python.parent / f"{SCRIPT_NAME}.exe"):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return [_path_text(candidate)]
    return [_path_text(python), "-m", MODULE_NAME]


def server_entry(command: list[str] | None = None, *, marked: bool = False) -> dict[str, Any]:
    """The configuration entry that launches the server."""
    argv = list(command) if command is not None else launch_command()
    return {"command": argv[0], "args": [*argv[1:], *([SERVER_MARKER] if marked else [])]}


def cursor_entry(entry: dict[str, Any]) -> dict[str, Any]:
    """``entry`` with the ``type`` Cursor requires, first as Cursor documents it."""
    return {"type": CURSOR_SERVER_TYPE, **entry}


def is_server_marker(value: Any) -> bool:
    """Whether ``value`` is our server marker, of any version."""
    return isinstance(value, str) and value.startswith(f"{MARKER}:")


def _is_string_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _added_args(args: list[str]) -> list[str]:
    """The arguments somebody added: ``args`` less the launch and the marker.

    The launch part is the module fallback's ``-m divinatory``, which a
    later run may replace with the console script and must not inherit.
    """
    rest = [arg for arg in args if not is_server_marker(arg)]
    if rest[:2] == ["-m", MODULE_NAME]:
        rest = rest[2:]
    return rest


def merge_entry(previous: Mapping[str, Any] | None, entry: dict[str, Any]) -> dict[str, Any]:
    """Fold ``entry`` onto the one already in the file, keeping what it omits.

    Fields ``entry`` does not carry are inherited, after its own, and so are
    the arguments somebody added after the launch. ``command`` and the launch
    arguments always come from ``entry``.
    """
    if not previous:
        return entry
    merged = {**entry, **{name: value for name, value in previous.items() if name not in entry}}
    old_args = previous.get("args")
    if _is_string_list(old_args) and _is_string_list(entry.get("args")):
        merged["args"] = [*entry["args"], *_added_args(old_args)]
    return merged


def entry_refusals(entry: Mapping[str, Any], path: Path) -> list[Refusal]:
    """Everything on ``entry`` that ``init`` did not write, as refusals."""
    found = [
        Refusal("entry-unknown-field", path=str(path), field=name)
        for name in entry
        if name not in KNOWN_FIELDS
    ]
    args = entry.get("args", [])
    if not _is_string_list(args):
        return [*found, Refusal("entry-args-unreadable", path=str(path))]
    found += [
        Refusal("entry-unknown-argument", path=str(path), argument=argument)
        for argument in _added_args(args)
    ]
    return found


# -- JSON files -----------------------------------------------------------


def read_json(path: Path) -> tuple[dict[str, Any], str | None]:
    """Read a JSON configuration file, returning its content and original text.

    A file that exists but does not parse is an error rather than something to
    overwrite: it holds configuration this command did not write.
    """
    if not path.exists():
        return {}, None
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        return {}, text
    try:
        loaded = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DivinationError("config-not-json", path=str(path), reason=str(exc)) from exc
    if not isinstance(loaded, dict):
        raise DivinationError("config-not-an-object", path=str(path))
    return loaded, text


def _json_servers(path: Path) -> tuple[dict[str, Any], str | None, dict[str, Any]]:
    loaded, original = read_json(path)
    servers = loaded.get(SERVERS_FIELD, {})
    if not isinstance(servers, dict):
        raise DivinationError("config-field-not-an-object", path=str(path), field=SERVERS_FIELD)
    return loaded, original, servers


def plan_json(
    path: Path, label: str, entry: dict[str, Any], name: str = SERVER_NAME
) -> tuple[Change, dict[str, Any], str | None]:
    """What writing ``entry`` into a JSON ``mcpServers`` file would change.

    A marked ``entry`` replaces the server carrying the marker, under whatever
    name it has, else the one called ``name``.
    """
    loaded, original, servers = _json_servers(path)
    if any(is_server_marker(arg) for arg in entry.get("args", [])):
        name = _marked_server(servers) or name
    previous = servers.get(name)
    if previous is not None and not isinstance(previous, dict):
        raise DivinationError("config-server-not-an-object", path=str(path), server=name)
    entry = merge_entry(previous, entry)
    action = "created" if previous is None else "unchanged" if previous == entry else "updated"
    document = {**loaded, SERVERS_FIELD: {**servers, name: entry}}
    return Change(path, label, name, action, entry, previous), document, original


def plan_json_removal(
    path: Path, label: str, name: str = SERVER_NAME
) -> tuple[Change, dict[str, Any] | None, str | None]:
    """What taking the entry out of a JSON file would change. Never raises.

    The entry removed is the one carrying the marker, else the one called
    ``name``.
    """
    try:
        loaded, original, servers = _json_servers(path)
    except DivinationError as exc:
        return _refused(path, label, name, Refusal.of(exc)), None, None
    name = _marked_server(servers) or name
    previous = servers.get(name)
    if previous is None:
        return Change(path, label, name, "absent", {}, None), None, original
    if not isinstance(previous, dict):
        refusal = Refusal(
            "config-server-not-an-object", overridable=False, path=str(path), server=name
        )
        return _refused(path, label, name, refusal), None, original
    document = {**loaded, SERVERS_FIELD: {k: v for k, v in servers.items() if k != name}}
    refusals = tuple(entry_refusals(previous, path))
    action = "refused" if refusals else "removed"
    return Change(path, label, name, action, {}, previous, refusals), document, original


def write_json(path: Path, document: dict[str, Any], original: str | None = None) -> None:
    """Write ``document`` atomically, keeping the file's indentation."""
    text = json.dumps(document, indent=_indent_of(original), ensure_ascii=False) + "\n"
    _replace_text(path, text)


def _indent_of(original: str | None) -> int:
    if not original:
        return _DEFAULT_INDENT
    for line in original.splitlines()[1:]:
        stripped = line.lstrip(" ")
        if stripped and stripped != line:
            return len(line) - len(stripped)
        if line and not line.startswith(" "):
            return _DEFAULT_INDENT
    return _DEFAULT_INDENT


# -- Codex's TOML ---------------------------------------------------------


def read_toml(path: Path) -> tuple[tomlkit.TOMLDocument, str | None]:
    """Read a TOML configuration file, refusing one that does not parse."""
    if not path.exists():
        return tomlkit.document(), None
    text = path.read_text(encoding="utf-8")
    try:
        return tomlkit.parse(text), text
    except tomlkit.exceptions.ParseError as exc:
        raise DivinationError("config-not-toml", path=str(path), reason=str(exc)) from exc


def _plain(table: Mapping[str, Any]) -> dict[str, Any]:
    unwrap = getattr(table, "unwrap", None)
    return unwrap() if callable(unwrap) else dict(table)


def _launch_of(table: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """The ``command`` and ``args`` of a Codex table: the rest is Codex's own."""
    if table is None:
        return None
    plain = _plain(table)
    return {key: plain[key] for key in ("command", "args") if key in plain}


def _marked_server(servers: Mapping[str, Any]) -> str | None:
    """The name of the first server table carrying our marker, if any does."""
    for key, table in servers.items():
        if isinstance(table, Mapping) and _is_string_list(args := _plain(table).get("args")):
            if any(is_server_marker(arg) for arg in args):
                return key
    return None


def _codex_servers(path: Path) -> tuple[tomlkit.TOMLDocument, str | None, Any]:
    document, original = read_toml(path)
    servers = document.get(CODEX_SERVERS_FIELD)
    if servers is not None and not isinstance(servers, Mapping):
        raise DivinationError("config-field-not-a-table", path=str(path), field=CODEX_SERVERS_FIELD)
    return document, original, servers


def plan_codex(
    path: Path, entry: dict[str, Any], name: str = SERVER_NAME
) -> tuple[Change, tomlkit.TOMLDocument, str | None]:
    """What writing a marked ``entry`` into Codex's ``config.toml`` would change.

    The table replaced is the one carrying the marker, else the one called
    ``name``. Only its ``command`` and ``args`` are written, so a key Codex
    keeps there, and every other table and comment, survive.
    """
    document, original, servers = _codex_servers(path)
    found = _marked_server(servers or {}) or name
    table = servers.get(found) if servers is not None else None
    if table is not None and not isinstance(table, Mapping):
        raise DivinationError("config-server-not-a-table", path=str(path), server=found)

    previous = _launch_of(table)
    merged = merge_entry(previous, entry)
    action = "created" if not previous else "unchanged" if previous == merged else "updated"

    if servers is None:
        document[CODEX_SERVERS_FIELD] = tomlkit.table(is_super_table=True)
        servers = document[CODEX_SERVERS_FIELD]
    new_table = table is None
    if new_table:
        servers[found] = tomlkit.table()
        table = servers[found]
    table["command"] = merged["command"]
    arguments = tomlkit.array()
    arguments.extend(merged["args"])
    table["args"] = arguments.multiline(True)
    if new_table:
        # Otherwise a table after this one starts on the very next line.
        table.add(tomlkit.nl())

    change = Change(path, "Codex", found, action, merged, previous or None)
    return change, document, original


def plan_codex_removal(
    path: Path, name: str = SERVER_NAME
) -> tuple[Change, tomlkit.TOMLDocument | None, str | None]:
    """What taking the server's table out of Codex's ``config.toml`` would change.

    A table holding anything besides ``command`` and ``args`` refuses: Codex
    writes its own keys there, a tool's approval mode among them. Never raises.
    """
    try:
        document, original, servers = _codex_servers(path)
    except DivinationError as exc:
        return _refused(path, "Codex", name, Refusal.of(exc)), None, None
    found = _marked_server(servers or {}) or (name if servers and name in servers else None)
    if found is None:
        return Change(path, "Codex", name, "absent", {}, None), None, original

    table = servers.get(found)
    if not isinstance(table, Mapping):
        refusal = Refusal(
            "config-server-not-a-table", overridable=False, path=str(path), server=found
        )
        return _refused(path, "Codex", found, refusal), None, original

    refusals = [
        Refusal("codex-table-extra-key", path=str(path), server=found, key=key)
        for key in _plain(table)
        if key not in ("command", "args")
    ]
    previous = _launch_of(table) or {}
    refusals += entry_refusals(previous, path)
    del document[CODEX_SERVERS_FIELD][found]
    action = "refused" if refusals else "removed"
    return Change(path, "Codex", found, action, {}, previous, tuple(refusals)), document, original


def write_toml(path: Path, document: tomlkit.TOMLDocument, original: str | None = None) -> None:
    """Write ``document`` atomically, without a trailing blank line it did not have."""
    text = tomlkit.dumps(document)
    if original is None or not original.endswith("\n\n"):
        text = text.rstrip("\n") + "\n"
    _replace_text(path, text)


# -- writing --------------------------------------------------------------


def _replace_text(path: Path, text: str) -> None:
    """Move ``text`` into place through a temporary file beside ``path``.

    So an interrupted write cannot truncate a file holding configuration this
    command did not create. An existing file keeps its permissions.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        mode = path.stat().st_mode & 0o7777
    except FileNotFoundError:
        mode = 0o644
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def _refused(path: Path, label: str, name: str, *refusals: Refusal) -> Change:
    return Change(path, label, name, "refused", {}, None, refusals)


def apply(plan: Plan) -> None:
    """Carry out a plan, from the plan alone, so it does exactly what was reported."""
    for edit in plan.edits:
        if edit.toml:
            write_toml(edit.path, edit.document, edit.original)
        else:
            write_json(edit.path, edit.document, edit.original)


# -- init and uninit ------------------------------------------------------


def _project(project_dir: str | os.PathLike[str] | None) -> Path:
    return Path(project_dir or Path.cwd()).expanduser().resolve()


def plan_init(
    project_dir: str | os.PathLike[str] | None = None, command: list[str] | None = None
) -> Plan:
    """Work out everything setting a project up would write.

    Raises :class:`~divinatory.errors.DivinationError` for a file that
    cannot be read, before anything is written.
    """
    project = _project(project_dir)
    entry = server_entry(command)
    claude_path = project / PROJECT_CONFIG_NAME
    codex_path = project / CODEX_CONFIG_NAME
    cursor_path = project / CURSOR_CONFIG_NAME

    planned = [
        (*plan_json(claude_path, "Claude Code and Copilot CLI", entry), False, claude_path),
        (*plan_codex(codex_path, server_entry(command, marked=True)), True, codex_path),
        (*plan_json(cursor_path, "Cursor", cursor_entry(entry)), False, cursor_path),
    ]
    edits = [
        Edit(path, document, original, toml)
        for change, document, original, toml, path in planned
        if change.writes
    ]
    return Plan(project, tuple(change for change, *_ in planned), tuple(edits))


def init(
    project_dir: str | os.PathLike[str] | None = None,
    *,
    command: list[str] | None = None,
    dry_run: bool = False,
) -> Plan:
    """Register the server in each harness's project configuration."""
    plan = plan_init(project_dir, command)
    if not dry_run:
        apply(plan)
    return plan


def _forced(change: Change) -> Change:
    """A refused removal reinstated, where every reason for it was overridable."""
    if change.action == "refused" and all(r.overridable for r in change.refusals):
        return replace(change, action="removed")
    return change


def _removal_plan(root: Path, planned: list[tuple[Any, ...]], force: bool) -> Plan:
    """The plan for removals already worked out, with ``force`` applied to each."""
    changes, edits = [], []
    for change, document, original, toml, path in planned:
        if force:
            change = _forced(change)
        changes.append(change)
        if change.writes and document is not None:
            edits.append(Edit(path, document, original, toml))
    return Plan(root, tuple(changes), tuple(edits), forced=force)


def plan_uninit(project_dir: str | os.PathLike[str] | None = None, *, force: bool = False) -> Plan:
    """Work out everything removing the server would do. Never writes or raises."""
    project = _project(project_dir)
    claude_path = project / PROJECT_CONFIG_NAME
    codex_path = project / CODEX_CONFIG_NAME
    cursor_path = project / CURSOR_CONFIG_NAME

    planned = [
        (*plan_json_removal(claude_path, "Claude Code and Copilot CLI"), False, claude_path),
        (*plan_codex_removal(codex_path), True, codex_path),
        (*plan_json_removal(cursor_path, "Cursor"), False, cursor_path),
    ]
    return _removal_plan(project, planned, force)


def uninit(
    project_dir: str | os.PathLike[str] | None = None,
    *,
    dry_run: bool = False,
    force: bool = False,
) -> Plan:
    """Remove the server from each harness, or nothing at all if anything refuses."""
    plan = plan_uninit(project_dir, force=force)
    if not dry_run and not plan.blocking:
        apply(plan)
    return plan


# -- Claude Desktop -------------------------------------------------------


def desktop_config_paths(
    *,
    platform: str | None = None,
    environ: Mapping[str, str] | None = None,
    home: Path | None = None,
) -> tuple[Path, ...]:
    """Every file the Claude Desktop app may read its configuration from, most likely first.

    ``platform``, ``environ`` and ``home`` default to this system's, and are
    there to be given for another. Only Windows has more than one candidate:
    those whose folder exists are returned, or when none does, the documented
    one alone. The files themselves need not exist.
    """
    platform = platform or sys.platform
    environ = os.environ if environ is None else environ
    home = home or Path.home()
    if platform == "darwin":
        folders = [home / "Library" / "Application Support" / DESKTOP_APP_DIR]
    elif platform == "win32":
        folders = _windows_desktop_folders(environ, home)
    else:
        config_home = environ.get("XDG_CONFIG_HOME") or str(home / ".config")
        folders = [Path(config_home) / DESKTOP_APP_DIR]
    return tuple(folder / DESKTOP_CONFIG_NAME for folder in folders)


def desktop_config_path(
    *,
    platform: str | None = None,
    environ: Mapping[str, str] | None = None,
    home: Path | None = None,
) -> Path:
    """The most likely of :func:`desktop_config_paths`."""
    return desktop_config_paths(platform=platform, environ=environ, home=home)[0]


def _windows_desktop_folders(environ: Mapping[str, str], home: Path) -> list[Path]:
    candidates = []
    local = environ.get("LOCALAPPDATA")
    if local:
        data = Path(local) / f"{DESKTOP_APP_DIR}-Data"
        candidates += sorted(data.glob(f"{DESKTOP_APP_DIR}_*", case_sensitive=False))
        packages = Path(local) / "Packages"
        candidates += [
            package / "LocalCache" / "Roaming" / DESKTOP_APP_DIR
            for package in sorted(packages.glob(f"{DESKTOP_APP_DIR}_*", case_sensitive=False))
        ]
    roaming = environ.get("APPDATA") or str(home / "AppData" / "Roaming")
    documented = Path(roaming) / DESKTOP_APP_DIR
    candidates.append(documented)
    return [folder for folder in candidates if folder.is_dir()] or [documented]


def _desktop_paths(config: str | os.PathLike[str] | None) -> tuple[tuple[Path, ...], bool]:
    """The configuration files, and whether the one was given rather than found."""
    if config is not None:
        return (Path(config).expanduser().absolute(),), True
    return desktop_config_paths(), False


def plan_desktop(
    config: str | os.PathLike[str] | None = None, command: list[str] | None = None
) -> Plan:
    """Work out what registering the server with Claude Desktop would write.

    Raises :class:`~divinatory.errors.DivinationError` when the app's folder
    is missing and no ``config`` was given, or the file cannot be read.
    """
    paths, given = _desktop_paths(config)
    if not given and not paths[0].parent.is_dir():
        raise DivinationError("desktop-not-found", folder=str(paths[0].parent))
    entry = server_entry(command, marked=True)
    changes, edits = [], []
    for path in paths:
        change, document, original = plan_json(path, DESKTOP_LABEL, entry)
        changes.append(change)
        if change.writes:
            edits.append(Edit(path, document, original, False))
    return Plan(paths[0].parent, tuple(changes), tuple(edits))


def desktop(
    config: str | os.PathLike[str] | None = None,
    *,
    command: list[str] | None = None,
    dry_run: bool = False,
) -> Plan:
    """Register the server with the Claude Desktop app."""
    plan = plan_desktop(config, command)
    if not dry_run:
        apply(plan)
    return plan


def plan_desktop_removal(
    config: str | os.PathLike[str] | None = None, *, force: bool = False
) -> Plan:
    """Work out what removing the server from Claude Desktop would do. Never raises."""
    paths, _ = _desktop_paths(config)
    planned = [(*plan_json_removal(path, DESKTOP_LABEL), False, path) for path in paths]
    return _removal_plan(paths[0].parent, planned, force)


def desktop_remove(
    config: str | os.PathLike[str] | None = None,
    *,
    dry_run: bool = False,
    force: bool = False,
) -> Plan:
    """Remove the server from the Claude Desktop app, unless the removal refuses."""
    plan = plan_desktop_removal(config, force=force)
    if not dry_run and not plan.blocking:
        apply(plan)
    return plan


__all__ = [
    "CODEX_CONFIG_NAME",
    "CURSOR_CONFIG_NAME",
    "DESKTOP_APP_DIR",
    "DESKTOP_CONFIG_NAME",
    "DESKTOP_LABEL",
    "MARKER",
    "PROJECT_CONFIG_NAME",
    "SCRIPT_NAME",
    "SERVER_MARKER",
    "SERVER_NAME",
    "Change",
    "Edit",
    "Plan",
    "apply",
    "cursor_entry",
    "desktop",
    "desktop_config_path",
    "desktop_config_paths",
    "desktop_remove",
    "entry_refusals",
    "init",
    "is_server_marker",
    "launch_command",
    "merge_entry",
    "plan_codex",
    "plan_codex_removal",
    "plan_desktop",
    "plan_desktop_removal",
    "plan_init",
    "plan_json",
    "plan_json_removal",
    "plan_uninit",
    "server_entry",
    "uninit",
]
