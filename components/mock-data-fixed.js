// DADOS MOCK CORRIGIDOS - ESTRUTURA PADRONIZADA v3.0
// Para substituir no node Mock Data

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
      "creditAmount": 5000.00,    // <- NOVA ESTRUTURA
      "debitAmount": null,        // <- NOVA ESTRUTURA
      "balance": 15000.00,
      "type": "credit",
      "amount": 5000.00,
      "category": "TED"
    },
    {
      "date": "2025-01-05",
      "description": "PAGAMENTO FORNECEDOR XYZ SERVICOS",
      "document": "8859630",
      "creditAmount": null,       // <- NOVA ESTRUTURA
      "debitAmount": 1500.00,     // <- NOVA ESTRUTURA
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

// RETORNA O MOCK CORRIGIDO
return [{
  success: true,
  component: "component2_pdf_analyzer_v03",
  source: "mock_data_fixed",
  message: "Dados mock v3.0 - ESTRUTURA PADRONIZADA",
  extractedData: mockDataFixed,
  validation: {
    hasNewStructure: true,
    hasCreditAmount: true,
    hasDebitAmount: true,
    mathematicallyConsistent: true
  },
  timestamp: new Date().toISOString()
}];