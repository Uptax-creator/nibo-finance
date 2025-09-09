// CÓDIGO CORRIGIDO PARA PROCESS RESPONSE2
// Este código processa tanto dados mock quanto respostas do Gemini nativo

console.log('=== PROCESSING RESPONSE ===');
console.log('Input data:', JSON.stringify($json, null, 2));

let extractedData = null;
let source = 'unknown';
let responseMessage = '';

// Verificar se é resposta mock
if ($json.source === 'mock' && $json.extractedData) {
  console.log('Processing MOCK data');
  extractedData = $json.extractedData;
  source = 'mock_data';
  responseMessage = `✅ Dados mock gerados com sucesso!`;

// Verificar se é resposta do Gemini nativo (@n8n/n8n-nodes-langchain.googleGemini)
} else if ($json.response || $json.text || $json.content) {
  console.log('Processing GEMINI native response');
  try {
    // O Gemini nativo retorna diretamente no campo 'response' ou 'text'
    const geminiContent = $json.response || $json.text || $json.content;
    
    // Se já é um objeto, usa direto; se é string, faz parse
    if (typeof geminiContent === 'string') {
      extractedData = JSON.parse(geminiContent);
    } else {
      extractedData = geminiContent;
    }
    
    source = 'gemini_native';
    responseMessage = `✅ Análise concluída via Gemini!`;
    
  } catch (error) {
    console.error('Error parsing Gemini response:', error.message);
    return [{
      success: false,
      error: 'Parse Error',
      message: 'Erro ao processar resposta do Gemini: ' + error.message,
      rawResponse: $json,
      timestamp: new Date().toISOString()
    }];
  }

// Verificar se é resposta da API HTTP (fallback)
} else if ($json.statusCode === 200 && $json.body) {
  console.log('Processing HTTP API response');
  try {
    const response = $json.body;
    if (response.candidates && response.candidates[0] && response.candidates[0].content) {
      const content = response.candidates[0].content.parts[0].text;
      extractedData = JSON.parse(content);
      source = 'gemini_http';
      responseMessage = `✅ Análise concluída via HTTP!`;
    } else {
      throw new Error('Invalid API response structure');
    }
  } catch (error) {
    return [{
      success: false,
      error: 'Parse Error',
      message: 'Erro ao processar resposta HTTP: ' + error.message,
      rawResponse: $json.body,
      timestamp: new Date().toISOString()
    }];
  }

// Caso de chat response ou help
} else if ($json.operation === 'help' || $json.operation === 'chat_response') {
  console.log('Processing chat response');
  return [{
    success: true,
    component: 'component2_chat',
    source: 'chat',
    operation: $json.operation,
    response: $json.response,
    timestamp: new Date().toISOString()
  }];

// Entrada não reconhecida
} else {
  console.log('Unknown input type');
  return [{
    success: false,
    error: 'API Error',
    message: 'Entrada não reconhecida. Verifique se é mock data ou resposta do Gemini.',
    response: $json,
    timestamp: new Date().toISOString()
  }];
}

// Validar dados extraídos
if (!extractedData || !extractedData.transactions) {
  return [{
    success: false,
    error: 'Invalid Data',
    message: 'Dados extraídos inválidos - faltam transações',
    extractedData: extractedData,
    timestamp: new Date().toISOString()
  }];
}

// Processar transações
const transactions = extractedData.transactions;
const credits = transactions.filter(t => t.amount > 0).length;
const debits = transactions.filter(t => t.amount < 0).length;

console.log(`Processing complete: ${transactions.length} transactions, ${credits} credits, ${debits} debits`);

return [{
  success: true,
  component: 'component2_chat_pdf_analyzer',
  source: source,
  message: `${responseMessage} ${transactions.length} transações processadas.`,
  bankData: {
    bank: extractedData.bank || 'N/A',
    account: extractedData.account || 'N/A',
    period: extractedData.period || { start: 'N/A', end: 'N/A' }
  },
  transactions: transactions,
  summary: {
    ...extractedData.summary,
    creditCount: credits,
    debitCount: debits,
    totalTransactions: transactions.length
  },
  processing: {
    method: source,
    timestamp: new Date().toISOString(),
    inputType: typeof $json,
    hasDebugInfo: !!$json.debug
  }
}];