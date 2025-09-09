// CÓDIGO CORRIGIDO PARA MOCK DATA GENERATOR
// Use este código no node "Mock Data Generator" ou similar

const month = $json.month || 'Janeiro';
const year = $json.year || '2025';
const accountId = $json.accountId || 'mock-account';

console.log('Generating mock data for:', { month, year, accountId });

const mockData = {
  bank: 'BANCO BRADESCO S.A.',
  account: '12345-6',
  period: { 
    start: `${year}-01-01`, 
    end: `${year}-01-31` 
  },
  transactions: [
    { 
      date: `${year}-01-03`, 
      description: 'TED RECEBIDA CLIENTE ABC', 
      amount: 5000.00, 
      type: 'credit', 
      balance: 15000.00 
    },
    { 
      date: `${year}-01-05`, 
      description: 'PAGTO FORNECEDOR XYZ', 
      amount: -1500.00, 
      type: 'debit', 
      balance: 13500.00 
    },
    { 
      date: `${year}-01-10`, 
      description: 'TARIFA BANCARIA', 
      amount: -45.00, 
      type: 'debit', 
      balance: 13455.00 
    },
    { 
      date: `${year}-01-15`, 
      description: 'PIX RECEBIDO VENDAS', 
      amount: 2750.00, 
      type: 'credit', 
      balance: 16205.00 
    },
    { 
      date: `${year}-01-20`, 
      description: 'PAGAMENTO BOLETO', 
      amount: -890.00, 
      type: 'debit', 
      balance: 15315.00 
    },
    { 
      date: `${year}-01-25`, 
      description: 'DEPOSITO DINHEIRO', 
      amount: 1200.00, 
      type: 'credit', 
      balance: 16515.00 
    },
    { 
      date: `${year}-01-30`, 
      description: 'TARIFA MENSAL', 
      amount: -120.00, 
      type: 'debit', 
      balance: 16395.00 
    }
  ],
  summary: {
    openingBalance: 10000.00,
    closingBalance: 16395.00,
    totalCredits: 8950.00,
    totalDebits: 2555.00,
    transactionCount: 7
  }
};

return [{
  success: true,
  source: 'mock',
  operation: 'mock_data_generated',
  accountId: accountId,
  month: month,
  year: year,
  extractedData: mockData,
  timestamp: new Date().toISOString()
}];