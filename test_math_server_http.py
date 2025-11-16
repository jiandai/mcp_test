import requests
import json
import sseclient  # pip install sseclient-py
import threading
import time
from urllib.parse import parse_qs, urlparse

BASE_URL = "http://127.0.0.1:8000"
session_id = None
responses = {}

def send_request(request):
    """Send a JSON-RPC request and return the response."""
    headers = {"Content-Type": "application/json"}
    try:
        resp = requests.post(URL, headers=headers, data=json.dumps(request), timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return None

# 1. Initialize
initialize_req = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "demo-http-client", "version": "0.1.0"}
    }
}
print(">>> Sending initialize")
init_response = send_request(initialize_req)
print("<<<", init_response)

if not init_response:
    print("Failed to initialize. Make sure the server is running.")
    exit(1)

# 1.5. Send initialized notification (required by MCP protocol)
initialized_notification = {
    "jsonrpc": "2.0",
    "method": "notifications/initialized"
}
print("\n>>> Sending notifications/initialized")
# Note: notifications don't expect a response
requests.post(URL, headers={"Content-Type": "application/json"},
              data=json.dumps(initialized_notification), timeout=5)

# 2. List tools
tools_req = {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
print("\n>>> Sending tools/list")
print("<<<", json.dumps(send_request(tools_req), indent=2))

# 3. Call add_numbers
call_req = {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
        "name": "add_numbers",
        "arguments": {"a": 10, "b": 20}
    }
}
print("\n>>> Sending tools/call add_numbers")
add_result = send_request(call_req)
print("<<<", json.dumps(add_result, indent=2) if add_result else "No response")

# 4. Call multiply
call_req2 = {
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
        "name": "multiply",
        "arguments": {"a": 6, "b": 9}
    }
}
print("\n>>> Sending tools/call multiply")
multiply_result = send_request(call_req2)
print("<<<", json.dumps(multiply_result, indent=2) if multiply_result else "No response")

