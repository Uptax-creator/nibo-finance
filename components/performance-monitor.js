// PERFORMANCE MONITOR & ANALYTICS - VERSÃO COMPLETA
// Node: 📊 Performance Monitor (NOVO - adicionar no final do fluxo)

console.log('=== PERFORMANCE MONITOR & ANALYTICS v2.0 ===');

const data = $json;
const endTime = Date.now();
const startTime = data.startTime || data.monitoring?.startTime || endTime;
const processingTime = endTime - startTime;

// Extrair métricas de performance
const performanceMetrics = {
  // Métricas temporais
  processingTimeMs: processingTime,
  processingTimeSec: Math.round(processingTime / 1000 * 100) / 100,
  startTime: new Date(startTime).toISOString(),
  endTime: new Date(endTime).toISOString(),
  
  // Classificação de performance
  performanceLevel: processingTime < 10000 ? 'EXCELLENT' :    // < 10s
                   processingTime < 20000 ? 'GOOD' :          // < 20s  
                   processingTime < 30000 ? 'ACCEPTABLE' :    // < 30s
                   processingTime < 60000 ? 'SLOW' : 'CRITICAL', // > 60s
  
  isSlowProcessing: processingTime > 30000,
  isCriticallyslow: processingTime > 60000,
  
  // Métricas de dados processados
  transactionCount: data.extractedData?.transactions?.length || 
                   data.bankData?.transactions?.length || 
                   data.transactions?.length || 0,
                   
  fileSize: data.fileContent?.length || 
           data.fileInfo?.size || 0,
           
  fileSizeKB: Math.round((data.fileContent?.length || data.fileInfo?.size || 0) / 1024 * 100) / 100,
  
  // Métricas de qualidade
  validationScore: data.validation?.score || 0,
  validationLevel: data.validation?.level || 'UNKNOWN',
  
  hasErrors: !data.success || !!data.error || data.validation?.level === 'CRITICAL',
  hasWarnings: (data.validation?.warnings?.length || 0) > 0,
  
  retryCount: data.retryCount || 0,
  errorCategory: data.errorCategory || 'none'
};

// Análise detalhada da operação
const operationAnalysis = {
  source: data.source || 'unknown',
  operation: data.operation || 'unknown',
  component: data.component || 'component2_conciliacao_financeira',
  
  // Métricas bancárias específicas
  bankMetrics: {
    bank: data.extractedData?.bank || data.bankData?.bank || 'unknown',
    account: data.extractedData?.account || data.bankData?.account || 'unknown',
    agency: data.extractedData?.agency || data.bankData?.agency || 'unknown',
    
    // Período processado
    period: data.extractedData?.period || data.bankData?.period || {},
    
    // Valores financeiros
    totalCredits: data.extractedData?.summary?.totalCredits || 
                 data.bankData?.summary?.totalCredits || 0,
    totalDebits: Math.abs(data.extractedData?.summary?.totalDebits || 
                         data.bankData?.summary?.totalDebits || 0),
    balanceRange: {
      opening: data.extractedData?.summary?.openingBalance || 
              data.bankData?.summary?.openingBalance || 0,
      closing: data.extractedData?.summary?.closingBalance || 
              data.bankData?.summary?.closingBalance || 0
    }
  },
  
  // Análise de eficiência  
  efficiency: {
    transactionsPerSecond: performanceMetrics.transactionCount / Math.max(performanceMetrics.processingTimeSec, 1),
    bytesPerSecond: performanceMetrics.fileSize / Math.max(performanceMetrics.processingTimeSec, 1),
    
    // Classificar eficiência
    efficiencyRating: (() => {
      const tps = performanceMetrics.transactionCount / Math.max(performanceMetrics.processingTimeSec, 1);
      if (tps > 10) return 'EXCELLENT';
      if (tps > 5) return 'GOOD';
      if (tps > 2) return 'ACCEPTABLE';
      if (tps > 0.5) return 'SLOW';
      return 'CRITICAL';
    })()
  }
};

// Determinar status geral da operação
const overallStatus = {
  success: data.success !== false && !performanceMetrics.hasErrors,
  level: performanceMetrics.hasErrors ? 'ERROR' :
         performanceMetrics.isCriticallylow ? 'CRITICAL' :
         performanceMetrics.isSlowProcessing ? 'WARNING' :
         performanceMetrics.hasWarnings ? 'WARNING' : 'SUCCESS',
         
  message: performanceMetrics.hasErrors ? 'Processamento falhou com erros' :
           performanceMetrics.isCriticallylow ? 'Processamento extremamente lento' :
           performanceMetrics.isSlowProcessing ? 'Processamento mais lento que o esperado' :
           performanceMetrics.hasWarnings ? 'Processamento concluído com avisos' :
           'Processamento concluído com sucesso'
};

// Criar entrada de log estruturada para analytics
const analyticsLog = {
  // Identificação
  component: 'component2_conciliacao_financeira',
  version: '2.0.0',
  instanceId: process.env.N8N_INSTANCE_ID || 'unknown',
  workflowId: process.env.N8N_WORKFLOW_ID || 'unknown',
  executionId: process.env.N8N_EXECUTION_ID || 'unknown',
  
  // Timestamp e identificação do usuário
  timestamp: new Date().toISOString(),
  date: new Date().toISOString().split('T')[0], // Para agregação diária
  userId: data.accountId || 'anonymous',
  sessionId: data.sessionId || 'unknown',
  
  // Métricas de performance
  performance: performanceMetrics,
  operation: operationAnalysis,
  status: overallStatus,
  
  // Contexto do processamento
  context: {
    inputSource: data.source,
    operationType: data.operation,
    hasValidation: !!data.validation,
    hasBinaryData: !!(data.fileInfo || data.hasPdfBinary),
    processingPath: data.processingPath || [],
    
    // Flags para filtros
    isSuccessful: overallStatus.success,
    isSlowProcessing: performanceMetrics.isSlowProcessing,
    hasQualityIssues: performanceMetrics.validationScore < 0.8,
    requiresAttention: !overallStatus.success || performanceMetrics.isSlowProcessing
  }
};

// Log principal para analytics/monitoring
console.log('📊 ANALYTICS_LOG:', JSON.stringify(analyticsLog, null, 2));

// Alertas baseados em métricas
const alerts = [];

// Alerta crítico - falha no processamento
if (!overallStatus.success) {
  alerts.push({
    level: 'CRITICAL',
    type: 'PROCESSING_FAILURE',
    message: `Falha no processamento: ${data.error || 'Erro desconhecido'}`,
    component: operationAnalysis.component,
    userId: data.accountId,
    metrics: {
      processingTime: performanceMetrics.processingTimeSec,
      retryCount: performanceMetrics.retryCount,
      errorCategory: performanceMetrics.errorCategory
    },
    timestamp: new Date().toISOString()
  });
}

// Alerta de performance - processamento muito lento
if (performanceMetrics.isCriticallylow) {
  alerts.push({
    level: 'CRITICAL',
    type: 'CRITICAL_PERFORMANCE',
    message: `Processamento extremamente lento: ${performanceMetrics.processingTimeSec}s`,
    threshold: '60s',
    actual: `${performanceMetrics.processingTimeSec}s`,
    possibleCauses: [
      'Arquivo PDF muito grande ou complexo',
      'API do Gemini com latência alta',
      'Problemas de conectividade',
      'Sobrecarga do servidor'
    ],
    timestamp: new Date().toISOString()
  });
}

// Alerta de performance - processamento lento
if (performanceMetrics.isSlowProcessing && !performanceMetrics.isCriticallylow) {
  alerts.push({
    level: 'WARNING', 
    type: 'SLOW_PERFORMANCE',
    message: `Processamento lento detectado: ${performanceMetrics.processingTimeSec}s`,
    threshold: '30s',
    actual: `${performanceMetrics.processingTimeSec}s`,
    recommendation: 'Monitorar tendência de performance',
    timestamp: new Date().toISOString()
  });
}

// Alerta de qualidade - dados com baixa precisão
if (performanceMetrics.validationScore > 0 && performanceMetrics.validationScore < 0.8) {
  alerts.push({
    level: 'WARNING',
    type: 'DATA_QUALITY_ISSUE', 
    message: `Qualidade dos dados abaixo do esperado: ${Math.round(performanceMetrics.validationScore * 100)}%`,
    threshold: '80%',
    actual: `${Math.round(performanceMetrics.validationScore * 100)}%`,
    impact: 'Dados podem precisar de revisão manual',
    timestamp: new Date().toISOString()
  });
}

// Alerta de eficiência - processamento pouco eficiente
if (operationAnalysis.efficiency.efficiencyRating === 'SLOW' || operationAnalysis.efficiency.efficiencyRating === 'CRITICAL') {
  alerts.push({
    level: 'INFO',
    type: 'EFFICIENCY_WARNING',
    message: `Eficiência de processamento baixa: ${operationAnalysis.efficiency.transactionsPerSecond.toFixed(2)} transações/segundo`,
    recommendation: 'Considerar otimizações no prompt do Gemini ou estrutura do workflow',
    timestamp: new Date().toISOString()
  });
}

// Log de alertas se existirem
if (alerts.length > 0) {
  console.log('🚨 ALERTS_TRIGGERED:', JSON.stringify(alerts, null, 2));
  
  // Aqui você pode integrar com sistemas de notificação
  // Slack, email, webhook de monitoramento, etc.
}

// Estatísticas para dashboard em tempo real
const dashboardStats = {
  currentStatus: overallStatus.level,
  processingTime: performanceMetrics.processingTimeSec,
  transactionCount: performanceMetrics.transactionCount,
  validationScore: Math.round(performanceMetrics.validationScore * 100),
  bank: operationAnalysis.bankMetrics.bank,
  totalValue: operationAnalysis.bankMetrics.totalCredits + operationAnalysis.bankMetrics.totalDebits,
  alertCount: alerts.length,
  timestamp: new Date().toISOString()
};

console.log('📈 DASHBOARD_STATS:', JSON.stringify(dashboardStats, null, 2));

// Retornar dados originais enriquecidos com monitoramento
const enhancedResponse = {
  ...data,
  
  // Adicionar informações de monitoramento
  monitoring: {
    performance: performanceMetrics,
    analysis: operationAnalysis,
    status: overallStatus,
    alerts: alerts,
    analytics: analyticsLog,
    dashboard: dashboardStats,
    monitoredAt: new Date().toISOString(),
    component: 'performance_monitor_v2'
  }
};

// Log de conclusão
console.log(`✅ Monitoramento concluído:`, {
  status: overallStatus.level,
  time: `${performanceMetrics.processingTimeSec}s`,
  transactions: performanceMetrics.transactionCount,
  quality: `${Math.round(performanceMetrics.validationScore * 100)}%`,
  alerts: alerts.length
});

return [enhancedResponse];