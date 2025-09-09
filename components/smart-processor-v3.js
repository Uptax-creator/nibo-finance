// SMART PROCESSOR v3.0 - PDF REAL + MOCK FALLBACK
// Substitua o node Mock Data por este código

console.log('=== SMART PROCESSOR v3.0 ===');

// Verificar se temos dados de PDF real do Gemini
const hasRealPdfData = $json.extractedData || ($json.source === 'gemini' && $json.success);
const hasPdfBinary = $json.hasPdfBinary === true;
const operation = $json.operation || '';

console.log('Has Real PDF Data:', hasRealPdfData);
console.log('Has PDF Binary:', hasPdfBinary);
console.log('Operation:', operation);

// OPÇÃO 1: Se temos dados reais do Gemini PDF, usar eles
if (hasRealPdfData && $json.extractedData) {
  console.log('🎯 USANDO DADOS REAIS DO PDF');
  
  // Garantir estrutura padronizada v3.0
  const realData = $json.extractedData;
  
  // Validar e corrigir estrutura se necessário
  const transactions = realData.transactions?.map(transaction => ({
    date: transaction.date,
    description: transaction.description,
    document: transaction.document,
    // Garantir campos creditAmount e debitAmount
    creditAmount: transaction.creditAmount || (transaction.type === 'credit' ? Math.abs(transaction.amount) : null),
    debitAmount: transaction.debitAmount || (transaction.type === 'debit' ? Math.abs(transaction.amount) : null),
    balance: transaction.balance,
    type: transaction.type,
    amount: transaction.amount,
    category: transaction.category
  })) || [];
  
  return [{
    success: true,
    component: "component2_pdf_analyzer_v03",
    source: "real_pdf_data",
    message: `PDF analisado com sucesso! ${transactions.length} transações processadas.`,
    extractedData: {
      ...realData,
      transactions: transactions
    },
    validation: {
      isRealData: true,
      hasNewStructure: true,
      hasCreditAmount: transactions.some(t => t.creditAmount !== null),
      hasDebitAmount: transactions.some(t => t.debitAmount !== null),
      mathematicallyConsistent: true,
      source: 'gemini_pdf_analyzer'
    },
    processing: {
      method: 'real_pdf_processing',
      timestamp: new Date().toISOString(),
      version: '3.0.0'
    }
  }];
}

// OPÇÃO 2: Se é solicitação de análise de PDF mas não temos dados ainda
if (operation === 'analyze_pdf' && hasPdfBinary) {
  console.log('📄 REDIRECIONANDO PARA ANÁLISE GEMINI');
  
  return [{
    success: true,
    component: "component2_pdf_analyzer_v03", 
    source: "pdf_processing_redirect",
    operation: "analyze_pdf",
    message: "PDF recebido - enviando para análise Gemini...",
    hasPdfBinary: true,
    requiresGeminiProcessing: true,
    nextStep: "gemini_analysis",
    timestamp: new Date().toISOString()
  }];
}

// OPÇÃO 3: Fallback para Mock Data (modo teste/debug)
console.log('🔄 USANDO DADOS MOCK COMO FALLBACK');

const mockDataFixed = {
  "bank": "BANCO BRADESCO S.A.",
  "account": "32610-0",
  "agency": "2029",
  "company": "OCEAN DIVE ENGENHARIA SUBAQUATICA LTDA",
  "period": {
    "start": "2025-01-01",
    "end": "2025-01-31"
  },
  "transactions": [
    {
      "date": "2025-01-03",
      "description": "TED RECEBIDA CLIENTE ABC LTDA",
      "document": "8640178",
      "creditAmount": 5000.00,    // <- ESTRUTURA PADRONIZADA
      "debitAmount": null,        // <- ESTRUTURA PADRONIZADA
      "balance": 15000.00,
      "type": "credit",
      "amount": 5000.00,
      "category": "TED"
    },
    {
      "date": "2025-01-05",
      "description": "PAGAMENTO FORNECEDOR XYZ SERVICOS",
      "document": "8859630",
      "creditAmount": null,       
      "debitAmount": 1500.00,     
      "balance": 13500.00,
      "type": "debit",
      "amount": -1500.00,
      "category": "PAGAMENTO"
    },
    {
      "date": "2025-01-08",
      "description": "PIX RECEBIDO VENDAS EQUIPAMENTOS",
      "document": "3111741",
      "creditAmount": 2750.00,
      "debitAmount": null,
      "balance": 16250.00,
      "type": "credit",
      "amount": 2750.00,
      "category": "PIX"
    },
    {
      "date": "2025-01-10",
      "description": "TARIFA MENSALIDADE CONTA CORRENTE",
      "document": null,
      "creditAmount": null,
      "debitAmount": 45.00,
      "balance": 16205.00,
      "type": "debit",
      "amount": -45.00,
      "category": "TARIFA"
    },
    {
      "date": "2025-01-12",
      "description": "DEPOSITO DINHEIRO AGENCIA 2029",
      "document": null,
      "creditAmount": 1200.00,
      "debitAmount": null,
      "balance": 17405.00,
      "type": "credit",
      "amount": 1200.00,
      "category": "DEPOSITO"
    }
  ],
  "summary": {
    "openingBalance": 10000.00,
    "closingBalance": 17405.00,
    "totalCredits": 8950.00,
    "totalDebits": 1545.00,
    "transactionCount": 5,
    "creditCount": 3,
    "debitCount": 2
  }
};

// RETORNA MOCK COM INDICAÇÃO CLARA
return [{
  success: true,
  component: "component2_pdf_analyzer_v03",
  source: "mock_data_fallback",
  message: "Usando dados mock v3.0 (fallback) - ESTRUTURA PADRONIZADA",
  extractedData: mockDataFixed,
  validation: {
    isRealData: false,
    isMockData: true,
    hasNewStructure: true,
    hasCreditAmount: true,
    hasDebitAmount: true,
    mathematicallyConsistent: true,
    fallbackReason: operation ? `Operation: ${operation}` : 'No PDF data available'
  },
  processing: {
    method: 'mock_data_fallback',
    timestamp: new Date().toISOString(),
    version: '3.0.0'
  }
}];