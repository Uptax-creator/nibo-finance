# 🔧 INSTRUÇÕES PARA CORRIGIR OS PROBLEMAS

## ❌ Problemas Identificados:

1. **Prompt não aplicado** - ainda usando estrutura antiga
2. **Erro "binary file"** - workflow espera PDF upload
3. **Mock data na estrutura antiga**

## ✅ Soluções Passo a Passo:

### 1. **CORRIGIR MOCK DATA (Urgente)**

No workflow N8N, procure por um node tipo **"Code"** ou **"Function"** que gera dados mock.

**Substitua o código** por este:

```javascript
// MOCK DATA v3.0 - ESTRUTURA PADRONIZADA
return [{
  success: true,
  component: "component2_pdf_analyzer_v03",
  source: "mock_data_fixed",
  message: "Dados mock v3.0 - ESTRUTURA PADRONIZADA",
  extractedData: {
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
        "creditAmount": 5000.00,    // <- NOVO CAMPO
        "debitAmount": null,        // <- NOVO CAMPO
        "balance": 15000.00,
        "type": "credit",
        "amount": 5000.00,
        "category": "TED"
      },
      {
        "date": "2025-01-05",
        "description": "PAGAMENTO FORNECEDOR XYZ SERVICOS",
        "document": "8859630",
        "creditAmount": null,       // <- NOVO CAMPO
        "debitAmount": 1500.00,     // <- NOVO CAMPO
        "balance": 13500.00,
        "type": "debit",
        "amount": -1500.00,
        "category": "PAGAMENTO"
      }
    ],
    "summary": {
      "openingBalance": 10000.00,
      "closingBalance": 13500.00,
      "totalCredits": 5000.00,
      "totalDebits": 1500.00,
      "transactionCount": 2,
      "creditCount": 1,
      "debitCount": 1
    }
  },
  timestamp: new Date().toISOString()
}];
```

### 2. **CORRIGIR ERRO "binary file"**

No node que está dando erro, procure por:
- **"Binary Data"** settings
- **"Input Data"** configuration

**Altere para:**
- Input Type: **"JSON"** (não "Binary")
- ou adicione uma condição: **"If no binary data, use JSON"**

### 3. **APLICAR PROMPT PADRONIZADO**

No node **Gemini PDF Analyzer**, no campo **"Text"**:

```
Você é um especialista em análise de extratos bancários brasileiros. 

IMPORTANTE: Retorne APENAS JSON válido com esta estrutura EXATA:

{
  "bank": "BANCO BRADESCO S.A.",
  "account": "32610-0",
  "agency": "2029",
  "company": "OCEAN DIVE ENGENHARIA SUBAQUATICA LTDA",
  "period": {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"},
  "transactions": [
    {
      "date": "YYYY-MM-DD",
      "description": "Descrição completa",
      "document": "número ou null",
      "creditAmount": 1000.00,    // OBRIGATÓRIO: valor se crédito, null se débito
      "debitAmount": null,        // OBRIGATÓRIO: valor se débito, null se crédito  
      "balance": 10000.00,
      "type": "credit",
      "amount": 1000.00,
      "category": "TED"
    }
  ],
  "summary": {
    "openingBalance": 9000.00,
    "closingBalance": 10000.00,
    "totalCredits": 1000.00,
    "totalDebits": 0.00,
    "transactionCount": 1,
    "creditCount": 1,
    "debitCount": 0
  }
}

REGRA CRÍTICA: Se linha sem data, repetir data anterior.
CAMPOS OBRIGATÓRIOS: creditAmount e debitAmount (um será null, outro terá valor).
```

### 4. **TESTAR**

Após as correções, teste com:

```json
{
  "chatInput": "test",
  "debug": true
}
```

**Resultado esperado:**
- ✅ Estrutura com `creditAmount` e `debitAmount`
- ✅ Sem erro "binary file"
- ✅ JSON padronizado

## 🎯 Resultado Final Esperado:

```json
{
  "transactions": [
    {
      "creditAmount": 5000.00,  // <- NOVO
      "debitAmount": null,      // <- NOVO
      "amount": 5000.00,
      "type": "credit"
    }
  ]
}
```

**Status:** Aplique essas 3 correções e teste novamente!