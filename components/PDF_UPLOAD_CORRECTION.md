# 🔧 CORREÇÃO: Upload de PDF no N8N

## ❌ Problema: "This operation expects the node's input data to contain a binary file 'data'"

Este erro acontece porque o workflow está configurado corretamente para processar PDFs, mas há problemas na configuração do Chat Trigger ou na forma como você está testando.

## ✅ SOLUÇÕES:

### **1. CONFIGURAR CHAT TRIGGER PARA PDF**

No node **Chat Trigger**, você precisa configurar:

#### **Configuração Básica:**
```json
{
  "parameters": {
    "httpMethod": "POST",
    "path": "chat/pdf-analyzer",
    "responseMode": "responseNode",
    "options": {
      "binaryData": true,      // <- IMPORTANTE
      "rawBody": false
    }
  }
}
```

#### **Configuração Avançada:**
1. **Abra o Chat Trigger node**
2. **Vá em "Options"**
3. **Ative "Binary Data"** ✅
4. **Configure "Binary Property Name": "data"**

### **2. CONFIGURAR ROTEAMENTO INTELIGENTE**

Atualize o Input Router para detectar se tem PDF ou não:

```javascript
// INPUT ROUTER v3.0 - SUPORTE PDF + JSON
console.log('=== INPUT ROUTER v3.0 - PDF + JSON ===');

const input = $json;
const hasBinary = $binary && $binary.data;

console.log('Input:', input);
console.log('Has Binary:', hasBinary);

// EXTRAIR CAMPOS
const chatMessage = input.chatInput || input.message || input.text || '';
const debugMode = input.debug === true;
const testMode = input.test === true;

// MODO DEBUG
if (debugMode) {
  return [{
    success: true,
    mode: 'DEBUG',
    component: 'PDF Analyzer v3.0',
    message: 'Component funcionando - suporte PDF ativo',
    hasBinary: hasBinary,
    canProcessPDF: true,
    timestamp: new Date().toISOString()
  }];
}

// PDF UPLOAD DETECTADO
if (hasBinary) {
  console.log('PDF detectado - enviando para processamento');
  return [{
    source: 'pdf_upload',
    operation: 'analyze_pdf',
    hasPdfBinary: true,
    fileSize: $binary.data.data?.length || 0,
    fileName: $binary.data.fileName || 'upload.pdf',
    mimeType: $binary.data.mimeType || 'application/pdf',
    binaryData: $binary.data  // Passa dados do PDF
  }];
}

// CHAT: help
if (chatMessage === 'help') {
  return [{
    source: 'chat',
    operation: 'help',
    response: 'Upload um PDF ou use: debug, test, mock',
    pdfSupport: true
  }];
}

// CHAT: test (sem PDF)
if (chatMessage === 'test' || testMode) {
  return [{
    source: 'chat',
    operation: 'test_without_pdf',
    message: 'Teste sem PDF - use mock data',
    shouldUseMockData: true
  }];
}

// DEFAULT
return [{
  success: true,
  operation: 'guidance',
  message: 'Faça upload de um PDF para análise ou use comandos: help, debug, test',
  acceptedFormats: ['PDF'],
  supportedCommands: ['help', 'debug', 'test']
}];
```

### **3. CONFIGURAR CONDIÇÃO NO WORKFLOW**

Adicione um node **IF/Switch** após o Input Router:

```javascript
// CONDIÇÃO: TEM PDF?
const hasPdf = $json.operation === 'analyze_pdf' && $json.hasPdfBinary;

if (hasPdf) {
  // Rota 1: Processar PDF com Gemini
  return [{ processPDF: true, ...input }];
} else {
  // Rota 2: Usar Mock Data ou Help
  return [{ useMockData: true, ...input }];
}
```

### **4. CONFIGURAR NODE GEMINI PARA PDF**

No node **Gemini PDF Analyzer**:

#### **Input Configuration:**
- **Binary Property**: `data` ou `binaryData`
- **Input Type**: `Binary`

#### **Prompt Configuration:**
Use o prompt padronizado que criamos:
```
Você é um especialista em análise de extratos bancários brasileiros. 

Analise este PDF e extraia dados na estrutura:
{
  "bank": "...",
  "transactions": [
    {
      "date": "YYYY-MM-DD",
      "description": "...",
      "document": "...",
      "creditAmount": 1000.00,
      "debitAmount": null,
      "balance": 10000.00,
      "type": "credit",
      "amount": 1000.00,
      "category": "TED"
    }
  ]
}

REGRA CRÍTICA: Se linha sem data, repetir data anterior.
```

### **5. COMO TESTAR CORRETAMENTE**

#### **Teste com PDF:**
1. **Use um cliente HTTP** (Postman, Insomnia)
2. **Faça POST** para: `https://seu-n8n.com/webhook/chat/pdf-analyzer`
3. **Envie como multipart/form-data:**
   ```
   Content-Type: multipart/form-data
   
   data: [arquivo PDF]
   ```

#### **Teste sem PDF:**
```json
{
  "chatInput": "test",
  "debug": true
}
```

### **6. ESTRUTURA DO WORKFLOW CORRETA**

```
[Chat Trigger] → [Input Router] → [IF: Has PDF?]
     ↓                               ↓         ↓
[Binary Data]                   [Gemini]   [Mock Data]
                                    ↓         ↓
                               [Response] ← [Merge]
```

## 🎯 RESULTADO ESPERADO:

- ✅ **Com PDF**: Processa via Gemini com estrutura padronizada
- ✅ **Sem PDF**: Retorna mock data ou help
- ✅ **Debug/Test**: Funciona sem erro
- ✅ **Binary error**: Resolvido

## 📋 CHECKLIST:

- [ ] Chat Trigger com `binaryData: true`
- [ ] Input Router detecta PDF vs JSON
- [ ] Node IF separa as rotas
- [ ] Gemini configurado para binary input
- [ ] Mock data como fallback
- [ ] Teste com cliente HTTP