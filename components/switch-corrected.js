// SWITCH CORRIGIDO - Operation Switch v3.0
// Substitua o código do node "⚡ Operation Switch (Fixed)"

console.log('=== OPERATION SWITCH v3.0 ===');

const operation = $json.operation || '';
const hasPdfBinary = $json.hasPdfBinary === true;
const useMockData = $json.useMockData === true;
const source = $json.source || '';

console.log('Switch Decision Input:', {
  operation,
  hasPdfBinary,
  useMockData,
  source,
  hasJsonKeys: Object.keys($json)
});

// DEBUG: Mostrar dados binários disponíveis
console.log('Binary Data Available:', {
  hasBinary: !!$binary,
  binaryKeys: $binary ? Object.keys($binary) : [],
  dataExists: $binary?.data ? true : false,
  fileExists: $binary?.file ? true : false,
  chatFileExists: $binary?.chatFile ? true : false
});

// DECISÃO 1: PDF REAL PARA GEMINI
if (operation === 'analyze_pdf' && hasPdfBinary) {
  console.log('🎯 ROTEANDO PARA GEMINI - PDF DETECTADO');
  return [{
    ...input,
    routeDecision: 'pdf_to_gemini',
    nextStep: 'gemini_analysis',
    routedAt: new Date().toISOString()
  }];
}

// DECISÃO 2: RETRY/ERROR HANDLING
if (operation === 'retry') {
  console.log('🔄 ROTEANDO PARA RETRY');
  return [{
    ...input,
    routeDecision: 'retry_processing',
    nextStep: 'retry_gemini'
  }];
}

// DECISÃO 3: MOCK/FALLBACK (DEFAULT)
console.log('🔄 ROTEANDO PARA MOCK - FALLBACK');
return [{
  ...$json,
  routeDecision: 'mock_fallback',
  nextStep: 'mock_data_generation',
  fallbackReason: `Operation: ${operation}, HasPDF: ${hasPdfBinary}, Source: ${source}`,
  routedAt: new Date().toISOString()
}];