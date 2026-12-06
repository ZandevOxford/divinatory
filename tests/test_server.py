"""The tools driven through the MCP server, in process and over stdio."""

from __future__ import annotations

import os
import sys
from typing import Any

import anyio
import pytest
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.server.mcpserver.exceptions import ToolError

from divinatory import decks, draws
from divinatory.server import build_server

SEED = "d1v1nat10n"


@pytest.fixture(scope="module")
def server():
    return build_server()


def call(server, name: str, **arguments: Any) -> Any:
    """Call a tool and return its structured result, failing on tool errors."""
    result = anyio.run(server.call_tool, name, arguments)
    assert not result.is_error, result.content
    return result.structured_content


def call_expecting_error(server, name: str, **arguments: Any) -> str:
    """Call a tool that should fail, returning the message the caller would see."""
    with pytest.raises(ToolError) as raised:
        anyio.run(server.call_tool, name, arguments)
    return str(raised.value)


def list_tools(server) -> dict[str, Any]:
    return {tool.name: tool for tool in anyio.run(server.list_tools)}


def test_tools_are_registered(server):
    assert set(list_tools(server)) == {
        "secure_seed",
        "secure_random",
        "random",
        "deal",
        "list_decks",
        "cast",
        "interpret",
    }


def test_every_tool_is_described_and_read_only(server):
    for tool in list_tools(server).values():
        assert tool.description, tool.name
        assert tool.annotations.read_only_hint, tool.name


def test_only_the_seeded_tools_are_idempotent(server):
    tools = list_tools(server)
    assert tools["random"].annotations.idempotent_hint
    assert tools["deal"].annotations.idempotent_hint
    assert not tools["secure_seed"].annotations.idempotent_hint
    assert not tools["secure_random"].annotations.idempotent_hint


def test_schemas_offer_each_tool_only_its_kinds(server):
    tools = list_tools(server)
    assert tools["secure_random"].input_schema["properties"]["kind"]["enum"] == list(
        draws.SECURE_KINDS
    )
    assert tools["random"].input_schema["properties"]["kind"]["enum"] == list(draws.STREAM_KINDS)


def test_schemas_tell_clients_that_arguments_are_fixed(server):
    for tool in list_tools(server).values():
        assert tool.input_schema.get("additionalProperties") is False, tool.name


def test_unknown_arguments_are_rejected(server):
    """Guards a reach into the SDK; see server._forbid_unknown_arguments.

    Failing means the server has quietly gone back to dropping arguments it
    does not know, so that a misspelling gets an answer to a different question.
    """
    message = call_expecting_error(server, "secure_random", kind="integer", low=1, hgh=6)
    assert "hgh" in message


@pytest.mark.parametrize(
    "arguments",
    [
        {"kind": "integer", "low": True, "high": 6},
        {"kind": "integer", "low": 1, "high": 6, "count": True},
        {"kind": "choice", "items": [1, 2], "weights": [True, 1]},
    ],
)
def test_booleans_are_not_numbers(server, arguments):
    call_expecting_error(server, "random", seed=SEED, **arguments)


def test_secure_seed(server):
    seed = call(server, "secure_seed")["seed"]
    assert len(seed) == 32
    assert call(server, "random", seed=seed, kind="float")["algorithm"] == "v1"


def test_secure_random(server):
    result = call(server, "secure_random", kind="integer", low=1, high=6, count=10)
    assert len(result["values"]) == 10


def test_random_matches_the_request_layer(server):
    arguments = {"kind": "choice", "items": ["a", "b"], "weights": [1, 3], "count": 5}
    assert call(server, "random", seed=SEED, offset=2, **arguments) == draws.seeded_random(
        SEED, offset=2, **arguments
    )


def test_deal_matches_the_request_layer(server):
    assert call(server, "deal", seed=SEED, low=1, high=10, count=4) == draws.deal(
        SEED, low=1, high=10, count=4
    )


def test_large_integers_go_in_and_out_as_strings(server):
    result = call(server, "random", seed=SEED, kind="integer", low="0", high=str(2**64), count=2)
    assert result["values"] == ["2717110248091310584", "8055982433325668191"]


def test_integer_arguments_are_published_as_digit_strings(server):
    """A client told an integer is allowed may round a long digit string to a number."""
    for name in ("random", "deal"):
        properties = list_tools(server)[name].input_schema["properties"]
        assert properties["offset"]["type"] == "string", name
        assert properties["offset"]["default"] == "0", name
        for bound in ("low", "high"):
            assert "integer" not in str(properties[bound]), (name, bound)


def test_offsets_are_published_as_unsigned(server):
    """An offset counts from 0, so the schema offers no minus sign; a bound may be negative."""
    for name in ("random", "deal", "cast"):
        properties = list_tools(server)[name].input_schema["properties"]
        assert properties["offset"]["pattern"] == "^[0-9]+$", name
    assert "^-?[0-9]+$" in str(list_tools(server)["random"].input_schema["properties"]["low"])


def test_small_integers_are_still_accepted(server):
    assert call(server, "random", seed=SEED, kind="integer", low=1, high=6, offset=3) == call(
        server, "random", seed=SEED, kind="integer", low="1", high="6", offset="3"
    )


def test_an_unsafe_integer_is_refused(server):
    message = call_expecting_error(server, "random", seed=SEED, kind="float", offset=2**53)
    assert "string of decimal digits" in message


def test_an_error_is_a_sentence(server):
    message = call_expecting_error(server, "deal", seed=SEED, offset=8, count=4, low=1, high=10)
    assert "take a new seed" in message
    assert "DivinationError" not in message


def test_the_count_limit_is_in_the_schema(server):
    count = list_tools(server)["random"].input_schema["properties"]["count"]
    assert count["maximum"] == draws.MAX_COUNT
    call_expecting_error(server, "random", seed=SEED, kind="float", count=draws.MAX_COUNT + 1)


def test_the_server_over_stdio():
    """End to end: the server as a process, spoken to by the SDK's own client."""
    environment = dict(os.environ)
    if not os.environ.get("DIVINATORY_TEST_INSTALLED"):
        source = os.path.join(os.path.dirname(os.path.dirname(__file__)), "src")
        environment["PYTHONPATH"] = os.pathsep.join(
            [source, *filter(None, [environment.get("PYTHONPATH")])]
        )
    parameters = StdioServerParameters(
        command=sys.executable, args=["-m", "divinatory"], env=environment
    )

    async def drive():
        async with stdio_client(parameters) as (reading, writing):
            async with ClientSession(reading, writing) as session:
                await session.initialize()
                tools = await session.list_tools()
                seed = (await session.call_tool("secure_seed", {})).structured_content["seed"]
                first = await session.call_tool(
                    "deal", {"seed": seed, "items": list("abcdef"), "count": 3}
                )
                rest = await session.call_tool(
                    "deal",
                    {
                        "seed": seed,
                        "items": list("abcdef"),
                        "offset": first.structured_content["next_offset"],
                        "count": 3,
                    },
                )
                failed = await session.call_tool("random", {"seed": seed, "kind": "integer"})
                return tools, first, rest, failed

    tools, first, rest, failed = anyio.run(drive)
    assert {tool.name for tool in tools.tools} == {
        "secure_seed",
        "secure_random",
        "random",
        "deal",
        "list_decks",
        "cast",
        "interpret",
    }
    dealt = first.structured_content["values"] + rest.structured_content["values"]
    assert sorted(dealt) == list("abcdef")
    assert rest.structured_content["remaining"] == 0
    assert failed.is_error
    assert "low is required" in failed.content[0].text


def test_deal_from_a_builtin_deck_matches_the_request_layer(server):
    assert call(server, "deal", seed=SEED, deck="tarot", count=3) == draws.deal(
        SEED, deck="tarot", count=3
    )


def test_schemas_name_the_builtin_decks(server):
    tools = list_tools(server)
    for name in ("deal", "random", "secure_random", "list_decks"):
        schema = tools[name].input_schema["properties"]["deck"]
        names = next(option["enum"] for option in schema["anyOf"] if "enum" in option)
        assert names == list(decks.builtin()), name


def test_list_decks(server):
    listed = call(server, "list_decks")["decks"]
    assert [deck["id"] for deck in listed] == list(decks.builtin())
    assert all(deck.get("items") is None for deck in listed)
    (tarot,) = call(server, "list_decks", deck="tarot")["decks"]
    assert len(tarot["items"]) == tarot["size"] == 78
    assert tools_idempotent(server, "list_decks")


def tools_idempotent(server, name) -> bool:
    return list_tools(server)[name].annotations.idempotent_hint


def test_an_unknown_deck_is_refused(server):
    call_expecting_error(server, "deal", seed=SEED, deck="ogham")


def test_cast_matches_the_request_layer(server):
    assert call(server, "cast", seed=SEED, method="iching-yarrow", count=2) == draws.cast(
        SEED, "iching-yarrow", count=2
    )


def test_cast_offers_only_its_methods(server):
    schema = list_tools(server)["cast"].input_schema["properties"]
    assert schema["method"]["enum"] == ["iching-yarrow", "iching-coins", "geomancy"]
    assert schema["count"]["maximum"] == draws.MAX_CASTS


def test_dice_match_the_request_layer(server):
    arguments = {"kind": "dice", "dice": "3d6 + 10", "count": 3}
    result = call(server, "random", seed=SEED, **arguments)
    assert result == draws.seeded_random(SEED, **arguments)
    assert result["total"] == sum(value["total"] for value in result["values"])


def test_total_is_left_out_for_other_kinds(server):
    assert "total" not in call(server, "random", seed=SEED, kind="float")
    assert "total" not in call(server, "secure_random", kind="float")
    assert "total" in call(server, "secure_random", kind="dice", dice="d%")
