import os
from mcp.server.fastmcp import FastMCP

# Configure SSE transport host/port via environment variables
os.environ["MCP_SSE_HOST"] = "127.0.0.1"
os.environ["MCP_SSE_PORT"] = "8000"

mcp = FastMCP("math-server")

@mcp.tool()
async def add_numbers(a: int, b: int) -> int:
    """Add two integers together."""
    return a + b

@mcp.tool()
async def multiply(a: int, b: int) -> int:
    """Multiply two integers together."""
    return a * b

if __name__ == "__main__":
    # Run with SSE transport for HTTP support
    print("Starting MCP server with SSE transport on http://127.0.0.1:8000")
    mcp.run(transport="sse")

