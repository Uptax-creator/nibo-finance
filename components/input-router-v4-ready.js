// INPUT ROUTER v4.0 - BINARY DATA PASS-THROUGH CORRIGIDO
// OBJETIVO: Detectar PDF e passar dados binários para o Gemini

console.log('=== INPUT ROUTER v4.0 - BINARY PASS-THROUGH ===');

// DEBUG: Verificar todas as fontes de dados disponíveis
console.log('Available data sources:');
console.log('- $json keys:', Object.keys($json || {}));
console.log('- $binary exists:', !!$binary);
console.log('- $binary keys:', $binary ? Object.keys($binary) : 'No binary data');

// Extrair dados do JSON
const input = $json || {};
const chatMessage = input.chatInput || input.message || input.text || '';
const debugMode = input.debug === true;
const testMode = input.test === true;

// VERIFICAÇÃO DETALHADA DE BINARY DATA
let binaryData = null;
let binaryPropertyName = null;

// Verificar todas as possíveis propriedades onde o PDF pode estar
const binaryChecks = {
  data: $binary?.data,
  file: $binary?.file,
  chatFile: $binary?.chatFile,
  attachment: $binary?.attachment,
  upload: $binary?.upload
};

console.log('Binary property checks:', binaryChecks);

// Encontrar a propriedade que contém dados binários válidos
for (const [propName, propData] of Object.entries(binaryChecks)) {
  if (propData && propData.data && propData.mimeType) {
    binaryData = propData;
    binaryPropertyName = propName;
    console.log(`✅ Binary data found in property: ${propName}`);
    break;
  }
}

const hasBinary = !!binaryData;
console.log('Final binary detection:', {
  hasBinary,
  binaryPropertyName,
  fileSize: binaryData?.data?.length || 0,
  fileName: binaryData?.fileName || 'unknown',
  mimeType: binaryData?.mimeType || 'unknown'
});

// MODO DEBUG - Mostrar detecção completa
if (debugMode) {
  console.log('🔍 DEBUG MODE: Showing binary detection details');
  return [{
    json: {
      success: true,
      mode: 'DEBUG',
      component: 'Input Router v4.0',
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
      nextAction: hasBinary ? 'Will send to Gemini' : 'Will use mock data',
      timestamp: new Date().toISOString()
    }
  }];
}

// COMANDOS DE CHAT RÁPIDOS
if (chatMessage.toLowerCase() === 'help') {
  return [{
    json: {
      source: 'chat',
      operation: 'help',
      response: '📄 **Upload PDF** para análise automática\\n\\n**Comandos:**\\n• `debug` - Verificar detecção\\n• `test` - Usar dados mock\\n• `status` - Status do sistema',
      binarySupport: {
        enabled: true,
        supportedProperties: ['data', 'file', 'chatFile', 'attachment'],
        currentlyDetected: Object.keys($binary || {})
      }
    }
  }];
}

if (chatMessage.toLowerCase() === 'status') {
  return [{
    json: {
      source: 'chat',
      operation: 'status', 
      response: '🟢 **Sistema Operacional**\\n• Binary Detection: ATIVO\\n• Gemini: Conectado\\n• Suporte: PDF extratos bancários',
      systemStatus: {
        binaryDetection: 'ACTIVE',
        geminiConnection: 'READY',
        supportedFormats: ['PDF'],
        version: '4.0'
      }
    }
  }];
}

// ANÁLISE DE PDF DETECTADO
if (hasBinary && (binaryData.mimeType?.includes('pdf') || binaryData.fileName?.toLowerCase().endsWith('.pdf'))) {
  console.log('🎯 PDF DETECTED - Preparing for Gemini analysis');
  
  const fileInfo = {
    size: binaryData.data?.length || 0,
    fileName: binaryData.fileName || 'uploaded.pdf',
    mimeType: binaryData.mimeType
  };
  
  // CRITICAL: Return both JSON data AND preserve binary data
  // The Gemini node expects binary data in $binary.data
  return [{
    json: {
      source: 'pdf_upload',
      operation: 'analyze_pdf',
      component: 'Input Router v4.0',
      hasPdfBinary: true,
      binaryPropertyName: binaryPropertyName,
      fileInfo: fileInfo,
      processingInstructions: {
        targetNode: 'gemini',
        expectedBinaryProperty: 'data', // Gemini expects $binary.data
        promptType: 'extrato_bancario'
      },
      message: `PDF detectado: ${fileInfo.fileName} (${(fileInfo.size / 1024).toFixed(1)}KB)`,
      geminiReady: true,
      timestamp: new Date().toISOString()
    },
    // PRESERVE BINARY DATA: Ensure binary data passes through
    binary: $binary // This ensures $binary is available for next node
  }];
}

// MODO TESTE
if (testMode || chatMessage.toLowerCase() === 'test') {
  return [{
    json: {
      success: true,
      mode: 'TEST',
      source: 'test_mode',
      operation: 'mock_data',
      message: 'Modo teste ativado - usando dados mock',
      useMockData: true,
      timestamp: new Date().toISOString()
    }
  }];
}

// DEFAULT: Aguardando PDF ou oferecendo ajuda
const responseMessage = hasBinary ? 
  '⚠️ Arquivo detectado mas não é PDF. Envie um arquivo PDF para análise.' :
  '👋 **Olá!** Envie um PDF do seu extrato bancário para análise automática.\\n\\n💡 **Dica:** Arraste e solte o arquivo ou use o botão de upload.';

return [{
  json: {
    success: true,
    component: 'Input Router v4.0',
    operation: 'guidance',
    source: 'default_response',
    message: responseMessage,
    binaryStatus: {
      detected: hasBinary,
      isPdf: hasBinary && (binaryData?.mimeType?.includes('pdf') || binaryData?.fileName?.toLowerCase().endsWith('.pdf')),
      availableProperties: Object.keys($binary || {}),
      suggestion: 'Upload a PDF file for automatic analysis'
    },
    examples: [
      'Upload PDF via chat interface',
      'Type "debug" to see detection status',
      'Type "test" to use mock data'
    ],
    timestamp: new Date().toISOString()
  }
}];