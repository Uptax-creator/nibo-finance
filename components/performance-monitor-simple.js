// PERFORMANCE MONITOR - VERSÃO SIMPLES (100% Compatível)
// Para o node: 📊 Performance Monitor

console.log('=== PERFORMANCE MONITOR SIMPLES ===');

const data = $json;
const endTime = Date.now();
const startTime = data.startTime || endTime;
const processingTime = endTime - startTime;

console.log('Monitoramento:', {
  processingTime: processingTime,
  component: data.component || 'unknown'
});

// Métricas básicas
const metrics = {
  processingTimeMs: processingTime,
  processingTimeSec: Math.round(processingTime / 1000 * 100) / 100,
  component: data.component || 'component2_v01',
  timestamp: new Date().toISOString()
};

// Status baseado no tempo
let status = 'SUCCESS';
if (processingTime > 30000) {
  status = 'SLOW';
} else if (processingTime > 60000) {
  status = 'CRITICAL';
}

console.log('Métricas calculadas:', metrics);

// Retornar dados originais + monitoramento
const result = {
  ...data,
  monitoring: {
    metrics: metrics,
    status: status,
    monitoredAt: new Date().toISOString()
  }
};

// IMPORTANTE: Não incluir chave 'error' no resultado
if (result.errorType) {
  // Renomear errorType para evitar conflito
  result.issueType = result.errorType;
  delete result.errorType;
}

return [result];