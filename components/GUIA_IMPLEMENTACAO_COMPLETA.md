# 🚀 GUIA COMPLETO: IMPLEMENTAÇÃO PDF REAL + MOCK FALLBACK

## 📋 OBJETIVO
Substituir o sistema atual por um que:
1. **Processa PDF real** quando disponível (via Gemini)
2. **Usa mock como fallback** para testes
3. **Estrutura padronizada v3.0** sempre

## 🔧 IMPLEMENTAÇÃO NO N8N

### **PASSO 1: Configurar Chat Trigger**
```json
{
  "parameters": {
    "httpMethod": "POST",
    "path": "chat/pdf-analyzer-v3",
    "responseMode": "responseNode",
    "options": {
      "binaryData": true,     // <- CRÍTICO para PDF
      "rawBody": false
    }
  }
}
```

### **PASSO 2: Atualizar Input Router**
**Substitua o código** do node Input Router pelo conteúdo de:
`/components/input-router-pdf-fixed.js`

**Resultado:** Detecta automaticamente PDF vs JSON

### **PASSO 3: Configurar Node Switch/IF**
Adicione um node **IF** ou **Switch** após o Input Router:

```javascript
// CONDIÇÃO: TEM PDF?
const operation = $json.operation;
const hasPdf = $json.hasPdfBinary === true;

if (operation === 'analyze_pdf' && hasPdf) {
  // ROTA 1: Processar PDF Real
  return 'pdf';
} else {
  // ROTA 2: Usar Mock/Comandos
  return 'mock';
}
```

### **PASSO 4: Configurar Gemini (Rota PDF)**
**No node Gemini PDF Analyzer:**

#### **Input Configuration:**
- **Binary Property:** `data` 
- **Input Type:** `Binary`
- **File Type:** `PDF`

#### **Prompt (cole este prompt COMPLETO):**
```
Você é um especialista em análise de extratos bancários brasileiros. Analise este PDF e extraia TODOS os dados seguindo EXATAMENTE a estrutura padronizada.

IMPORTANTE: Retorne APENAS JSON válido, sem explicações.

ESTRUTURA OBRIGATÓRIA:
{
  "bank": "Nome completo do banco",
  "account": "Número da conta (XXXXX-X)",
  "agency": "Número da agência",
  "company": "Nome da empresa titular",
  "period": {
    "start": "YYYY-MM-DD",
    "end": "YYYY-MM-DD"
  },
  "transactions": [
    {
      "date": "YYYY-MM-DD",
      "description": "Descrição COMPLETA da operação",
      "document": "Número do documento ou null",
      "creditAmount": 9500.00,    // OBRIGATÓRIO: valor se crédito, null se débito
      "debitAmount": null,        // OBRIGATÓRIO: valor se débito, null se crédito
      "balance": 387065.88,
      "type": "credit",
      "amount": 9500.00,
      "category": "TED"
    }
  ],
  "summary": {
    "openingBalance": 377565.88,
    "closingBalance": 494328.46,
    "totalCredits": 122497.46,
    "totalDebits": 5734.88,
    "transactionCount": 10,
    "creditCount": 3,
    "debitCount": 7
  }
}

REGRA CRÍTICA DE DATAS:
- Se uma linha não tem data, USE A DATA DA LINHA ANTERIOR
- NUNCA deixe transação sem data
- Formato: YYYY-MM-DD

CAMPOS OBRIGATÓRIOS:
- creditAmount: valor positivo se crédito, null se débito
- debitAmount: valor positivo se débito, null se crédito
- Um dos dois SEMPRE será null, o outro terá valor

CATEGORIZAÇÃO:
- TED: "TED", "TRANSF ELET"
- PIX: "PIX"
- TRANSFERENCIA: "TRANSF CC"
- PAGAMENTO: "PAGTO", "COBRANCA"
- TARIFA: "TARIFA", "TAXA", "IOF"
- DEPOSITO: "DEPOSITO"
- CARTAO: "CARTAO", "VISA", "MASTER"
- OUTROS: demais casos

RESPONDA APENAS COM JSON VÁLIDO:
```

### **PASSO 5: Substituir Mock Data**
**Substitua o código** do node Mock Data pelo conteúdo de:
`/components/smart-processor-v3.js`

**Resultado:** Processamento inteligente (PDF real ou mock fallback)

## 🔄 FLUXO FINAL

```
[Chat Trigger] → [Input Router] → [IF: Has PDF?]
    (PDF+JSON)         ↓              ↓      ↓
                   Detecta tipo    [PDF]  [JSON]
                                    ↓      ↓
                              [Gemini] → [Smart Processor]
                                    ↓      ↓
                              [Response] ←─┘
```

## 🧪 COMO TESTAR

### **Teste 1: PDF Real**
```bash
curl -X POST "https://seu-webhook.com/chat/pdf-analyzer-v3" \
  -F "data=@extrato.pdf"
```
**Esperado:** Dados reais extraídos do PDF

### **Teste 2: Mock Fallback**
```bash
curl -X POST "https://seu-webhook.com/chat/pdf-analyzer-v3" \
  -H "Content-Type: application/json" \
  -d '{"test": true}'
```
**Esperado:** Dados mock v3.0

### **Teste 3: Debug**
```bash
curl -X POST "https://seu-webhook.com/chat/pdf-analyzer-v3" \
  -H "Content-Type: application/json" \
  -d '{"debug": true}'
```
**Esperado:** Informações do sistema

## 📊 ESTRUTURA PADRONIZADA v3.0

**Tanto PDF real quanto mock retornarão:**
```json
{
  "transactions": [
    {
      "date": "2020-01-02",
      "description": "TED-TRANSF ELET DISPON...",
      "document": "8640178",
      "creditAmount": 9500.00,  // <- NOVO CAMPO
      "debitAmount": null,      // <- NOVO CAMPO  
      "balance": 387065.88,
      "type": "credit",
      "amount": 9500.00,
      "category": "TED"
    }
  ]
}
```

## ✅ CHECKLIST DE IMPLEMENTAÇÃO

- [ ] Chat Trigger com `binaryData: true`
- [ ] Input Router: código de `input-router-pdf-fixed.js`
- [ ] Node IF: separa PDF vs JSON
- [ ] Gemini: prompt padronizado + binary input
- [ ] Smart Processor: código de `smart-processor-v3.js`
- [ ] Teste com PDF real
- [ ] Teste com mock fallback

## 🎯 RESULTADO FINAL

- ✅ **PDF real**: Análise via Gemini com estrutura v3.0
- ✅ **Mock fallback**: Dados simulados com estrutura v3.0  
- ✅ **Comandos**: debug, test, help funcionando
- ✅ **Estrutura unificada**: creditAmount/debitAmount sempre presente

**Status: Pronto para implementação completa!**