# math_server_v4.py
# SSE-based MCP server for math operations
# Requirements: pip install mcp

import os
from mcp.server.fastmcp import FastMCP

# Configure SSE transport
os.environ["MCP_SSE_HOST"] = "127.0.0.1"
os.environ["MCP_SSE_PORT"] = "8001"

# Create MCP server
mcp = FastMCP("math-server-v4")

@mcp.tool()
async def add_numbers(a: int, b: int) -> int:
    """Add two integers together."""
    return a + b

@mcp.tool()
async def multiply(a: int, b: int) -> int:
    """Multiply two integers together."""
    return a * b

@mcp.tool()
async def modulus(a: int, b: int) -> int:
    """Calculate the remainder of a divided by b (a % b)."""
    if b == 0:
        raise ValueError("Cannot calculate modulus with divisor of 0")
    return a % b

if __name__ == "__main__":
    print(f"Starting MCP Math Server v4 with SSE transport")
    print(f"Server running on http://{os.environ['MCP_SSE_HOST']}:{os.environ['MCP_SSE_PORT']}")
    print(f"SSE endpoint: http://{os.environ['MCP_SSE_HOST']}:{os.environ['MCP_SSE_PORT']}/sse")
    print(f"Messages endpoint: http://{os.environ['MCP_SSE_HOST']}:{os.environ['MCP_SSE_PORT']}/messages")
    print("Press CTRL+C to stop")

    mcp.run(transport="sse")
