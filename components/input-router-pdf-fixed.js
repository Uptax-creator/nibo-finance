// INPUT ROUTER v3.0 - PDF + JSON SUPPORT (N8N 1.108.2+)
// Para o node: 🔀 Input Router & Validator
// Suporte completo para upload de PDF + comandos JSON

console.log('=== INPUT ROUTER v3.0 - PDF + JSON SUPPORT ===');

// Verificar dados de entrada
const input = $json;
const hasBinary = $binary && ($binary.data || $binary.file);
const binaryData = hasBinary ? ($binary.data || $binary.file) : null;

console.log('Entrada JSON:', input);
console.log('Tem Binary:', hasBinary);
console.log('Binary Data:', binaryData ? 'Presente' : 'Ausente');

// Extrair campos principais
const chatMessage = input.chatInput || input.message || input.text || '';
const debugMode = input.debug === true || input.mode === 'debug';
const testMode = input.test === true || input.mode === 'test';
const month = input.month || input.mes || '';
const year = input.year || input.ano || '';

console.log('Processando:', { chatMessage, debugMode, testMode, month, year, hasBinary });

// MODO DEBUG MELHORADO
if (debugMode) {
  console.log('Modo DEBUG ativado - Component v3.0');
  return [{
    success: true,
    mode: 'DEBUG',
    component: 'PDF Analyzer v3.0',
    message: 'Component v3.0 funcionando com suporte PDF!',
    version: '3.0.0',
    capabilities: {
      pdfUpload: true,
      jsonCommands: true,
      binaryDetection: hasBinary,
      mockDataFallback: true
    },
    binaryStatus: {
      detected: hasBinary,
      type: binaryData?.mimeType || 'N/A',
      size: binaryData?.data?.length || 0,
      fileName: binaryData?.fileName || 'N/A'
    },
    timestamp: new Date().toISOString()
  }];
}

// PDF UPLOAD DETECTADO
if (hasBinary) {
  console.log('PDF detectado - preparando para análise Gemini');
  
  const fileInfo = {
    size: binaryData.data?.length || 0,
    type: binaryData.mimeType || 'application/pdf',
    fileName: binaryData.fileName || 'upload.pdf'
  };
  
  console.log('Arquivo PDF:', fileInfo);
  
  return [{
    source: 'pdf_upload',
    operation: 'analyze_pdf',
    component: 'PDF Analyzer v3.0',
    hasPdfBinary: true,
    fileInfo: fileInfo,
    binaryData: binaryData,
    processWith: 'gemini',
    expectedStructure: 'standardized_v3',
    message: `PDF recebido: ${fileInfo.fileName} (${(fileInfo.size / 1024).toFixed(1)}KB)`,
    timestamp: new Date().toISOString()
  }];
}

// MODO TESTE SEM PDF
if (testMode) {
  console.log('Modo TESTE ativado - usando mock data');
  return [{
    success: true,
    mode: 'TEST',
    component: 'PDF Analyzer v3.0',
    source: 'mock_data',
    operation: 'test_without_pdf',
    message: 'Teste executado - usando dados simulados',
    useMockData: true,
    mockStructure: 'standardized_v3',
    timestamp: new Date().toISOString()
  }];
}

// CHAT: help melhorado
if (chatMessage === 'help' || chatMessage === 'ajuda') {
  return [{
    source: 'chat',
    operation: 'help',
    component: 'PDF Analyzer v3.0',
    response: 'Upload PDF para análise ou use: debug, test, mock',
    instructions: {
      pdfUpload: 'Faça upload de um arquivo PDF do extrato bancário',
      testCommands: 'debug, test, mock, help',
      supportedFormats: ['PDF'],
      webhookUrl: 'https://primary-production-56785.up.railway.app/webhook/component2/pdf-analyzer-v3'
    },
    examples: [
      'Upload PDF via multipart/form-data',
      '{"debug": true} - Informações do sistema',
      '{"test": true} - Dados de teste',
      '{"chatInput": "help"} - Esta ajuda'
    ]
  }];
}

// CHAT: status melhorado
if (chatMessage === 'status') {
  return [{
    source: 'chat',
    operation: 'status',
    component: 'PDF Analyzer v3.0',
    response: 'Sistema 100% operacional - Suporte PDF ativo',
    status: 'OPERACIONAL',
    features: {
      pdfProcessing: 'ATIVO',
      geminiIntegration: 'ATIVO',
      standardizedOutput: 'ATIVO',
      mockDataFallback: 'ATIVO'
    }
  }];
}

// CHAT: mock
if (chatMessage === 'mock') {
  return [{
    source: 'chat',
    operation: 'mock_data',
    component: 'PDF Analyzer v3.0',
    useMockData: true,
    mockStructure: 'standardized_v3',
    message: 'Gerando dados mock com estrutura padronizada'
  }];
}

// WEBHOOK: dados de período
if (month && year) {
  return [{
    source: 'webhook',
    operation: 'period_data',
    component: 'PDF Analyzer v3.0',
    month: month,
    year: year,
    message: 'Dados de período recebidos - aguardando PDF'
  }];
}

// CHAT: teste específico
if (chatMessage === 'test') {
  return [{
    source: 'chat',
    operation: 'test_component',
    component: 'PDF Analyzer v3.0',
    message: 'Teste do componente executado!',
    useMockData: true,
    timestamp: new Date().toISOString()
  }];
}

// CHAT: qualquer outra mensagem
if (chatMessage) {
  return [{
    source: 'chat',
    operation: 'chat_response',
    component: 'PDF Analyzer v3.0',
    response: 'Olá! Faça upload de um PDF ou use: help, debug, test, mock',
    availableCommands: ['help', 'debug', 'test', 'mock'],
    pdfUploadRequired: true
  }];
}

// DEFAULT: orientações para PDF
return [{
  success: true,
  component: 'PDF Analyzer v3.0',
  operation: 'guidance',
  message: 'PDF Analyzer v3.0 pronto para receber arquivos!',
  instructions: {
    primary: 'Faça upload de um PDF de extrato bancário para análise',
    secondary: 'Ou use comandos: debug, test, mock, help'
  },
  uploadInfo: {
    acceptedFormats: ['PDF'],
    maxSize: '10MB',
    method: 'multipart/form-data',
    fieldName: 'data'
  },
  examples: [
    '{"debug": true} - Informações do sistema',
    '{"test": true} - Dados de teste',
    'Upload PDF - Análise completa'
  ],
  timestamp: new Date().toISOString()
}];