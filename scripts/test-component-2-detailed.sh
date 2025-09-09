#!/bin/bash

echo "=== COMPONENT 2 DETAILED DIAGNOSTICS ==="
echo "Timestamp: $(date)"
echo

# Load environment variables
if [ -f "../.env" ]; then
    export $(cat "../.env" | grep -v '^#' | xargs)
fi

# Configuration
N8N_BASE_URL="${N8N_BASE_URL:-http://localhost:5678}"
WEBHOOK_URL="$N8N_BASE_URL/webhook/component2/pdf-extractor"
API_URL="$N8N_BASE_URL/api/v1"

echo "🔧 Configuration:"
echo "N8N Base URL: $N8N_BASE_URL"
echo "Webhook URL: $WEBHOOK_URL"
echo "API URL: $API_URL"
echo

# Test 1: Check N8N API connectivity
echo "📡 Test 1: N8N API Connectivity"
API_RESPONSE=$(curl -s -w "HTTPSTATUS:%{http_code}" "$API_URL/workflows" 2>/dev/null)
HTTP_STATUS=$(echo $API_RESPONSE | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
RESPONSE_BODY=$(echo $API_RESPONSE | sed -e 's/HTTPSTATUS:.*//g')

if [ "$HTTP_STATUS" -eq 200 ]; then
    echo "✅ N8N API accessible"
    WORKFLOW_COUNT=$(echo "$RESPONSE_BODY" | jq '.data | length' 2>/dev/null || echo "N/A")
    echo "   Total workflows: $WORKFLOW_COUNT"
else
    echo "❌ N8N API not accessible (Status: $HTTP_STATUS)"
    echo "   Response: $RESPONSE_BODY"
fi
echo

# Test 2: Find Component 2 workflow
echo "📋 Test 2: Component 2 Workflow Status"
if [ "$HTTP_STATUS" -eq 200 ]; then
    COMPONENT2_WORKFLOW=$(echo "$RESPONSE_BODY" | jq -r '.data[] | select(.name | contains("Component 2")) | {id, name, active}')
    
    if [ -n "$COMPONENT2_WORKFLOW" ] && [ "$COMPONENT2_WORKFLOW" != "null" ]; then
        echo "✅ Component 2 workflow found:"
        echo "$COMPONENT2_WORKFLOW" | jq .
        
        # Extract workflow ID and status
        WORKFLOW_ID=$(echo "$COMPONENT2_WORKFLOW" | jq -r '.id')
        IS_ACTIVE=$(echo "$COMPONENT2_WORKFLOW" | jq -r '.active')
        
        echo "   Workflow ID: $WORKFLOW_ID"
        echo "   Is Active: $IS_ACTIVE"
    else
        echo "❌ Component 2 workflow not found"
        echo "   Available workflows:"
        echo "$RESPONSE_BODY" | jq -r '.data[].name' | sed 's/^/     - /'
    fi
else
    echo "⚠️  Skipping workflow check (API not accessible)"
fi
echo

# Test 3: Test webhook endpoint with debug payload
echo "🎯 Test 3: Webhook Debug Test"
echo "Testing: $WEBHOOK_URL"

DEBUG_PAYLOAD='{"debug": true}'
echo "Debug payload: $DEBUG_PAYLOAD"

WEBHOOK_RESPONSE=$(curl -s -w "HTTPSTATUS:%{http_code}" \
    -X POST \
    -H "Content-Type: application/json" \
    -d "$DEBUG_PAYLOAD" \
    "$WEBHOOK_URL" 2>/dev/null)

WEBHOOK_HTTP_STATUS=$(echo $WEBHOOK_RESPONSE | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
WEBHOOK_RESPONSE_BODY=$(echo $WEBHOOK_RESPONSE | sed -e 's/HTTPSTATUS:.*//g')

echo "HTTP Status: $WEBHOOK_HTTP_STATUS"

if [ "$WEBHOOK_HTTP_STATUS" -eq 200 ]; then
    echo "✅ Webhook responding successfully"
    echo "Response:"
    echo "$WEBHOOK_RESPONSE_BODY" | jq . 2>/dev/null || echo "$WEBHOOK_RESPONSE_BODY"
elif [ "$WEBHOOK_HTTP_STATUS" -eq 404 ]; then
    echo "❌ Webhook not found (404)"
    echo "This indicates the webhook is not properly registered"
    echo "Response: $WEBHOOK_RESPONSE_BODY"
else
    echo "⚠️  Webhook returned status $WEBHOOK_HTTP_STATUS"
    echo "Response: $WEBHOOK_RESPONSE_BODY"
fi
echo

# Test 4: Alternative webhook paths
echo "🔍 Test 4: Alternative Webhook Paths"
ALTERNATIVE_PATHS=(
    "/webhook-test/component2/pdf-extractor"
    "/test-webhook/component2/pdf-extractor"
    "/component2-pdf-extractor"
)

for ALT_PATH in "${ALTERNATIVE_PATHS[@]}"; do
    ALT_URL="$N8N_BASE_URL$ALT_PATH"
    echo "Testing: $ALT_URL"
    
    ALT_RESPONSE=$(curl -s -w "HTTPSTATUS:%{http_code}" \
        -X POST \
        -H "Content-Type: application/json" \
        -d "$DEBUG_PAYLOAD" \
        "$ALT_URL" 2>/dev/null)
    
    ALT_HTTP_STATUS=$(echo $ALT_RESPONSE | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
    
    if [ "$ALT_HTTP_STATUS" -eq 200 ]; then
        echo "✅ Alternative path working: $ALT_PATH"
    else
        echo "❌ Status $ALT_HTTP_STATUS for $ALT_PATH"
    fi
done
echo

# Test 5: Mock PDF test
echo "📄 Test 5: Mock PDF Test"
if [ "$WEBHOOK_HTTP_STATUS" -eq 200 ]; then
    echo "Testing with month/year parameters..."
    
    MOCK_PAYLOAD='{"month": "Janeiro", "year": "2021"}'
    echo "Mock payload: $MOCK_PAYLOAD"
    
    MOCK_RESPONSE=$(curl -s -w "HTTPSTATUS:%{http_code}" \
        -X POST \
        -H "Content-Type: application/json" \
        -d "$MOCK_PAYLOAD" \
        "$WEBHOOK_URL" 2>/dev/null)
    
    MOCK_HTTP_STATUS=$(echo $MOCK_RESPONSE | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
    MOCK_RESPONSE_BODY=$(echo $MOCK_RESPONSE | sed -e 's/HTTPSTATUS:.*//g')
    
    if [ "$MOCK_HTTP_STATUS" -eq 200 ]; then
        echo "✅ Mock PDF test successful"
        echo "Transactions extracted:"
        echo "$MOCK_RESPONSE_BODY" | jq '.transactions | length' 2>/dev/null || echo "Unable to parse response"
        echo "$MOCK_RESPONSE_BODY" | jq '.summary' 2>/dev/null || echo "Summary not available"
    else
        echo "❌ Mock PDF test failed (Status: $MOCK_HTTP_STATUS)"
        echo "Response: $MOCK_RESPONSE_BODY"
    fi
else
    echo "⚠️  Skipping mock test (webhook not accessible)"
fi
echo

# Summary and recommendations
echo "📊 SUMMARY & RECOMMENDATIONS"
echo "================================"

if [ "$WEBHOOK_HTTP_STATUS" -eq 200 ]; then
    echo "✅ Component 2 is working correctly"
    echo "   - Webhook endpoint is accessible"
    echo "   - Debug mode functioning"
    echo "   - Ready for production testing"
elif [ "$WEBHOOK_HTTP_STATUS" -eq 404 ]; then
    echo "❌ Component 2 has webhook registration issues"
    echo "   Recommended actions:"
    echo "   1. Check if workflow is truly active in N8N UI"
    echo "   2. Restart the workflow (deactivate → activate)"
    echo "   3. Verify webhook path configuration in the workflow"
    echo "   4. Check N8N logs for webhook registration errors"
else
    echo "⚠️  Component 2 has connectivity issues"
    echo "   - Check N8N server status"
    echo "   - Verify network connectivity"
    echo "   - Check firewall/proxy settings"
fi

echo
echo "=== DIAGNOSTICS COMPLETE ==="