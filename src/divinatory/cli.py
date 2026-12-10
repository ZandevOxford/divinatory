"""The ``divinatory`` command line: setting a project, or Claude Desktop, up for the server.

Argument shaping and printing only; everything it does is in
:mod:`divinatory.install`.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from . import __version__, install, messages
from .errors import DivinationError, Refusal

_PAST = {"created": "created", "updated": "updated", "removed": "removed"}
_WOULD = {"created": "would create", "updated": "would update", "removed": "would remove"}
_STILL = {
    "unchanged": "unchanged",
    "absent": "not present",
    "refused": "refused",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="divinatory",
        description="Set a project, or the Claude Desktop app, up to use the divinatory server.",
    )
    parser.add_argument("--version", action="version", version=f"divinatory {__version__}")
    subcommands = parser.add_subparsers(dest="command", required=True)

    init = subcommands.add_parser(
        "init",
        help="register the MCP server with the project's coding harnesses",
        description=(
            "Register the server in .mcp.json (Claude Code and Copilot CLI), "
            ".codex/config.toml (Codex) and .cursor/mcp.json (Cursor), with an "
            "absolute path into this environment. Only the server's own entry is "
            "written; the rest of each file is left as it was. Safe to re-run, "
            "which is how a project is repaired after the environment moves."
        ),
    )
    init.add_argument(
        "--project-dir", metavar="PATH", help="Project to set up. Defaults to the cwd."
    )
    init.add_argument(
        "--dry-run", action="store_true", help="Report what would change without writing."
    )
    init.set_defaults(handler=_init_command)

    uninit = subcommands.add_parser(
        "uninit",
        help="remove the MCP server from the project's coding harnesses",
        description=(
            "Remove the server entries 'init' writes. Refuses, writing nothing, "
            "when an entry holds something init did not write; every reason is "
            "reported at once, and --force removes them anyway. Files left empty "
            "are not deleted."
        ),
    )
    uninit.add_argument("--project-dir", metavar="PATH", help="Project to remove the server from.")
    uninit.add_argument(
        "--dry-run", action="store_true", help="Report what would change without writing."
    )
    uninit.add_argument(
        "--force",
        action="store_true",
        help=(
            "Remove entries holding hand-added fields, arguments or Codex keys. "
            "Does not reach a file that cannot be read."
        ),
    )
    uninit.set_defaults(handler=_uninit_command)

    desktop = subcommands.add_parser(
        "desktop",
        help="register the MCP server with the Claude Desktop app",
        description=(
            "Register the server in the Claude Desktop app's "
            "claude_desktop_config.json, which belongs to the user rather than a "
            "project, with an absolute path into this environment. The file is "
            "found where the app keeps it on this system; on Windows, where the "
            "packaged (Store) build may read any of several, every one that exists "
            "is written. "
            "Only the server's own entry is written, and it carries a marker so "
            "it is found again if renamed. Restart the app to load the change. "
            "With --remove, take the entry out, refusing as 'uninit' does."
        ),
    )
    desktop.add_argument(
        "--config",
        metavar="PATH",
        help="The configuration file to use instead of the one found for this system.",
    )
    desktop.add_argument(
        "--remove", action="store_true", help="Remove the server's entry instead of writing it."
    )
    desktop.add_argument(
        "--dry-run", action="store_true", help="Report what would change without writing."
    )
    desktop.add_argument(
        "--force",
        action="store_true",
        help=(
            "With --remove, remove an entry holding hand-added fields or arguments. "
            "Does not reach a file that cannot be read."
        ),
    )
    desktop.set_defaults(handler=_desktop_command)
    return parser


def _project(args: argparse.Namespace) -> Path:
    return Path(args.project_dir).expanduser() if args.project_dir else Path.cwd()


def _report(plan: install.Plan, out: TextIO, *, dry_run: bool) -> None:
    for change in plan.changes:
        said = (_WOULD if dry_run else _PAST).get(change.action) or _STILL[change.action]
        print(f"{change.label}: {change.path}", file=out)
        print(f"  {said}", file=out)


def _report_refusals(refusals: Sequence[Refusal], *, forced: bool) -> None:
    standing = [r for r in refusals if not (forced and r.overridable)]
    for refusal in standing:
        print(f"divinatory: {messages.render(refusal)}", file=sys.stderr)
    if not standing:
        return
    if all(r.overridable for r in standing):
        print("divinatory: nothing written. --force removes these anyway.", file=sys.stderr)
    else:
        print(
            "divinatory: nothing written. --force cannot reach a file that cannot be "
            "read, so repair or remove that one first.",
            file=sys.stderr,
        )


def _init_command(args: argparse.Namespace, out: TextIO) -> int:
    plan = install.init(_project(args), dry_run=args.dry_run)
    _report(plan, out, dry_run=args.dry_run)
    if args.dry_run and plan.writes:
        print("divinatory: dry run, nothing changed", file=sys.stderr)
    return 0


def _uninit_command(args: argparse.Namespace, out: TextIO) -> int:
    plan = install.uninit(_project(args), dry_run=args.dry_run, force=args.force)
    return _removed(plan, out, dry_run=args.dry_run)


def _removed(plan: install.Plan, out: TextIO, *, dry_run: bool) -> int:
    """Report a removal, and the refusals that stopped it if any did."""
    _report(plan, out, dry_run=dry_run or bool(plan.blocking))
    if plan.blocking:
        _report_refusals(plan.refusals, forced=plan.forced)
        return 1
    if dry_run and plan.writes:
        print("divinatory: dry run, nothing changed", file=sys.stderr)
    return 0


def _desktop_command(args: argparse.Namespace, out: TextIO) -> int:
    config = Path(args.config).expanduser() if args.config else None
    if args.remove:
        plan = install.desktop_remove(config, dry_run=args.dry_run, force=args.force)
        status = _removed(plan, out, dry_run=args.dry_run)
    else:
        if args.force:
            print("divinatory: --force only applies with --remove", file=sys.stderr)
            return 2
        plan = install.desktop(config, dry_run=args.dry_run)
        _report(plan, out, dry_run=args.dry_run)
        status = 0
        if args.dry_run and plan.writes:
            print("divinatory: dry run, nothing changed", file=sys.stderr)
    if plan.writes and not args.dry_run and not plan.blocking:
        print("divinatory: restart Claude Desktop to load the change", file=sys.stderr)
    return status


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args, out or sys.stdout)
    except DivinationError as exc:
        print(f"divinatory: {messages.render(exc)}", file=sys.stderr)
        return 1


__all__ = ["build_parser", "main"]
