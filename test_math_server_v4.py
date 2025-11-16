#!/usr/bin/env python3
# test_math_server_v4.py
# SSE-based MCP client to test math_server_v4.py
# Requirements: pip install requests

import requests
import json
import threading
import time
import sys
from urllib.parse import urlparse, parse_qs

BASE_URL = "http://127.0.0.1:8000"
session_id = None
responses = {}
response_event = threading.Event()
sse_connected = threading.Event()

def sse_listener():
    """Background thread to listen for SSE events."""
    global session_id

    try:
        print("Connecting to SSE endpoint...")
        # Disable buffering for SSE
        headers = {'Accept': 'text/event-stream', 'Cache-Control': 'no-cache'}
        response = requests.get(f"{BASE_URL}/sse", stream=True, timeout=30, headers=headers)
        print(f"DEBUG: Response status: {response.status_code}")

        # Extract session_id from response headers or URL
        # The SSE connection URL may include the session_id
        if 'X-Session-Id' in response.headers:
            session_id = response.headers['X-Session-Id']

        # Parse session_id from redirect or initial response
        if not session_id and response.url != f"{BASE_URL}/sse":
            parsed = urlparse(response.url)
            params = parse_qs(parsed.query)
            if 'session_id' in params:
                session_id = params['session_id'][0]

        # If still no session_id, try reading first event
        if not session_id:
            # Read first line to get session_id from endpoint event
            for line in response.iter_lines(decode_unicode=True):
                if line and line.startswith('data:'):
                    try:
                        data = json.loads(line[5:].strip())
                        if 'session_id' in data:
                            session_id = data['session_id']
                            break
                    except:
                        pass
                if session_id:
                    break

        print(f"[OK] SSE connected (session_id: {session_id or 'pending'})")
        sse_connected.set()

        # Continue listening for messages - use raw content to avoid buffering
        buffer = ""
        current_event = None
        line_buffer = b""

        for chunk in response.iter_content(chunk_size=1):
            if not chunk:
                continue

            line_buffer += chunk

            # Process complete lines
            if chunk == b'\n':
                line = line_buffer.decode('utf-8').strip()
                line_buffer = b""

                if not line:  # Empty line marks end of event
                    if buffer:
                        try:
                            message = json.loads(buffer)
                            print(f"\n[RX] Received: {json.dumps(message, indent=2)}")

                            # Store response by ID
                            if 'id' in message:
                                responses[message['id']] = message
                                response_event.set()
                        except json.JSONDecodeError:
                            pass  # Not JSON data
                        buffer = ""
                    current_event = None
                    continue

                print(f"DEBUG: Received line: {repr(line[:100])}")

                if line.startswith('event:'):
                    current_event = line[6:].strip()
                    print(f"DEBUG: Event type: {current_event}")
                elif line.startswith('data:'):
                    data_line = line[5:].strip()
                    print(f"DEBUG: Data: {data_line[:100]}")

                    # Handle 'endpoint' event with session_id
                    if current_event == 'endpoint':
                        if 'session_id=' in data_line:
                            session_id = data_line.split('session_id=')[1].split('&')[0]
                            print(f"[OK] Session ID: {session_id}")
                            sse_connected.set()
                        current_event = None
                        continue

                    buffer += data_line

    except requests.exceptions.RequestException as e:
        print(f"[X] SSE connection error: {e}")
    except Exception as e:
        print(f"[X] Unexpected error in SSE listener: {e}")
        import traceback
        traceback.print_exc()

def send_message(message):
    """Send a JSON-RPC message to the server."""
    global session_id

    # Wait for SSE connection
    if not sse_connected.wait(timeout=5):
        print("[X] SSE connection timeout")
        return None

    # Wait a bit for session_id if not yet available
    max_wait = 10
    waited = 0
    while not session_id and waited < max_wait:
        time.sleep(0.1)
        waited += 0.1

    if not session_id:
        print("[!] Warning: No session_id yet, sending without it...")
        url = f"{BASE_URL}/messages"
    else:
        url = f"{BASE_URL}/messages?session_id={session_id}"

    try:
        headers = {"Content-Type": "application/json"}
        print(f"\n[TX] Sending: {json.dumps(message, indent=2)}")

        resp = requests.post(url, headers=headers, json=message, timeout=10)

        # For notifications, there's no response
        if 'id' not in message:
            return None

        # Wait for response via SSE
        msg_id = message['id']
        timeout = 10
        start_time = time.time()

        while time.time() - start_time < timeout:
            if msg_id in responses:
                return responses[msg_id]
            response_event.wait(timeout=0.5)
            response_event.clear()

        print(f"[!] Timeout waiting for response to message {msg_id}")
        return None

    except requests.exceptions.RequestException as e:
        print(f"[X] Error sending message: {e}")
        return None

def main():
    print("=" * 60)
    print("MCP Math Server v4 - SSE Test Client")
    print("=" * 60)

    # Start SSE listener in background
    listener_thread = threading.Thread(target=sse_listener, daemon=True)
    listener_thread.start()

    # Give SSE time to connect
    time.sleep(1)

    # Step 1: Initialize
    print("\n" + "-" * 60)
    print("STEP 1: Initialize Connection")
    print("-" * 60)

    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client-v4",
                "version": "1.0.0"
            }
        }
    }

    init_response = send_message(init_request)
    if init_response:
        print(f"[OK] Initialized successfully")
    else:
        print("[X] Initialization failed")
        sys.exit(1)

    # Step 2: Send initialized notification
    print("\n" + "-" * 60)
    print("STEP 2: Send Initialized Notification")
    print("-" * 60)

    initialized_notification = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }
    send_message(initialized_notification)
    time.sleep(0.5)

    # Step 3: List tools
    print("\n" + "-" * 60)
    print("STEP 3: List Available Tools")
    print("-" * 60)

    list_request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list"
    }

    list_response = send_message(list_request)
    if list_response and 'result' in list_response:
        print(f"[OK] Available tools: {len(list_response['result'].get('tools', []))}")
        for tool in list_response['result'].get('tools', []):
            print(f"  - {tool['name']}: {tool.get('description', 'No description')}")

    # Step 4: Test add_numbers
    print("\n" + "-" * 60)
    print("STEP 4: Test add_numbers(10, 25)")
    print("-" * 60)

    add_request = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "add_numbers",
            "arguments": {"a": 10, "b": 25}
        }
    }

    add_response = send_message(add_request)
    if add_response:
        result = add_response.get('result', {})
        print(f"[OK] Result: 10 + 25 = {result}")

    # Step 5: Test multiply
    print("\n" + "-" * 60)
    print("STEP 5: Test multiply(7, 8)")
    print("-" * 60)

    multiply_request = {
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {
            "name": "multiply",
            "arguments": {"a": 7, "b": 8}
        }
    }

    multiply_response = send_message(multiply_request)
    if multiply_response:
        result = multiply_response.get('result', {})
        print(f"[OK] Result: 7 × 8 = {result}")

    # Step 6: Test modulus
    print("\n" + "-" * 60)
    print("STEP 6: Test modulus(17, 5)")
    print("-" * 60)

    modulus_request = {
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/call",
        "params": {
            "name": "modulus",
            "arguments": {"a": 17, "b": 5}
        }
    }

    modulus_response = send_message(modulus_request)
    if modulus_response:
        result = modulus_response.get('result', {})
        print(f"[OK] Result: 17 % 5 = {result}")

    print("\n" + "=" * 60)
    print("Testing Complete!")
    print("=" * 60)

    # Keep alive to see any remaining messages
    time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[!] Test interrupted by user")
        sys.exit(0)
