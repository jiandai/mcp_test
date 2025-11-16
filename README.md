## Server and Test Scripts

| Server Script | Test Script | Status |
|--------------|-------------|--------|
| math_server.py / math_server_v2.py | test_math_server.py | ✅ Passed |
| math_server_http.py | test_math_server_http.py | ❌ FAILED |
| math_server_v3.py | tests/test_math_server_v3.py | ✅ Passed |
| math_server_v4.py | test_math_server_v4.sh | ⚠️ Partial |


## Server and Transport Types

| Server              | Transport                  | Test Status | Notes |
|---------------------|----------------------------|-------------|-------|
| math_server.py      | STDIO (transport="stdio")  | ✅ Passed    | FastMCP with stdio |
| math_server_v2.py   | STDIO (transport="stdio")  | ✅ Passed    | FastMCP with stdio |
| math_server_v3.py   | STDIO (stdio_server())     | ✅ Passed    | Low-level MCP server |
| math_server_http.py | SSE/HTTP (transport="sse") | ❌ Failed    | Incorrect test approach |
| math_server_v4.py   | SSE/HTTP (transport="sse") | ⚠️ Partial   | Server works, Python SSE client has buffering issues |

## Notes

### SSE Transport (math_server_v4.py)
- **Server**: ✅ Works correctly - confirmed with curl
- **Python test client**: ❌ Has buffering issues with `requests` library on Windows
- **Bash test**: ✅ Works but only shows session establishment (responses come via SSE stream)
- **Recommendation**: Use proper MCP client libraries for SSE connections

### Why SSE is Complex
SSE transport requires **bidirectional communication**:
1. Client → Server: HTTP POST to `/messages?session_id=xxx`
2. Server → Client: Responses via **SSE event stream** (not HTTP responses)

This means you need:
- Background thread listening to SSE stream for responses
- Separate thread sending POST requests
- Session management

**For production use, use MCP client libraries rather than manual SSE handling.**