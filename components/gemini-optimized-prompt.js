// PROMPT OTIMIZADO PARA GEMINI PDF ANALYZER - VERSÃO 2.0
// Substitua no campo "Text" do node Gemini PDF Analyzer

const optimizedPrompt = `Você é um especialista em análise de extratos bancários brasileiros. Analise este PDF e extraia TODOS os dados em formato JSON estruturado.

IMPORTANTE: Retorne APENAS JSON válido, sem explicações ou texto adicional.

ESTRUTURA OBRIGATÓRIA:
{
  "bank": "Nome completo do banco (ex: BANCO BRADESCO S.A.)",
  "account": "Número da conta com dígito (formato: XXXXX-X)",
  "agency": "Número da agência (extrair do cabeçalho)",
  "company": "Nome da empresa/titular da conta",
  "period": {
    "start": "YYYY-MM-DD (primeiro dia do período)",
    "end": "YYYY-MM-DD (último dia do período)"
  },
  "transactions": [
    {
      "date": "YYYY-MM-DD",
      "description": "Descrição COMPLETA da transação (sem abreviações)",
      "document": "Número do documento/referência (se houver)",
      "amount": -1500.50,
      "type": "debit|credit",
      "balance": 10000.00,
      "category": "TED|PIX|TARIFA|DEPOSITO|PAGAMENTO|TRANSFERENCIA|CARTAO|OUTROS"
    }
  ],
  "summary": {
    "openingBalance": 10000.00,
    "closingBalance": 8500.50,
    "totalCredits": 5000.00,
    "totalDebits": 6500.50,
    "transactionCount": 25
  }
}

REGRAS CRÍTICAS DE EXTRAÇÃO:
1. Valores NEGATIVOS para débitos (-), POSITIVOS para créditos (+)
2. Datas sempre formato YYYY-MM-DD (converter se necessário)
3. amount deve ser number preciso, não string
4. balance é o saldo APÓS cada transação
5. Para agência, procure padrões: "Ag: XXXX" ou "Agência XXXX"
6. Para conta, procure padrões: "CC: XXXXX-X" ou "Conta XXXXX-X"
7. Se dados não existirem, use null (não string "N/A")
8. Summary deve ser matematicamente consistente

CATEGORIZAÇÃO AUTOMÁTICA:
- TED: "TED", "TRANSF ELET", "TRANSFERÊNCIA ELETRÔNICA"
- PIX: "PIX", "INST PAYMENT"
- TARIFA: "TARIFA", "TAXA", "IOF", "TAR "
- DEPOSITO: "DEPOSITO", "DEP ", "CRÉDITO EM CONTA"
- PAGAMENTO: "PAGTO", "PAGAMENTO", "COBRANÇA"
- TRANSFERENCIA: "TRANSF CC", "TRANSFERÊNCIA"
- CARTAO: "CARTAO", "CARD", "VISA", "MASTER"
- OUTROS: qualquer coisa que não se encaixe acima

VALIDAÇÃO MATEMÁTICA:
saldoFinal = saldoInicial + totalCreditos - |totalDebitos|

RESPONDA APENAS COM O JSON VÁLIDO:`;

// Para uso no N8N, este prompt vai no campo "Text" do node Gemini
module.exports = optimizedPrompt;