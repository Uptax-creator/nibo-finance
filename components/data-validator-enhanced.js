// DATA VALIDATOR & QUALITY CHECK - VERSÃO ENHANCED
// Node: Data Validator & Quality Check (NOVO - adicionar após Process Response)

console.log('=== DATA VALIDATOR & QUALITY CHECK v2.0 ===');

const input = $json;
const data = input.extractedData || input.bankData || input;
const processingStartTime = input.startTime || Date.now();

// Função de validação robusta
function performComprehensiveValidation(extractedData) {
  console.log('Iniciando validação completa dos dados extraídos...');
  
  if (!extractedData || typeof extractedData !== 'object') {
    return {
      isValid: false,
      score: 0,
      level: 'CRITICAL',
      errors: ['Dados não encontrados ou formato inválido'],
      canProceed: false
    };
  }
  
  const validations = {
    // VALIDAÇÕES ESTRUTURAIS (Obrigatórias)
    hasBank: !!(extractedData.bank && typeof extractedData.bank === 'string' && extractedData.bank.trim().length > 3),
    hasAccount: !!(extractedData.account && /\d+.*\d+/.test(extractedData.account)),
    hasAgency: !!(extractedData.agency && /\d{3,5}/.test(extractedData.agency.toString())),
    hasTransactions: !!(Array.isArray(extractedData.transactions) && extractedData.transactions.length > 0),
    hasPeriod: !!(extractedData.period && extractedData.period.start && extractedData.period.end),
    hasSummary: !!(extractedData.summary && typeof extractedData.summary === 'object'),
    
    // VALIDAÇÕES DE QUALIDADE DOS DADOS
    validDates: extractedData.transactions ? extractedData.transactions.every(t => {
      if (!t.date) return false;
      const dateMatch = /^\d{4}-\d{2}-\d{2}$/.test(t.date);
      if (!dateMatch) return false;
      const dateObj = new Date(t.date);
      return !isNaN(dateObj.getTime()) && dateObj.getFullYear() >= 2000;
    }) : false,
    
    validAmounts: extractedData.transactions ? extractedData.transactions.every(t => {
      return typeof t.amount === 'number' && 
             !isNaN(t.amount) && 
             t.amount !== 0 && 
             Math.abs(t.amount) < 1000000; // Max R$ 1M por transação
    }) : false,
    
    validBalances: extractedData.transactions ? extractedData.transactions.every(t => {
      return typeof t.balance === 'number' && 
             !isNaN(t.balance) && 
             Math.abs(t.balance) < 10000000; // Max R$ 10M saldo
    }) : false,
    
    validTypes: extractedData.transactions ? extractedData.transactions.every(t => 
      ['debit', 'credit'].includes(t.type)
    ) : false,
    
    validDescriptions: extractedData.transactions ? extractedData.transactions.every(t => 
      t.description && t.description.trim().length > 0
    ) : false,
    
    // VALIDAÇÕES MATEMÁTICAS AVANÇADAS
    balanceConsistency: (() => {
      if (!extractedData.summary || !extractedData.transactions) return false;
      
      const { openingBalance, closingBalance, totalCredits, totalDebits } = extractedData.summary;
      
      // Verificar se todos os valores existem e são números
      if (typeof openingBalance !== 'number' || typeof closingBalance !== 'number' || 
          typeof totalCredits !== 'number' || typeof totalDebits !== 'number') {
        return false;
      }
      
      // Calcular balanço esperado
      const calculatedBalance = openingBalance + totalCredits - Math.abs(totalDebits);
      const difference = Math.abs(calculatedBalance - closingBalance);
      
      // Tolerância de R$ 5,00 para arredondamentos
      return difference < 5.00;
    })(),
    
    transactionCountMatch: (() => {
      if (!extractedData.summary || !extractedData.transactions) return false;
      return Math.abs(extractedData.summary.transactionCount - extractedData.transactions.length) <= 1;
    })(),
    
    sequentialBalances: (() => {
      if (!extractedData.transactions || extractedData.transactions.length < 2) return true;
      
      // Verificar se os saldos fazem sentido sequencialmente
      for (let i = 1; i < extractedData.transactions.length; i++) {
        const prev = extractedData.transactions[i-1];
        const curr = extractedData.transactions[i];
        
        const expectedBalance = prev.balance + curr.amount;
        const difference = Math.abs(expectedBalance - curr.balance);
        
        // Se diferença > R$ 10, pode haver problema na sequência
        if (difference > 10) return false;
      }
      return true;
    })(),
    
    // VALIDAÇÕES DE CONTEXTO BANCÁRIO
    validBankName: (() => {
      if (!extractedData.bank) return false;
      const commonBanks = ['BRADESCO', 'ITAU', 'BRASIL', 'SANTANDER', 'CAIXA', 'INTER', 'NUBANK', 'XP'];
      return commonBanks.some(bank => extractedData.bank.toUpperCase().includes(bank));
    })(),
    
    reasonablePeriod: (() => {
      if (!extractedData.period) return false;
      const start = new Date(extractedData.period.start);
      const end = new Date(extractedData.period.end);
      const diffDays = (end - start) / (1000 * 60 * 60 * 24);
      // Período razoável: 1 dia a 2 anos
      return diffDays >= 1 && diffDays <= 730;
    })()
  };
  
  // Coletar erros específicos
  const errors = [];
  const warnings = [];
  const criticalIssues = [];
  
  // Erros críticos (impedem o processamento)
  if (!validations.hasBank) criticalIssues.push('Nome do banco não identificado');
  if (!validations.hasAccount) criticalIssues.push('Número da conta inválido');
  if (!validations.hasTransactions) criticalIssues.push('Nenhuma transação encontrada');
  
  // Erros graves (afetam qualidade)
  if (!validations.validDates) errors.push('Datas em formato inválido ou inconsistente');
  if (!validations.validAmounts) errors.push('Valores monetários inválidos ou suspeitos');
  if (!validations.validTypes) errors.push('Tipos de transação inválidos (deve ser debit/credit)');
  if (!validations.validDescriptions) errors.push('Descrições de transação vazias ou inválidas');
  if (!validations.hasPeriod) errors.push('Período do extrato não identificado');
  if (!validations.hasSummary) errors.push('Resumo financeiro incompleto');
  
  // Warnings (problemas menores)
  if (!validations.hasAgency) warnings.push('Número da agência não identificado');
  if (!validations.balanceConsistency) warnings.push('Inconsistência matemática no balanço');
  if (!validations.transactionCountMatch) warnings.push('Contagem de transações não confere');
  if (!validations.validBalances) warnings.push('Saldos com valores suspeitos');
  if (!validations.sequentialBalances) warnings.push('Sequência de saldos inconsistente');
  if (!validations.validBankName) warnings.push('Nome do banco não reconhecido');
  if (!validations.reasonablePeriod) warnings.push('Período do extrato fora do esperado');
  
  // Calcular pontuação
  const totalChecks = Object.keys(validations).length;
  const passedChecks = Object.values(validations).filter(v => v).length;
  const score = passedChecks / totalChecks;
  
  // Determinar nível de qualidade
  let level = 'EXCELLENT';
  let canProceed = true;
  
  if (criticalIssues.length > 0) {
    level = 'CRITICAL';
    canProceed = false;
  } else if (errors.length > 3 || score < 0.6) {
    level = 'POOR';
    canProceed = false;
  } else if (errors.length > 0 || score < 0.8) {
    level = 'ACCEPTABLE';
    canProceed = true;
  } else if (warnings.length > 2 || score < 0.9) {
    level = 'GOOD';
    canProceed = true;
  }
  
  return {
    isValid: canProceed,
    score: score,
    level: level,
    canProceed: canProceed,
    validations: validations,
    criticalIssues: criticalIssues,
    errors: errors,
    warnings: warnings,
    quality: {
      excellent: score >= 0.95,
      good: score >= 0.85,
      acceptable: score >= 0.7,
      poor: score < 0.7
    },
    stats: {
      totalChecks: totalChecks,
      passedChecks: passedChecks,
      failedChecks: totalChecks - passedChecks
    }
  };
}

// Executar validação completa
const validation = performComprehensiveValidation(data);

console.log('Resultado da validação:', {
  level: validation.level,
  score: Math.round(validation.score * 100) + '%',
  canProceed: validation.canProceed,
  criticalIssues: validation.criticalIssues.length,
  errors: validation.errors.length,
  warnings: validation.warnings.length
});

// Se dados são inválidos ou críticos
if (!validation.canProceed) {
  return [{
    success: false,
    component: 'data_validator_enhanced',
    error: 'VALIDATION_CRITICAL_FAILURE',
    level: validation.level,
    message: `Dados extraídos têm problemas críticos (Score: ${Math.round(validation.score * 100)}%)`,
    validation: validation,
    processingTime: Date.now() - processingStartTime,
    
    // Diagnóstico detalhado
    diagnosis: {
      criticalIssues: validation.criticalIssues,
      majorErrors: validation.errors,
      recommendations: [
        'Verificar se o PDF está legível e completo',
        'Confirmar se é um extrato bancário brasileiro válido',
        'Tentar com PDF de melhor qualidade/resolução',
        'Verificar se todas as páginas foram incluídas',
        ...validation.criticalIssues.map(issue => `CRÍTICO: ${issue}`),
        ...validation.errors.slice(0, 3).map(error => `Corrigir: ${error}`)
      ]
    },
    
    canRetry: validation.level !== 'CRITICAL',
    requiresManualReview: validation.level === 'CRITICAL',
    timestamp: new Date().toISOString()
  }];
}

// Dados válidos - enriquecer e continuar
const enhancedData = {
  ...input,
  extractedData: data,
  validation: {
    ...validation,
    validatedAt: new Date().toISOString(),
    processingTime: Date.now() - processingStartTime,
    component: 'data_validator_enhanced',
    
    // Métricas adicionais para monitoramento
    metrics: {
      transactionCount: data.transactions?.length || 0,
      totalValue: Math.abs(data.summary?.totalCredits || 0) + Math.abs(data.summary?.totalDebits || 0),
      period: data.period,
      bank: data.bank,
      extractionQuality: validation.level
    }
  }
};

// Log de sucesso
console.log(`✅ Dados validados com sucesso!`, {
  level: validation.level,
  score: Math.round(validation.score * 100) + '%',
  transactionCount: data.transactions?.length || 0,
  warnings: validation.warnings.length
});

// Ainda assim, logar warnings se existirem
if (validation.warnings.length > 0) {
  console.log('⚠️ Warnings detectados:', validation.warnings);
}

return [enhancedData];