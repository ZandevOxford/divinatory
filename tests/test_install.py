"""``init``, ``uninit`` and ``desktop``: the server entries in each harness's configuration."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import tomlkit

from divinatory import install
from divinatory.cli import main as cli_main
from divinatory.errors import DivinationError
from divinatory.server import main as server_main

COMMAND = ["/env/bin/divinatory-server"]


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _init(project: Path, **kwargs) -> install.Plan:
    return install.init(project, command=COMMAND, **kwargs)


def _actions(plan: install.Plan) -> list[str]:
    return [change.action for change in plan.changes]


def test_init_writes_every_harness(tmp_path):
    plan = _init(tmp_path)
    assert _actions(plan) == ["created", "created", "created"]

    entry = {"command": COMMAND[0], "args": []}
    assert _json(tmp_path / ".mcp.json") == {"mcpServers": {"divinatory": entry}}
    assert _json(tmp_path / ".cursor/mcp.json") == {
        "mcpServers": {"divinatory": {"type": "stdio", **entry}}
    }
    codex = tomlkit.parse((tmp_path / ".codex/config.toml").read_text()).unwrap()
    assert codex == {
        "mcp_servers": {"divinatory": {"command": COMMAND[0], "args": [install.SERVER_MARKER]}}
    }


def test_a_rerun_changes_nothing(tmp_path):
    _init(tmp_path)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    plan = _init(tmp_path)
    assert _actions(plan) == ["unchanged"] * 3
    assert not plan.writes
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before


def test_dry_run_writes_nothing(tmp_path):
    plan = _init(tmp_path, dry_run=True)
    assert _actions(plan) == ["created"] * 3
    assert list(tmp_path.iterdir()) == []


def test_init_keeps_everything_else(tmp_path):
    (tmp_path / ".mcp.json").write_text(
        json.dumps(
            {
                "other": 1,
                "mcpServers": {
                    "outrage": {"command": "x"},
                    "divinatory": {"command": "/old", "args": ["--extra"], "env": {"A": "1"}},
                },
            },
            indent=4,
        )
    )
    (tmp_path / ".codex").mkdir()
    (tmp_path / ".codex/config.toml").write_text(
        '# mine\nmodel = "m"\n\n[mcp_servers.renamed]\ncommand = "/old"\n'
        f'args = ["{install.SERVER_MARKER}"]\n\n'
        '[mcp_servers.renamed.tools.cast]\napproval_mode = "approve"\n'
    )
    plan = _init(tmp_path)
    assert _actions(plan) == ["updated", "updated", "created"]

    text = (tmp_path / ".mcp.json").read_text()
    assert text.startswith('{\n    "other"')
    claude = json.loads(text)
    assert claude["other"] == 1
    assert claude["mcpServers"]["outrage"] == {"command": "x"}
    assert claude["mcpServers"]["divinatory"] == {
        "command": COMMAND[0],
        "args": ["--extra"],
        "env": {"A": "1"},
    }

    codex_text = (tmp_path / ".codex/config.toml").read_text()
    assert codex_text.startswith("# mine\n")
    codex = tomlkit.parse(codex_text).unwrap()
    assert set(codex["mcp_servers"]) == {"renamed"}
    assert codex["mcp_servers"]["renamed"]["command"] == COMMAND[0]
    assert codex["mcp_servers"]["renamed"]["tools"] == {"cast": {"approval_mode": "approve"}}


def test_the_module_fallback_is_replaced_not_inherited(tmp_path):
    install.init(tmp_path, command=["/py", "-m", "divinatory"])
    _init(tmp_path)
    assert _json(tmp_path / ".mcp.json")["mcpServers"]["divinatory"]["args"] == []


def test_an_unreadable_file_stops_init_before_anything_is_written(tmp_path):
    (tmp_path / ".cursor").mkdir()
    (tmp_path / ".cursor/mcp.json").write_text("{nope")
    with pytest.raises(DivinationError) as caught:
        _init(tmp_path)
    assert caught.value.code == "config-not-json"
    assert not (tmp_path / ".mcp.json").exists()


def test_uninit_removes_every_entry_and_leaves_the_files(tmp_path):
    _init(tmp_path)
    plan = install.uninit(tmp_path)
    assert _actions(plan) == ["removed"] * 3
    assert _json(tmp_path / ".mcp.json") == {"mcpServers": {}}
    assert _json(tmp_path / ".cursor/mcp.json") == {"mcpServers": {}}
    codex = tomlkit.parse((tmp_path / ".codex/config.toml").read_text()).unwrap()
    assert codex.get("mcp_servers", {}) == {}
    assert _actions(install.uninit(tmp_path)) == ["absent"] * 3


def test_uninit_on_a_bare_project_is_a_no_op(tmp_path):
    plan = install.uninit(tmp_path)
    assert _actions(plan) == ["absent"] * 3
    assert list(tmp_path.iterdir()) == []


def test_uninit_refuses_what_it_did_not_write_and_writes_nothing(tmp_path):
    _init(tmp_path)
    claude = _json(tmp_path / ".mcp.json")
    claude["mcpServers"]["divinatory"]["env"] = {"A": "1"}
    (tmp_path / ".mcp.json").write_text(json.dumps(claude))
    codex = tmp_path / ".codex/config.toml"
    codex.write_text(
        codex.read_text() + '\n[mcp_servers.divinatory.tools.x]\napproval_mode = "a"\n'
    )
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}

    plan = install.uninit(tmp_path)
    assert {r.code for r in plan.blocking} == {"entry-unknown-field", "codex-table-extra-key"}
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before

    forced = install.uninit(tmp_path, force=True)
    assert not forced.blocking
    assert _json(tmp_path / ".mcp.json") == {"mcpServers": {}}


def test_force_does_not_reach_an_unreadable_file(tmp_path):
    _init(tmp_path)
    (tmp_path / ".cursor/mcp.json").write_text("{nope")
    plan = install.uninit(tmp_path, force=True)
    assert [r.code for r in plan.blocking] == ["config-not-json"]
    assert "divinatory" in _json(tmp_path / ".mcp.json")["mcpServers"]


def test_the_command_line_reports_and_refuses(tmp_path, capsys):
    assert cli_main(["init", "--project-dir", str(tmp_path)]) == 0
    assert "created" in capsys.readouterr().out
    (tmp_path / ".mcp.json").write_text('{"mcpServers": {"divinatory": {"command": "c", "x": 1}}}')
    assert cli_main(["uninit", "--project-dir", str(tmp_path)]) == 1
    err = capsys.readouterr().err
    assert "'x'" in err and "--force" in err


def test_the_launch_command_names_this_environment():
    command = install.launch_command()
    assert Path(command[0]).is_absolute()


def test_the_server_ignores_its_marker(monkeypatch):
    ran = []
    monkeypatch.setattr(
        "divinatory.server.build_server",
        lambda: type("S", (), {"run": lambda self, transport: ran.append(transport)})(),
    )
    assert server_main([install.SERVER_MARKER]) == 0
    assert ran == ["stdio"]


# -- Claude Desktop -------------------------------------------------------

MARKED = {"command": COMMAND[0], "args": [install.SERVER_MARKER]}


def _desktop(config: Path, **kwargs) -> install.Plan:
    return install.desktop(config, command=COMMAND, **kwargs)


def test_desktop_paths_for_each_system(tmp_path):
    home = Path("/home/u")
    assert install.desktop_config_path(platform="darwin", environ={}, home=home) == (
        home / "Library/Application Support/Claude/claude_desktop_config.json"
    )
    assert install.desktop_config_path(platform="linux", environ={}, home=home) == (
        home / ".config/Claude/claude_desktop_config.json"
    )
    assert install.desktop_config_path(
        platform="linux", environ={"XDG_CONFIG_HOME": "/xdg"}, home=home
    ) == Path("/xdg/Claude/claude_desktop_config.json")
    # With no folder at all on Windows, the documented one, which refuses as missing.
    assert install.desktop_config_paths(platform="win32", environ=_windows(tmp_path)) == (
        tmp_path / "Roaming/Claude/claude_desktop_config.json",
    )


def _windows(tmp_path) -> dict[str, str]:
    return {"APPDATA": str(tmp_path / "Roaming"), "LOCALAPPDATA": str(tmp_path / "Local")}


def test_desktop_finds_every_windows_folder_that_exists(tmp_path):
    local = tmp_path / "Local"
    data = local / "Claude-Data/claude_pzs8sxrjxfjjx"
    package = local / "Packages/Claude_pzs8sxrjxfjjx/LocalCache/Roaming/Claude"
    documented = tmp_path / "Roaming/Claude"
    for folder in (data, package, documented):
        folder.mkdir(parents=True)
    (local / "Packages/Claude_unused").mkdir()  # holds no Claude folder of its own
    (local / "Claude-Data/stray.json").write_text("{}")  # not a Claude_ folder

    found = install.desktop_config_paths(platform="win32", environ=_windows(tmp_path))
    assert found == tuple(f / "claude_desktop_config.json" for f in (data, package, documented))
    assert install.desktop_config_path(platform="win32", environ=_windows(tmp_path)) == found[0]

    # The documented folder is only one of them, and needed by none.
    documented.rmdir()
    found = install.desktop_config_paths(platform="win32", environ=_windows(tmp_path))
    assert found == tuple(f / "claude_desktop_config.json" for f in (data, package))


def test_desktop_writes_and_removes_every_windows_file(tmp_path, monkeypatch):
    local = tmp_path / "Local"
    data = local / "Claude-Data/claude_x"
    package = local / "Packages/Claude_x/LocalCache/Roaming/Claude"
    for folder in (data, package):
        folder.mkdir(parents=True)
    (package / "claude_desktop_config.json").write_text(
        json.dumps({"mcpServers": {"divinatory": MARKED}})
    )
    paths = install.desktop_config_paths(platform="win32", environ=_windows(tmp_path))
    monkeypatch.setattr(install, "desktop_config_paths", lambda: paths)

    plan = install.desktop(command=COMMAND)
    assert [(c.path, c.action) for c in plan.changes] == [
        (paths[0], "created"),
        (paths[1], "unchanged"),
    ]
    assert all(_json(path)["mcpServers"] == {"divinatory": MARKED} for path in paths)

    plan = install.desktop_remove()
    assert [c.action for c in plan.changes] == ["removed", "removed"]
    assert all(_json(path)["mcpServers"] == {} for path in paths)


def test_desktop_writes_a_marked_entry_and_keeps_the_rest(tmp_path):
    config = tmp_path / "claude_desktop_config.json"
    config.write_text(json.dumps({"preferences": {"x": 1}, "mcpServers": {"o": {"command": "o"}}}))
    plan = _desktop(config)
    assert _actions(plan) == ["created"]
    assert _json(config) == {
        "preferences": {"x": 1},
        "mcpServers": {"o": {"command": "o"}, "divinatory": MARKED},
    }
    assert _actions(_desktop(config)) == ["unchanged"]


def test_desktop_finds_its_entry_by_the_marker_when_renamed(tmp_path):
    config = tmp_path / "claude_desktop_config.json"
    _desktop(config)
    document = _json(config)
    document["mcpServers"] = {"dice": {**MARKED, "command": "/old"}}
    config.write_text(json.dumps(document))

    plan = _desktop(config)
    assert [(c.name, c.action) for c in plan.changes] == [("dice", "updated")]
    assert _json(config)["mcpServers"] == {"dice": MARKED}

    plan = install.desktop_remove(config)
    assert [(c.name, c.action) for c in plan.changes] == [("dice", "removed")]
    assert _json(config)["mcpServers"] == {}


def test_desktop_refuses_when_the_app_folder_is_missing(tmp_path, monkeypatch):
    missing = tmp_path / "Claude/claude_desktop_config.json"
    monkeypatch.setattr(install, "desktop_config_paths", lambda: (missing,))
    with pytest.raises(DivinationError) as caught:
        install.desktop(command=COMMAND)
    assert caught.value.code == "desktop-not-found"
    assert not missing.parent.exists()
    assert _actions(install.desktop_remove()) == ["absent"]


def test_desktop_remove_refuses_what_it_did_not_write(tmp_path):
    config = tmp_path / "claude_desktop_config.json"
    _desktop(config)
    document = _json(config)
    document["mcpServers"]["divinatory"]["env"] = {"A": "1"}
    config.write_text(json.dumps(document))
    before = config.read_bytes()

    plan = install.desktop_remove(config)
    assert [r.code for r in plan.blocking] == ["entry-unknown-field"]
    assert config.read_bytes() == before
    assert not install.desktop_remove(config, force=True).blocking
    assert _json(config)["mcpServers"] == {}


def test_the_desktop_command_line(tmp_path, capsys):
    config = tmp_path / "claude_desktop_config.json"
    assert cli_main(["desktop", "--config", str(config), "--dry-run"]) == 0
    assert "would create" in capsys.readouterr().out
    assert not config.exists()

    assert cli_main(["desktop", "--config", str(config)]) == 0
    captured = capsys.readouterr()
    assert "Claude Desktop" in captured.out and "restart" in captured.err
    assert install.SERVER_MARKER in _json(config)["mcpServers"]["divinatory"]["args"]

    assert cli_main(["desktop", "--config", str(config), "--force"]) == 2
    assert cli_main(["desktop", "--config", str(config), "--remove"]) == 0
    assert "removed" in capsys.readouterr().out
    assert _json(config)["mcpServers"] == {}


# -- other tools' entries -------------------------------------------------

# Outrage registers itself the same way, with its own marker, and is listed
# first: a marker matched too loosely would take its entry for ours.
OUTRAGE_MARKER = "outrage-managed:mcp-server:v1"
OUTRAGE = {"command": "/env/outrage-server", "args": ["--dir", "/p/.outrage"]}
OUTRAGE_MARKED = {"command": OUTRAGE["command"], "args": [OUTRAGE_MARKER, *OUTRAGE["args"]]}


def test_a_marker_is_only_ever_ours():
    assert install.is_server_marker(install.SERVER_MARKER)
    assert install.is_server_marker(f"{install.MARKER}:v2")
    for other in (OUTRAGE_MARKER, install.MARKER, f"x{install.SERVER_MARKER}", "--dir", None):
        assert not install.is_server_marker(other)


def _outrage_project(project: Path) -> None:
    (project / ".mcp.json").write_text(json.dumps({"mcpServers": {"outrage": OUTRAGE}}))
    (project / ".cursor").mkdir()
    (project / ".cursor/mcp.json").write_text(
        json.dumps({"mcpServers": {"outrage": install.cursor_entry(OUTRAGE)}})
    )
    (project / ".codex").mkdir()
    (project / ".codex/config.toml").write_text(
        f'[mcp_servers.outrage]\ncommand = "{OUTRAGE["command"]}"\n'
        f'args = ["{OUTRAGE_MARKER}", "--dir", "/p/.outrage"]\n'
    )


def _outrage_entries(project: Path) -> list:
    codex = tomlkit.parse((project / ".codex/config.toml").read_text()).unwrap()
    return [
        _json(project / ".mcp.json")["mcpServers"].get("outrage"),
        _json(project / ".cursor/mcp.json")["mcpServers"].get("outrage"),
        codex["mcp_servers"].get("outrage"),
    ]


def test_init_and_uninit_leave_another_tools_marked_entry_alone(tmp_path):
    _outrage_project(tmp_path)
    expected = _outrage_entries(tmp_path)

    plan = _init(tmp_path)
    assert [(c.name, c.action) for c in plan.changes] == [("divinatory", "created")] * 3
    assert _outrage_entries(tmp_path) == expected
    assert _actions(_init(tmp_path)) == ["unchanged"] * 3

    plan = install.uninit(tmp_path)
    assert [(c.name, c.action) for c in plan.changes] == [("divinatory", "removed")] * 3
    assert _outrage_entries(tmp_path) == expected


def test_uninit_with_only_another_tools_entry_is_a_no_op(tmp_path):
    _outrage_project(tmp_path)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    assert _actions(install.uninit(tmp_path, force=True)) == ["absent"] * 3
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before


def test_desktop_leaves_another_tools_marked_entry_alone(tmp_path):
    config = tmp_path / "claude_desktop_config.json"
    config.write_text(json.dumps({"mcpServers": {"outrage": OUTRAGE_MARKED}}))

    plan = _desktop(config)
    assert [(c.name, c.action) for c in plan.changes] == [("divinatory", "created")]
    assert _json(config)["mcpServers"] == {"outrage": OUTRAGE_MARKED, "divinatory": MARKED}

    plan = install.desktop_remove(config)
    assert [(c.name, c.action) for c in plan.changes] == [("divinatory", "removed")]
    assert _json(config)["mcpServers"] == {"outrage": OUTRAGE_MARKED}
    assert _actions(install.desktop_remove(config, force=True)) == ["absent"]
