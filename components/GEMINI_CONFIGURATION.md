# 🤖 CONFIGURAÇÃO CORRETA DO GEMINI PARA PDF

## ❌ **PROBLEMA ATUAL:**
O Gemini está com **Input Type: Binary Files**, mas pode não estar recebendo os dados corretamente.

## ✅ **CONFIGURAÇÃO CORRETA:**

### **1. Input Type**
✅ **CORRETO:** `Binary Files` 

### **2. Binary Property Name**
🚨 **CRÍTICO:** Precisa coincidir com o que o Input Router detecta.

**Teste estas opções em ordem:**

#### **Opção 1: `data` (mais comum)**
```json
{
  "inputType": "binary",
  "binaryPropertyName": "data"
}
```

#### **Opção 2: `file` (webhook padrão)**
```json
{
  "inputType": "binary", 
  "binaryPropertyName": "file"
}
```

#### **Opção 3: `chatFile` (chat trigger)**
```json
{
  "inputType": "binary",
  "binaryPropertyName": "chatFile"
}
```

### **3. Como Descobrir o Nome Correto**

**PASSO 1:** Substitua o Input Router pelo código corrigido (`input-router-binary-fixed.js`)

**PASSO 2:** Teste com debug:
```json
{"debug": true}
```

**PASSO 3:** Faça upload de PDF e veja o log:
```json
{
  "binaryDetection": {
    "propertyName": "data",  // <- USE ESTE VALOR
    "availableProperties": ["data", "file"]
  }
}
```

**PASSO 4:** Configure o Gemini com o `propertyName` encontrado.

## 🔧 **CONFIGURAÇÕES ADICIONAIS DO GEMINI:**

### **Resource:** `Document`
### **Model:** `gemini-2.5-pro` ✅ (correto)
### **Text:** Seu prompt está perfeito ✅

### **Options (JSON):**
```json
{
  "maxOutputTokens": 10000,
  "temperature": 0.1,
  "topK": 1,
  "topP": 0.8
}
```

## 🧪 **TESTE DE VALIDAÇÃO:**

### **Teste 1: Debug Binary Detection**
```json
{"debug": true}
```
**Upload PDF** → deve mostrar:
- `detected: true`
- `propertyName: "data"` (ou outro)

### **Teste 2: Configurar Gemini**
Use o `propertyName` do teste anterior no campo **Binary Property Name**

### **Teste 3: Upload PDF Real**
Deve processar e retornar JSON com estrutura padronizada.

## 🚨 **TROUBLESHOOTING:**

### **Se binary detection = false:**
1. **Chat Trigger** não está configurado corretamente
2. Configure: `allowFileUploads: true, binaryData: true`

### **Se Gemini não recebe binary:**
1. **Binary Property Name** está errado
2. Use o debug para descobrir o nome correto

### **Se Gemini recebe mas não processa:**
1. Arquivo pode não ser PDF válido
2. Verificar se o prompt está sendo usado

## 📋 **CHECKLIST FINAL:**

- [ ] Input Router: código corrigido com debug binary
- [ ] Teste debug para descobrir `propertyName`
- [ ] Gemini: Binary Property Name = `propertyName` descoberto  
- [ ] Gemini: Input Type = Binary Files
- [ ] Teste com PDF real

**Status:** A configuração do Gemini está quase correta, só precisa do Binary Property Name correto!