#!/bin/bash

echo "=== TESTE COMPONENT 2 - CHAT PDF ANALYZER FIXED ==="
echo "=================================================="
echo

# URL do webhook do chat component
WEBHOOK_URL="https://primary-production-56785.up.railway.app/webhook/component2/chat-pdf-analyzer"

echo "🧪 Testando Component 2 - Chat PDF Analyzer"
echo "URL: $WEBHOOK_URL"
echo "-----------------------------------------------"

# Test 1: Debug Mode
echo -n "1. Debug mode: "
RESPONSE_DEBUG=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"debug": true}' \
  --max-time 15)

HTTP_CODE_DEBUG=$(echo "$RESPONSE_DEBUG" | tail -c 4)
BODY_DEBUG=$(echo "$RESPONSE_DEBUG" | sed 's/...$//')

echo "HTTP $HTTP_CODE_DEBUG"
if [ "$HTTP_CODE_DEBUG" = "200" ]; then
  echo "✅ Response:"
  echo "$BODY_DEBUG" | jq . 2>/dev/null || echo "$BODY_DEBUG"
else
  echo "❌ Response: $BODY_DEBUG"
fi
echo
echo

# Test 2: Mock Data Mode
echo -n "2. Mock data mode: "
RESPONSE_MOCK=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"month": "Janeiro", "year": "2025", "accountId": "teste-chat-fixed"}' \
  --max-time 15)

HTTP_CODE_MOCK=$(echo "$RESPONSE_MOCK" | tail -c 4)
BODY_MOCK=$(echo "$RESPONSE_MOCK" | sed 's/...$//')

echo "HTTP $HTTP_CODE_MOCK"
if [ "$HTTP_CODE_MOCK" = "200" ]; then
  echo "✅ Response:"
  echo "$BODY_MOCK" | jq . 2>/dev/null || echo "$BODY_MOCK"
else
  echo "❌ Response: $BODY_MOCK"
fi
echo
echo

# Test 3: Chat Message Simulation
echo -n "3. Chat help command: "
RESPONSE_HELP=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"chatInput": "help", "message": "help"}' \
  --max-time 15)

HTTP_CODE_HELP=$(echo "$RESPONSE_HELP" | tail -c 4)
BODY_HELP=$(echo "$RESPONSE_HELP" | sed 's/...$//')

echo "HTTP $HTTP_CODE_HELP"
if [ "$HTTP_CODE_HELP" = "200" ]; then
  echo "✅ Response:"
  echo "$BODY_HELP" | jq . 2>/dev/null || echo "$BODY_HELP"
else
  echo "❌ Response: $BODY_HELP"
fi
echo
echo

# Test 4: Chat Mock Command
echo -n "4. Chat mock command: "
RESPONSE_CHAT_MOCK=$(curl -s -w "%{http_code}" -X POST "$WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"chatInput": "mock", "message": "gerar dados de teste"}' \
  --max-time 15)

HTTP_CODE_CHAT_MOCK=$(echo "$RESPONSE_CHAT_MOCK" | tail -c 4)
BODY_CHAT_MOCK=$(echo "$RESPONSE_CHAT_MOCK" | sed 's/...$//')

echo "HTTP $HTTP_CODE_CHAT_MOCK"
if [ "$HTTP_CODE_CHAT_MOCK" = "200" ]; then
  echo "✅ Response:"
  echo "$BODY_CHAT_MOCK" | jq . 2>/dev/null || echo "$BODY_CHAT_MOCK"
else
  echo "❌ Response: $BODY_CHAT_MOCK"
fi
echo
echo

echo "📊 RESUMO DOS TESTES:"
echo "===================="
echo "Debug mode: HTTP $HTTP_CODE_DEBUG"
echo "Mock data: HTTP $HTTP_CODE_MOCK"
echo "Chat help: HTTP $HTTP_CODE_HELP"
echo "Chat mock: HTTP $HTTP_CODE_CHAT_MOCK"
echo

if [ "$HTTP_CODE_DEBUG" = "200" ] && [ "$HTTP_CODE_MOCK" = "200" ]; then
    echo "🎯 SUCESSO: Component 2 Chat PDF Analyzer está funcionando!"
    echo "   - Webhook endpoint respondendo corretamente"
    echo "   - Pronto para usar o código Input Router corrigido"
    echo "   - URL: $WEBHOOK_URL"
else
    echo "⚠️  ATENÇÃO: Alguns testes falharam. Verifique o workflow no N8N."
fi
echo

echo "📝 PRÓXIMO PASSO:"
echo "================="
echo "1. Acesse o workflow 'Component 2 - Chat PDF Analyzer' no N8N"
echo "2. Abra o node 'Input Router'"
echo "3. Substitua o código pelo conteúdo do arquivo: nibo_finance/components/input-router-fixed.js"
echo "4. Salve o workflow"
echo "5. Execute este teste novamente"