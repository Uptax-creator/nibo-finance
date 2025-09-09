// ERROR HANDLER & RETRY LOGIC - COMPREHENSIVE VERSION
// Node: Error Handler & Retry Logic (NOVO - adicionar após cada node crítico)

console.log('=== ERROR HANDLER & RETRY LOGIC v2.0 ===');

const input = $json;
const hasError = !!(input.error || input.success === false || input.level === 'CRITICAL');
const retryCount = input.retryCount || 0;
const maxRetries = 3;
const component = input.component || 'unknown';
const startTime = input.startTime || Date.now();

// Classificar tipos de erro
const errorClassification = {
  // Erros recuperáveis (pode tentar novamente)
  recoverable: [
    'NETWORK_ERROR', 'TIMEOUT_ERROR', 'RATE_LIMIT', 'TEMPORARY_FAILURE',
    'GEMINI_BUSY', 'DRIVE_QUOTA_EXCEEDED', 'CONNECTION_RESET',
    'SERVICE_UNAVAILABLE', 'INTERNAL_SERVER_ERROR'
  ],
  
  // Erros de configuração (precisa correção manual)
  configuration: [
    'INVALID_CREDENTIALS', 'API_KEY_INVALID', 'PERMISSION_DENIED',
    'INVALID_CONFIG', 'MISSING_CREDENTIALS'
  ],
  
  // Erros de dados (problema com input do usuário)
  dataIssues: [
    'VALIDATION_FAILED', 'INVALID_PDF', 'CORRUPTED_FILE',
    'UNSUPPORTED_FORMAT', 'FILE_TOO_LARGE', 'EMPTY_FILE'
  ],
  
  // Erros críticos do sistema (requer intervenção)
  critical: [
    'VALIDATION_CRITICAL_FAILURE', 'SYSTEM_ERROR', 'OUT_OF_MEMORY',
    'DISK_FULL', 'DATABASE_ERROR'
  ]
};

// Determinar categoria do erro
function categorizeError(errorMessage) {
  const errorStr = (errorMessage || '').toString().toLowerCase();
  
  for (const [category, errorTypes] of Object.entries(errorClassification)) {
    if (errorTypes.some(type => errorStr.includes(type.toLowerCase()))) {
      return category;
    }
  }
  
  return 'unknown';
}

// Log detalhado do estado atual
console.log('Estado atual:', {
  hasError,
  component,
  errorType: input.error,
  retryCount,
  maxRetries,
  timestamp: new Date().toISOString()
});

// Se não há erro, continuar fluxo normal
if (!hasError) {
  console.log('✅ Sem erros detectados - continuando fluxo');
  return [input];
}

// Analisar o erro
const errorCategory = categorizeError(input.error);
const isRecoverable = errorCategory === 'recoverable';
const canRetry = isRecoverable && retryCount < maxRetries;

console.log('Análise do erro:', {
  category: errorCategory,
  isRecoverable,
  canRetry,
  retryAttempt: retryCount + 1
});

// Construir contexto de erro detalhado
const errorContext = {
  originalError: input.error,
  errorCategory: errorCategory,
  component: component,
  retryCount: retryCount,
  maxRetries: maxRetries,
  processingTime: Date.now() - startTime,
  timestamp: new Date().toISOString(),
  
  // Dados de contexto para debugging
  inputData: {
    source: input.source,
    operation: input.operation,
    accountId: input.accountId,
    hasFile: !!(input.fileInfo || input.hasPdfBinary)
  }
};

// Se pode tentar novamente
if (canRetry) {
  const nextRetry = retryCount + 1;
  const retryDelay = Math.min(Math.pow(2, retryCount) * 1000, 30000); // Exponential backoff, max 30s
  
  console.log(`🔄 Tentando novamente (${nextRetry}/${maxRetries}) após ${retryDelay}ms`);
  
  return [{
    ...input,
    retryCount: nextRetry,
    retryDelay: retryDelay,
    operation: 'retry',
    originalOperation: input.operation || 'unknown',
    retryReason: input.error,
    retryTimestamp: new Date().toISOString(),
    component: 'error_handler_comprehensive',
    
    // Manter contexto original
    originalData: {
      ...input,
      retryContext: errorContext
    }
  }];
}

// Erro final - construir resposta detalhada de falha
const troubleshootingGuide = {
  recoverable: {
    title: 'Erro de Conectividade/Temporário',
    steps: [
      'Verificar conexão com internet',
      'Confirmar status das APIs (Gemini, Google Drive)',
      'Aguardar alguns minutos e tentar novamente',
      'Verificar se não há manutenção programada'
    ]
  },
  
  configuration: {
    title: 'Erro de Configuração',
    steps: [
      'Verificar credenciais do Gemini API',
      'Confirmar credenciais do Google Drive',
      'Validar permissões de acesso',
      'Verificar se as APIs estão habilitadas no Google Cloud Console'
    ]
  },
  
  dataIssues: {
    title: 'Problema com os Dados',
    steps: [
      'Verificar se o arquivo é um PDF válido',
      'Confirmar se é um extrato bancário brasileiro',
      'Tentar com PDF de melhor qualidade',
      'Verificar se o arquivo não está corrompido',
      'Confirmar se o tamanho está dentro do limite (10MB)'
    ]
  },
  
  critical: {
    title: 'Erro Crítico do Sistema',
    steps: [
      'Notificar administrador do sistema',
      'Verificar logs detalhados do N8N',
      'Verificar recursos do servidor (CPU, memória, disco)',
      'Considerar reiniciar os serviços se necessário'
    ]
  },
  
  unknown: {
    title: 'Erro Desconhecido',
    steps: [
      'Verificar logs detalhados',
      'Tentar executar workflow manualmente',
      'Verificar se todos os nodes estão configurados',
      'Entrar em contato com suporte técnico'
    ]
  }
};

// Construir resposta final de erro
const finalErrorResponse = {
  success: false,
  component: 'error_handler_comprehensive',
  errorCategory: errorCategory,
  finalError: true,
  requiresAttention: true,
  
  // Detalhes do erro
  error: {
    type: errorCategory,
    message: input.error || 'Erro desconhecido',
    originalError: input.error,
    component: component,
    retryCount: retryCount,
    maxRetriesExceeded: retryCount >= maxRetries,
    isRecoverable: isRecoverable
  },
  
  // Contexto para debugging
  context: errorContext,
  
  // Guia de resolução
  troubleshooting: troubleshootingGuide[errorCategory] || troubleshootingGuide.unknown,
  
  // Métricas para monitoramento
  metrics: {
    totalProcessingTime: Date.now() - startTime,
    failurePoint: component,
    retryAttempts: retryCount,
    errorOccurredAt: new Date().toISOString()
  },
  
  // Ações recomendadas
  recommendations: {
    immediate: errorCategory === 'critical' ? [
      'Notificar administrador',
      'Verificar recursos do sistema',
      'Consultar logs detalhados'
    ] : errorCategory === 'configuration' ? [
      'Verificar credenciais',
      'Validar configurações',
      'Confirmar permissões'
    ] : [
      'Tentar novamente mais tarde',
      'Verificar qualidade do arquivo',
      'Validar conectividade'
    ],
    
    longTerm: [
      'Implementar monitoramento mais robusto',
      'Configurar alertas automáticos',
      'Criar dashboard de métricas',
      'Documentar padrões de falha'
    ]
  },
  
  // Dados para análise posterior
  analytics: {
    errorPattern: errorCategory,
    frequencyIndicator: retryCount,
    impactLevel: errorCategory === 'critical' ? 'HIGH' : 
                 errorCategory === 'configuration' ? 'MEDIUM' : 'LOW',
    userImpact: errorCategory === 'dataIssues' ? 'USER_ACTION_REQUIRED' : 'SYSTEM_ISSUE'
  },
  
  timestamp: new Date().toISOString()
};

// Log estruturado para monitoring
console.log('❌ ERRO FINAL - Intervenção necessária:', {
  category: errorCategory,
  component: component,
  retries: retryCount,
  impact: finalErrorResponse.analytics.impactLevel
});

// Log detalhado para debugging (apenas em dev/staging)
console.log('🔍 DEBUG_ERROR_CONTEXT:', JSON.stringify(errorContext, null, 2));

return [finalErrorResponse];