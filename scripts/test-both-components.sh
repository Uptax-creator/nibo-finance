#!/bin/bash

echo "=== TESTE DOS DOIS COMPONENTES N8N ==="
echo "======================================"
echo

# URLs dos webhooks
WEBHOOK1="https://primary-production-56785.up.railway.app/webhook/component2/pdf-gemini-final"
WEBHOOK2="https://primary-production-56785.up.railway.app/webhook/component2/pdf-gemini_analyze_document"

echo "🧪 Testando Component 2 - HTTP Request (Primeiro componente)"
echo "URL: $WEBHOOK1"
echo "-------------------------------------------------------------"

# Test 1: Debug Mode - Component 1
echo -n "Debug mode: "
RESPONSE1=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK1" \
  -H "Content-Type: application/json" \
  -d '{"debug": true}' \
  --max-time 10)

HTTP_CODE1=$(echo "$RESPONSE1" | tail -c 4)
BODY1=$(echo "$RESPONSE1" | head -c -4)

echo "HTTP $HTTP_CODE1"
if [ "$HTTP_CODE1" = "200" ]; then
  echo "✅ Response: $BODY1" | head -c 200
else
  echo "❌ Response: $BODY1"
fi
echo
echo

# Test 2: Mock Data - Component 1
echo -n "Mock data mode: "
RESPONSE1_MOCK=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK1" \
  -H "Content-Type: application/json" \
  -d '{"month": "Janeiro", "year": "2021", "accountId": "teste-123"}' \
  --max-time 10)

HTTP_CODE1_MOCK=$(echo "$RESPONSE1_MOCK" | tail -c 4)
BODY1_MOCK=$(echo "$RESPONSE1_MOCK" | head -c -4)

echo "HTTP $HTTP_CODE1_MOCK"
if [ "$HTTP_CODE1_MOCK" = "200" ]; then
  echo "✅ Response: $BODY1_MOCK" | head -c 200
else
  echo "❌ Response: $BODY1_MOCK"
fi
echo
echo

echo "🧪 Testando Component 2 - Native Gemini (Segundo componente)"
echo "URL: $WEBHOOK2"
echo "------------------------------------------------------------"

# Test 1: Debug Mode - Component 2
echo -n "Debug mode: "
RESPONSE2=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK2" \
  -H "Content-Type: application/json" \
  -d '{"debug": true}' \
  --max-time 10)

HTTP_CODE2=$(echo "$RESPONSE2" | tail -c 4)
BODY2=$(echo "$RESPONSE2" | head -c -4)

echo "HTTP $HTTP_CODE2"
if [ "$HTTP_CODE2" = "200" ]; then
  echo "✅ Response: $BODY2" | head -c 200
else
  echo "❌ Response: $BODY2"
fi
echo
echo

# Test 2: Mock Data - Component 2
echo -n "Mock data mode: "
RESPONSE2_MOCK=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK2" \
  -H "Content-Type: application/json" \
  -d '{"month": "Janeiro", "year": "2021", "accountId": "teste-456"}' \
  --max-time 10)

HTTP_CODE2_MOCK=$(echo "$RESPONSE2_MOCK" | tail -c 4)
BODY2_MOCK=$(echo "$RESPONSE2_MOCK" | head -c -4)

echo "HTTP $HTTP_CODE2_MOCK"
if [ "$HTTP_CODE2_MOCK" = "200" ]; then
  echo "✅ Response: $BODY2_MOCK" | head -c 200
else
  echo "❌ Response: $BODY2_MOCK"
fi
echo
echo

echo "📊 RESUMO:"
echo "=========="
echo "Component 1 (HTTP Request):"
echo "  Debug: HTTP $HTTP_CODE1"
echo "  Mock: HTTP $HTTP_CODE1_MOCK"
echo
echo "Component 2 (Native Gemini):"
echo "  Debug: HTTP $HTTP_CODE2" 
echo "  Mock: HTTP $HTTP_CODE2_MOCK"
echo

# Recomendação
if [ "$HTTP_CODE2" = "200" ] || [ "$HTTP_CODE2_MOCK" = "200" ]; then
    echo "🎯 RECOMENDAÇÃO: Use o Component 2 (Native Gemini) - está funcionando!"
    echo "   URL: $WEBHOOK2"
elif [ "$HTTP_CODE1" = "200" ] || [ "$HTTP_CODE1_MOCK" = "200" ]; then
    echo "🎯 RECOMENDAÇÃO: Use o Component 1 (HTTP Request) - está funcionando!"
    echo "   URL: $WEBHOOK1"
else
    echo "⚠️  ATENÇÃO: Ambos os componentes têm problemas. Verifique os workflows no N8N."
fi