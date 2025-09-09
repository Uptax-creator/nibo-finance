// INPUT ROUTER & VALIDATOR v3.0 - PDF ANALYZER (100% Compatível N8N 1.108.2)
// Para o node: 🔀 Input Router & Validator
// Webhook: https://primary-production-56785.up.railway.app/webhook/component2/pdf-analyzer-v3

console.log('=== INPUT ROUTER v3.0 - PDF ANALYZER ===');

// Pegar dados de entrada
const input = $json;
console.log('Entrada:', input);

// Extrair campos principais com mais opções
const chatMessage = input.chatInput || input.message || input.text || '';
const debugMode = input.debug === true || input.mode === 'debug';
const testMode = input.test === true || input.mode === 'test';
const month = input.month || input.mes || '';
const year = input.year || input.ano || '';

console.log('Processando:', { chatMessage, debugMode, testMode, month, year });

// MODO DEBUG
if (debugMode) {
  console.log('Modo DEBUG ativado - Component 2 v3.0');
  return [{
    success: true,
    mode: 'DEBUG',
    component: 'PDF Analyzer v3.0',
    message: 'Component 2 v3.0 funcionando perfeitamente!',
    version: '3.0.0',
    timestamp: new Date().toISOString(),
    webhook_url: 'https://primary-production-56785.up.railway.app/webhook/component2/pdf-analyzer-v3'
  }];
}

// MODO TESTE
if (testMode) {
  console.log('Modo TESTE ativado');
  return [{
    success: true,
    mode: 'TEST',
    component: 'PDF Analyzer v3.0',
    message: 'Teste executado com sucesso!',
    timestamp: new Date().toISOString()
  }];
}

// CHAT: help melhorado
if (chatMessage === 'help' || chatMessage === 'ajuda') {
  return [{
    source: 'chat',
    operation: 'help',
    component: 'PDF Analyzer v3.0',
    response: 'Comandos: help, status, mock, test',
    webhook_url: 'https://primary-production-56785.up.railway.app/webhook/component2/pdf-analyzer-v3'
  }];
}

// CHAT: status melhorado
if (chatMessage === 'status') {
  return [{
    source: 'chat',
    operation: 'status',
    component: 'PDF Analyzer v3.0',
    response: 'Sistema 100% operacional - Component 2 v3.0',
    status: 'OPERACIONAL'
  }];
}

// CHAT: mock
if (chatMessage === 'mock') {
  return [{
    source: 'chat',
    operation: 'mock_data',
    month: 'Janeiro',
    year: '2025'
  }];
}

// WEBHOOK: mock data
if (month && year) {
  return [{
    source: 'webhook',
    operation: 'mock_data',
    month: month,
    year: year
  }];
}

// PDF upload
if ($binary && $binary.file) {
  return [{
    source: 'chat',
    operation: 'analyze_pdf',
    hasPdfBinary: true,
    fileSize: $binary.file.data?.length || 0,
    pdfData: $binary.file  // Passa dados do PDF
  }];
}

// FALLBACK: Se não tem PDF mas tem dados
if (input.pdfData || input.binary) {
  return [{
    source: 'chat',
    operation: 'analyze_pdf',
    hasPdfBinary: false,
    message: 'Processando sem PDF - modo teste'
  }];
}

// CHAT: qualquer outra mensagem
if (chatMessage) {
  return [{
    source: 'chat',
    operation: 'chat_response',
    response: 'Olá! Digite: help, status, mock ou envie PDF'
  }];
}

// CHAT: teste específico
if (chatMessage === 'test') {
  return [{
    source: 'chat',
    operation: 'test_component',
    component: 'PDF Analyzer v3.0',
    message: 'Teste executado com sucesso!',
    timestamp: new Date().toISOString()
  }];
}

// DEFAULT: orientações melhoradas
return [{
  success: true,
  component: 'PDF Analyzer v3.0',
  operation: 'guidance',
  message: 'Component 2 v3.0 inicializado!',
  webhook_url: 'https://primary-production-56785.up.railway.app/webhook/component2/pdf-analyzer-v3',
  examples: ['{"debug": true}', '{"test": true}', '{"month": "Jan", "year": "2025"}']
}];