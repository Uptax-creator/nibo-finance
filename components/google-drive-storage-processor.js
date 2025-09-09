// CÓDIGO PARA PROCESSAMENTO E ARMAZENAMENTO NO GOOGLE DRIVE
// Use este código no node "Google Drive Storage Processor"

console.log('=== GOOGLE DRIVE STORAGE PROCESSOR ===');

const extractedData = $json.extractedData || $json;
const source = $json.source || 'unknown';

// Validar dados
if (!extractedData || !extractedData.transactions) {
  return [{
    success: false,
    error: 'Missing Data',
    message: 'Dados de transações não encontrados',
    timestamp: new Date().toISOString()
  }];
}

// Extrair informações do banco a partir dos dados
const bankInfo = extractedData.bank || 'BANCO_DESCONHECIDO';
const accountInfo = extractedData.account || '0000-0';
const period = extractedData.period || { start: '2025-01-01', end: '2025-01-31' };

// Parsing da conta para extrair agência (se possível)
// Formato esperado: "12345-6" ou informação na descrição
let agencia = '0000';
let conta = accountInfo.replace('-', '');

// Se tiver informação de agência nos dados, extrair
if (extractedData.bank && extractedData.bank.includes('Ag:')) {
  const agMatch = extractedData.bank.match(/Ag:\s*(\d+)/);
  if (agMatch) agencia = agMatch[1];
}

// Determinar banco a partir do nome
let bankCode = 'UNKNOWN';
if (bankInfo.includes('BRADESCO')) bankCode = 'Bradesco';
else if (bankInfo.includes('ITAU')) bankCode = 'Itau';
else if (bankInfo.includes('BRASIL')) bankCode = 'BancoBrasil';
else if (bankInfo.includes('SANTANDER')) bankCode = 'Santander';
else if (bankInfo.includes('CAIXA')) bankCode = 'Caixa';

// Extrair ano e mês do período
const startDate = new Date(period.start);
const year = startDate.getFullYear();
const month = String(startDate.getMonth() + 1).padStart(2, '0');

// Criar nome do arquivo: Bradesco_2029_32610-0_2020_01.json
const fileName = `${bankCode}_${agencia}_${conta}_${year}_${month}.json`;

// Processar transações no formato: Data_Lancamento_Dcto_Credito_Debito_Saldo
const processedTransactions = extractedData.transactions.map(transaction => {
  const data = transaction.date || '';
  const lancamento = transaction.description || '';
  const dcto = transaction.document || transaction.dcto || '';
  const credito = transaction.type === 'credit' ? Math.abs(transaction.amount) : 0;
  const debito = transaction.type === 'debit' ? Math.abs(transaction.amount) : 0;
  const saldo = transaction.balance || 0;
  
  return {
    data,
    lancamento,
    dcto,
    credito,
    debito,
    saldo,
    originalData: transaction
  };
});

// Criar estrutura final do arquivo JSON
const fileContent = {
  metadata: {
    banco: bankCode,
    agencia: agencia,
    conta: conta,
    ano: year,
    mes: month,
    fileName: fileName,
    empresa: extractedData.company || 'N/A',
    periodo: period,
    processedAt: new Date().toISOString(),
    source: source
  },
  resumo: {
    ...extractedData.summary,
    totalTransacoes: processedTransactions.length,
    saldoInicial: extractedData.summary?.openingBalance || 0,
    saldoFinal: extractedData.summary?.closingBalance || 0,
    totalCreditos: extractedData.summary?.totalCredits || 0,
    totalDebitos: Math.abs(extractedData.summary?.totalDebits || 0)
  },
  transacoes: processedTransactions,
  estruturaOriginal: extractedData
};

console.log(`Arquivo preparado: ${fileName}`);
console.log(`Transações processadas: ${processedTransactions.length}`);

// Retornar dados para o Google Drive
return [{
  success: true,
  fileName: fileName,
  folderPath: `Extratos_Bancarios/${bankCode}_${agencia}_${conta}`,
  fileContent: JSON.stringify(fileContent, null, 2),
  contentType: 'application/json',
  metadata: fileContent.metadata,
  summary: fileContent.resumo,
  message: `Arquivo ${fileName} preparado para upload no Google Drive`,
  driveStructure: {
    rootFolder: 'Extratos_Bancarios',
    bankFolder: `${bankCode}_${agencia}_${conta}`,
    fileName: fileName
  },
  timestamp: new Date().toISOString()
}];