import asyncio
import sys
from pathlib import Path
import pytest
from mcp.types import TextContent

# Add the parent directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from math_server_v3 import list_tools, call_tool

@pytest.mark.asyncio
async def test_list_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert {"add_numbers", "multiply"} <= names

@pytest.mark.asyncio
@pytest.mark.parametrize(
    "name,args,expected",
    [
        ("add_numbers", {"a": 2, "b": 3}, "5"),
        ("multiply", {"a": 4, "b": 5}, "20"),
    ],
)
async def test_call_tool(name, args, expected):
    out = await call_tool(name, args)
    assert isinstance(out, list) and len(out) == 1
    assert isinstance(out[0], TextContent)
    assert out[0].text == expected

@pytest.mark.asyncio
async def test_call_tool_unknown():
    with pytest.raises(ValueError):
        await call_tool("nope", {"a": 1, "b": 2})
