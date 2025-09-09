// CÓDIGO CORRIGIDO PARA O INPUT ROUTER
// Copie este código e substitua no node "Input Router"

console.log('=== COMPONENT 2 CHAT PDF ANALYZER ===');

const input = $json;
const chatMessage = input.chatInput || input.message || input.text || '';
const debugMode = input.debug || false;

console.log('Input received:', {
  chatMessage: chatMessage,
  hasBinary: !!$binary,
  debugMode: debugMode,
  inputKeys: Object.keys(input)
});

// Verificar se é entrada do Chat
const isChatInput = chatMessage && chatMessage.length > 0;
const hasPdfBinary = $binary && $binary.file;

// Modo debug
if (debugMode) {
  return [{
    success: true,
    mode: 'DEBUG',
    message: 'Component 2 Chat PDF Analyzer funcionando!',
    component: 'component2_chat_pdf',
    version: '1.0.0',
    capabilities: {
      chat_interface: true,
      webhook_api: true,
      pdf_upload: true,
      gemini_analysis: true,
      mock_data: true
    },
    endpoints: {
      webhook: '/component2/chat-pdf-analyzer',
      chat: 'Interface de chat disponível'
    },
    examples: {
      debug: { debug: true },
      chat: 'Digite "analisar" no chat e envie um PDF',
      webhook: { month: 'Janeiro', year: '2021' }
    },
    timestamp: new Date().toISOString()
  }];
}

// Processar entrada do Chat
if (isChatInput) {
  const lowerMessage = chatMessage.toLowerCase();
  console.log('Processing chat message:', lowerMessage);
  
  if (lowerMessage.includes('help') || lowerMessage.includes('ajuda')) {
    return [{
      source: 'chat',
      operation: 'help',
      response: '📄 **Como usar:**\\n\\n1. Envie um PDF do extrato bancário\\n2. Digite "analisar" ou "extrair"\\n3. Aguarde a análise\\n\\nOu digite "mock" para dados de teste.'
    }];
  }
  
  if (lowerMessage.includes('mock') || lowerMessage.includes('teste')) {
    return [{
      source: 'chat',
      operation: 'mock_data',
      month: 'Janeiro',
      year: '2021',
      accountId: 'chat-test'
    }];
  }
  
  if (hasPdfBinary) {
    console.log('PDF binary detected in chat');
    return [{
      source: 'chat',
      operation: 'analyze_pdf',
      message: chatMessage,
      accountId: 'chat-upload',
      hasPdfBinary: true
    }];
  }
  
  // Resposta padrão para chat
  return [{
    source: 'chat',
    operation: 'chat_response',
    response: '👋 Olá! Envie um PDF do extrato bancário para análise.\\n\\nComandos disponíveis:\\n• "help" - Ajuda\\n• "mock" - Dados de teste\\n• Envie PDF + "analisar"'
  }];
}

// Processar entrada do Webhook (sem chat message)
const month = input.month || '';
const year = input.year || '';
const accountId = input.accountId || 'webhook-user';

console.log('Processing webhook input:', { month, year, hasPdfBinary });

if (hasPdfBinary) {
  return [{
    source: 'webhook',
    operation: 'analyze_pdf',
    accountId: accountId,
    hasPdfBinary: true
  }];
}

if (month && year) {
  return [{
    source: 'webhook',
    operation: 'mock_data',
    month: month,
    year: year,
    accountId: accountId
  }];
}

// Caso padrão - entrada sem dados suficientes
console.log('No valid input detected');
return [{
  success: false,
  error: 'Invalid Input',
  message: 'Forneça PDF, chat message, ou month+year para dados mock',
  source: 'unknown',
  receivedInput: input,
  timestamp: new Date().toISOString()
}];