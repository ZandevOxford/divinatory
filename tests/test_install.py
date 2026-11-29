"""``init`` and ``uninit``: the server entries in each harness's configuration."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import tomlkit

from mcp_divination import install
from mcp_divination.cli import main as cli_main
from mcp_divination.errors import DivinationError
from mcp_divination.server import main as server_main

COMMAND = ["/env/bin/mcp-divination-server"]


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
    assert _json(tmp_path / ".mcp.json") == {"mcpServers": {"divination": entry}}
    assert _json(tmp_path / ".cursor/mcp.json") == {
        "mcpServers": {"divination": {"type": "stdio", **entry}}
    }
    codex = tomlkit.parse((tmp_path / ".codex/config.toml").read_text()).unwrap()
    assert codex == {
        "mcp_servers": {"divination": {"command": COMMAND[0], "args": [install.SERVER_MARKER]}}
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
                    "divination": {"command": "/old", "args": ["--extra"], "env": {"A": "1"}},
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
    assert claude["mcpServers"]["divination"] == {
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
    install.init(tmp_path, command=["/py", "-m", "mcp_divination"])
    _init(tmp_path)
    assert _json(tmp_path / ".mcp.json")["mcpServers"]["divination"]["args"] == []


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
    claude["mcpServers"]["divination"]["env"] = {"A": "1"}
    (tmp_path / ".mcp.json").write_text(json.dumps(claude))
    codex = tmp_path / ".codex/config.toml"
    codex.write_text(
        codex.read_text() + '\n[mcp_servers.divination.tools.x]\napproval_mode = "a"\n'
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
    assert "divination" in _json(tmp_path / ".mcp.json")["mcpServers"]


def test_the_command_line_reports_and_refuses(tmp_path, capsys):
    assert cli_main(["init", "--project-dir", str(tmp_path)]) == 0
    assert "created" in capsys.readouterr().out
    (tmp_path / ".mcp.json").write_text('{"mcpServers": {"divination": {"command": "c", "x": 1}}}')
    assert cli_main(["uninit", "--project-dir", str(tmp_path)]) == 1
    err = capsys.readouterr().err
    assert "'x'" in err and "--force" in err


def test_the_launch_command_names_this_environment():
    command = install.launch_command()
    assert Path(command[0]).is_absolute()


def test_the_server_ignores_its_marker(monkeypatch):
    ran = []
    monkeypatch.setattr(
        "mcp_divination.server.build_server",
        lambda: type("S", (), {"run": lambda self, transport: ran.append(transport)})(),
    )
    assert server_main([install.SERVER_MARKER]) == 0
    assert ran == ["stdio"]
