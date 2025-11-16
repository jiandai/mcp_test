#!/bin/bash
# test_math_server_v4.sh
# Simple curl-based test for SSE MCP server

BASE_URL="http://127.0.0.1:8000"

echo "============================================================"
echo "MCP Math Server v4 - SSE Test (Curl-based)"
echo "============================================================"

# Step 1: Get session ID
echo ""
echo "STEP 1: Connecting to SSE endpoint to get session_id..."
echo "------------------------------------------------------------"

SESSION_DATA=$(timeout 2 curl -s -N -H "Accept: text/event-stream" "${BASE_URL}/sse" 2>/dev/null | head -2)
echo "Received:"
echo "$SESSION_DATA"

# Extract session_id
SESSION_ID=$(echo "$SESSION_DATA" | grep "session_id=" | sed 's/.*session_id=\([^&]*\).*/\1/')
echo ""
echo "[OK] Session ID: $SESSION_ID"

# Step 2: Initialize
echo ""
echo "STEP 2: Initialize connection..."
echo "------------------------------------------------------------"

INIT_REQUEST='{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {},
    "clientInfo": {"name": "curl-test", "version": "1.0"}
  }
}'

curl -s -X POST \
  -H "Content-Type: application/json" \
  -d "$INIT_REQUEST" \
  "${BASE_URL}/messages?session_id=${SESSION_ID}"

echo ""

# Step 3: Sendinitialized notification
echo ""
echo "STEP 3: Send initialized notification..."
echo "------------------------------------------------------------"

NOTIF='{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}'

curl -s -X POST \
  -H "Content-Type: application/json" \
  -d "$NOTIF" \
  "${BASE_URL}/messages?session_id=${SESSION_ID}"

echo ""

# Step 4: List tools
echo ""
echo "STEP 4: List available tools..."
echo "------------------------------------------------------------"

LIST_REQUEST='{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/list"
}'

curl -s -X POST \
  -H "Content-Type: application/json" \
  -d "$LIST_REQUEST" \
  "${BASE_URL}/messages?session_id=${SESSION_ID}" | python -m json.tool

# Step 5: Call add_numbers
echo ""
echo "STEP 5: Test add_numbers(10, 25)..."
echo "------------------------------------------------------------"

ADD_REQUEST='{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "add_numbers",
    "arguments": {"a": 10, "b": 25}
  }
}'

curl -s -X POST \
  -H "Content-Type: application/json" \
  -d "$ADD_REQUEST" \
  "${BASE_URL}/messages?session_id=${SESSION_ID}" | python -m json.tool

# Step 6: Call multiply
echo ""
echo "STEP 6: Test multiply(7, 8)..."
echo "------------------------------------------------------------"

MUL_REQUEST='{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "tools/call",
  "params": {
    "name": "multiply",
    "arguments": {"a": 7, "b": 8}
  }
}'

curl -s -X POST \
  -H "Content-Type: application/json" \
  -d "$MUL_REQUEST" \
  "${BASE_URL}/messages?session_id=${SESSION_ID}" | python -m json.tool

# Step 7: Call modulus
echo ""
echo "STEP 7: Test modulus(17, 5)..."
echo "------------------------------------------------------------"

MOD_REQUEST='{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "tools/call",
  "params": {
    "name": "modulus",
    "arguments": {"a": 17, "b": 5}
  }
}'

curl -s -X POST \
  -H "Content-Type: application/json" \
  -d "$MOD_REQUEST" \
  "${BASE_URL}/messages?session_id=${SESSION_ID}" | python -m json.tool

echo ""
echo "============================================================"
echo "Testing Complete!"
echo "============================================================"
