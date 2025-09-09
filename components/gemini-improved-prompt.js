// PROMPT MELHORADO PARA GEMINI PDF ANALYZER - VERSÃO 3.0
// CORREÇÃO: Problema das datas ausentes nos extratos bancários

const improvedPrompt = `Você é um especialista em análise de extratos bancários brasileiros. Analise este PDF e extraia TODOS os dados em formato JSON estruturado.

IMPORTANTE: Retorne APENAS JSON válido, sem explicações ou texto adicional.

PROBLEMA IDENTIFICADO E RESOLVIDO:
Em extratos bancários, muitas vezes a data só aparece na primeira transação do dia, e as demais transações do mesmo dia não repetem a data. Você DEVE implementar a regra de "REPETIR DATA ANTERIOR" para todas as transações sem data explícita.

REGRA CRÍTICA DE DATAS:
1. Se uma linha de transação não tiver data, use a data da transação anterior
2. Mantenha controle da "últimaDataProcessada" durante a análise
3. Aplique esta data para todas as transações subsequentes até encontrar uma nova data
4. NUNCA deixe uma transação sem data - sempre use a data anterior válida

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

ALGORITMO DE PROCESSAMENTO DE DATAS:
```
últimaDataProcessada = null
Para cada linha do extrato:
  Se linha contém nova data:
    últimaDataProcessada = nova data
    transação.date = últimaDataProcessada
  Senão:
    transação.date = últimaDataProcessada
```

EXEMPLO PRÁTICO:
```
02/01/2020  TED-TRANSF ELET DISPON     8640178    9.500,00    387.065,88
            TED-TRANSF ELET DISPON     8859630   63.239,02    450.304,90
            TRANSF CC PARA CC PJ       3111741   49.758,44    500.063,34
03/01/2020  TED DIF.TITUL.CC H.BANK    9238957   -1.300,00    493.028,46
            TED DIF.TITUL.CC H.BANK    9239083     -350,00    492.678,46
```

DEVE RESULTAR EM:
```json
[
  {"date": "2020-01-02", "description": "TED-TRANSF ELET DISPON", ...},
  {"date": "2020-01-02", "description": "TED-TRANSF ELET DISPON", ...},
  {"date": "2020-01-02", "description": "TRANSF CC PARA CC PJ", ...},
  {"date": "2020-01-03", "description": "TED DIF.TITUL.CC H.BANK", ...},
  {"date": "2020-01-03", "description": "TED DIF.TITUL.CC H.BANK", ...}
]
```

REGRAS CRÍTICAS DE EXTRAÇÃO:
1. **DATAS**: Se transação não tem data, use a data anterior (REGRA PRINCIPAL)
2. Valores NEGATIVOS para débitos (-), POSITIVOS para créditos (+)
3. Datas sempre formato YYYY-MM-DD (converter se necessário)
4. amount deve ser number preciso, não string
5. balance é o saldo APÓS cada transação
6. Para agência, procure padrões: "Ag: XXXX" ou "Agência XXXX"
7. Para conta, procure padrões: "CC: XXXXX-X" ou "Conta XXXXX-X"
8. Se dados não existirem, use null (não string "N/A")
9. Summary deve ser matematicamente consistente

CATEGORIZAÇÃO AUTOMÁTICA:
- TED: "TED", "TRANSF ELET", "TRANSFERÊNCIA ELETRÔNICA"
- PIX: "PIX", "INST PAYMENT"
- TARIFA: "TARIFA", "TAXA", "IOF", "TAR ", "ANUIDADE"
- DEPOSITO: "DEPOSITO", "DEP ", "CRÉDITO EM CONTA"
- PAGAMENTO: "PAGTO", "PAGAMENTO", "COBRANÇA"
- TRANSFERENCIA: "TRANSF CC", "TRANSFERÊNCIA"
- CARTAO: "CARTAO", "CARD", "VISA", "MASTER"
- OUTROS: qualquer coisa que não se encaixe acima

PADRÕES DE DATA EM EXTRATOS BRASILEIROS:
- DD/MM/YYYY (mais comum)
- DD/MM/YY
- YYYY-MM-DD
- DD-MM-YYYY

VALIDAÇÃO MATEMÁTICA:
saldoFinal = saldoInicial + totalCreditos - |totalDebitos|

IMPORTANTE: TODA TRANSAÇÃO DEVE TER UMA DATA VÁLIDA - NUNCA DEIXE CAMPO DATE VAZIO OU NULL!

RESPONDA APENAS COM O JSON VÁLIDO:`;

// Para uso no N8N, este prompt vai no campo "Text" do node Gemini
module.exports = improvedPrompt;