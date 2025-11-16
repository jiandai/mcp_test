import subprocess
import json

def send_request(proc, request):
    """Send a JSON-RPC request and return the response."""
    proc.stdin.write(json.dumps(request) + "\n")
    proc.stdin.flush()
    return json.loads(proc.stdout.readline())


# Start the MCP server as a subprocess
proc = subprocess.Popen(
    ["c:/Users/daij12/Work/mcp/myvenv/Scripts/python", "math_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)

# Step 1: Send initialize request
init_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {
            "name": "test-client",
            "version": "1.0.0"
        }
    }
}


# Step 2: Read initialize response
init_response = send_request(proc, init_request)
print(f"Init response:\n >>>>{init_response}<<<<")

# Step 3: Send initialized notification
initialized_notification = {
    "jsonrpc": "2.0",
    "method": "notifications/initialized"
}
proc.stdin.write(json.dumps(initialized_notification) + "\n")
proc.stdin.flush()


# Step 3.5: List tools
list_request = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
}

list_response = send_request(proc, list_request)
print(f"Tool list:\n >>>>{list_response}<<<<")




# Step 4: Now we can send tool calls
request = {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
        "name": "add_numbers",
        "arguments": {"a": 10, "b": 32}
    }
}
response = send_request(proc, request)
print(f"Response:\n >>>>{response}<<<<")
