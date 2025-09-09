// INPUT ROUTER v3.1 - BINARY DETECTION CORRIGIDA
// FOCO: Detectar PDF corretamente e preparar para Gemini

console.log('=== INPUT ROUTER v3.1 - BINARY DETECTION FIXED ===');

// DEBUG COMPLETO DOS DADOS DISPONÍVEIS
console.log('Available data sources:');
console.log('- $json keys:', Object.keys($json || {}));
console.log('- $binary exists:', !!$binary);
console.log('- $binary keys:', $binary ? Object.keys($binary) : 'No binary');

// VERIFICAR TODAS AS POSSÍVEIS PROPRIEDADES BINARY
const binaryChecks = {
  data: $binary?.data,
  file: $binary?.file, 
  chatFile: $binary?.chatFile,
  attachment: $binary?.attachment,
  upload: $binary?.upload
};

console.log('Binary property checks:', binaryChecks);

// ENCONTRAR DADOS BINÁRIOS
let binaryData = null;
let binaryPropertyName = null;

if ($binary?.data?.data) {
  binaryData = $binary.data;
  binaryPropertyName = 'data';
} else if ($binary?.file?.data) {
  binaryData = $binary.file;
  binaryPropertyName = 'file';
} else if ($binary?.chatFile?.data) {
  binaryData = $binary.chatFile;
  binaryPropertyName = 'chatFile';
} else if ($binary?.attachment?.data) {
  binaryData = $binary.attachment;
  binaryPropertyName = 'attachment';
} else if ($binary?.upload?.data) {
  binaryData = $binary.upload;
  binaryPropertyName = 'upload';
}

const hasBinary = !!binaryData;
console.log('Binary detection result:', {
  hasBinary,
  binaryPropertyName,
  fileSize: binaryData?.data?.length || 0,
  fileName: binaryData?.fileName || 'unknown',
  mimeType: binaryData?.mimeType || 'unknown'
});

// Extrair campos JSON
const input = $json || {};
const chatMessage = input.chatInput || input.message || input.text || '';
const debugMode = input.debug === true || input.mode === 'debug';
const testMode = input.test === true || input.mode === 'test';

console.log('JSON processing:', { chatMessage, debugMode, testMode, hasBinary });

// MODO DEBUG MELHORADO - MOSTRAR DETECÇÃO BINARY
if (debugMode) {
  console.log('Modo DEBUG ativado - Mostrando detecção binary');
  return [{
    success: true,
    mode: 'DEBUG',
    component: 'PDF Analyzer v3.1',
    message: 'Debug: Detecção de binary ativa',
    version: '3.1.0',
    binaryDetection: {
      detected: hasBinary,
      propertyName: binaryPropertyName,
      availableProperties: Object.keys($binary || {}),
      fileInfo: binaryData ? {
        size: binaryData.data?.length || 0,
        fileName: binaryData.fileName || 'N/A',
        mimeType: binaryData.mimeType || 'N/A'
      } : null
    },
    nextSteps: hasBinary ? 'PDF será enviado para Gemini' : 'Usará mock data',
    timestamp: new Date().toISOString()
  }];
}

// PDF DETECTADO - PREPARAR PARA GEMINI
if (hasBinary) {
  console.log('🎯 PDF DETECTADO - Preparando para Gemini');
  
  const fileInfo = {
    size: binaryData.data?.length || 0,
    fileName: binaryData.fileName || 'upload.pdf',
    mimeType: binaryData.mimeType || 'application/pdf'
  };
  
  // IMPORTANTE: Retornar dados para que o Gemini receba via $binary
  return [{
    source: 'pdf_upload',
    operation: 'analyze_pdf',
    component: 'PDF Analyzer v3.1',
    hasPdfBinary: true,
    binaryPropertyName: binaryPropertyName, // Para o Gemini saber onde buscar
    fileInfo: fileInfo,
    processingInstructions: {
      geminiInputType: 'binary',
      geminiPropertyName: binaryPropertyName,
      expectedStructure: 'standardized_v3'
    },
    message: `PDF detectado: ${fileInfo.fileName} (${(fileInfo.size / 1024).toFixed(1)}KB)`,
    debugInfo: {
      binarySource: binaryPropertyName,
      availableBinaryKeys: Object.keys($binary || {})
    },
    timestamp: new Date().toISOString()
  }];
}

// MODO TESTE
if (testMode) {
  return [{
    success: true,
    mode: 'TEST',
    component: 'PDF Analyzer v3.1',
    source: 'mock_data',
    operation: 'test_without_pdf',
    message: 'Modo teste - sem PDF',
    useMockData: true,
    timestamp: new Date().toISOString()
  }];
}

// COMANDOS CHAT
if (chatMessage === 'help') {
  return [{
    source: 'chat',
    operation: 'help',
    component: 'PDF Analyzer v3.1',
    response: 'Upload PDF ou use: debug, test',
    binarySupport: {
      enabled: true,
      supportedProperties: ['data', 'file', 'chatFile', 'attachment', 'upload'],
      detectedProperties: Object.keys($binary || {})
    }
  }];
}

if (chatMessage === 'status') {
  return [{
    source: 'chat', 
    operation: 'status',
    component: 'PDF Analyzer v3.1',
    status: 'OPERACIONAL',
    binaryDetection: 'ATIVO',
    supportedFormats: ['PDF']
  }];
}

// DEFAULT - SEM PDF
return [{
  success: true,
  component: 'PDF Analyzer v3.1',
  operation: 'guidance',
  message: 'Aguardando PDF ou comando',
  binaryStatus: {
    detected: false,
    availableKeys: Object.keys($binary || {}),
    suggestion: 'Faça upload de um PDF para análise'
  },
  examples: [
    'Upload PDF via interface',
    '{"debug": true} - Ver detecção binary',
    '{"test": true} - Usar mock data'
  ],
  timestamp: new Date().toISOString()
}];