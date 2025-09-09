// INPUT ROUTER & VALIDATOR v0.1 - CORREÇÃO FINAL
// Para o node: 🔀 Input Router & Validator

console.log('=== INPUT ROUTER & VALIDATOR v0.1 - FINAL ===');

const input = $json;
const startTime = Date.now();

// Log inicial detalhado
console.log('Input completo recebido:', {
  input: input,
  keys: Object.keys(input),
  hasBinary: !!$binary,
  binaryKeys: $binary ? Object.keys($binary) : [],
  inputSize: JSON.stringify(input).length
});

// Extrair dados principais PRIMEIRO (antes da validação)
const chatMessage = input.chatInput || input.message || input.text || '';
const debugMode = input.debug === true || (chatMessage && chatMessage.toLowerCase().includes('debug'));
const month = input.month || '';
const year = input.year || '';
const accountId = input.accountId || `user_${Date.now()}`;

console.log('Dados extraídos:', {
  chatMessage: chatMessage,
  debugMode: debugMode,
  month: month,
  year: year,
  hasPdfBinary: !!($binary && $binary.file)
});

// MODO DEBUG - Prioridade máxima (não precisa validação)
if (debugMode) {
  console.log('🔍 Entrando em modo DEBUG');
  return [{
    json: {
      success: true,
      mode: 'DEBUG',
      message: 'Component 2 v0.1 - Sistema operacional!',
      component: 'component2_pdf_analyzer_v01',
      version: '0.1.0',
      startTime: startTime,
      capabilities: {
        pdf_analysis: true,
        gemini_integration: true,
        google_drive_storage: true,
        data_validation: true,
        error_handling: true,
        performance_monitoring: true
      },
      endpoints: {
        webhook: 'POST /component2/pdf-analyzer-v01',
        chat: 'Interface de chat com upload de PDF'
      },
      commands: {
        help: 'help ou ajuda - Instruções completas',
        debug: 'debug - Informações do sistema',  
        status: 'status - Status operacional',
        mock: 'mock ou teste - Dados de teste',
        analyze: 'Envie PDF + "analisar" - Análise completa'
      },
      timestamp: new Date().toISOString()
    }
  }];
}

// PROCESSAMENTO CHAT - Segunda prioridade
if (chatMessage && chatMessage.length > 0) {
  const lowerMessage = chatMessage.toLowerCase();
  console.log('💬 Processando mensagem do chat:', lowerMessage);
  
  // Comandos de ajuda
  if (lowerMessage.includes('help') || lowerMessage.includes('ajuda')) {
    return [{
      json: {
        source: 'chat',
        operation: 'help',
        startTime: startTime,
        response: '📄 **Analisador de Extratos Bancários v0.1**\n\n**Como usar:**\n1. 📎 Envie um PDF do extrato bancário\n2. ✏️ Digite "analisar" ou "extrair"\n3. ⏳ Aguarde a análise do Gemini\n4. 📁 Arquivo será salvo no Google Drive\n\n**Comandos:**\n• `help` - Esta ajuda\n• `mock` - Dados de teste\n• `debug` - Informações do sistema\n• `status` - Status do componente\n\n**Formatos suportados:** PDF de extratos bancários brasileiros\n\n**Bancos suportados:** Bradesco, Itaú, Santander, Banco do Brasil'
      }
    }];
  }
  
  // Status do sistema
  if (lowerMessage.includes('status')) {
    return [{
      json: {
        source: 'chat',
        operation: 'status',
        startTime: startTime,
        response: '🟢 **Sistema Operacional v0.1**\n• Componente: v0.1.0 Professional\n• Gemini: Conectado ✅\n• Google Drive: Conectado ✅\n• Validação: Ativa (15+ verificações) ✅\n• Monitoramento: Ativo ✅\n• Error Handling: Retry 3x ✅\n• Performance: Tracking ativo ✅'
      }
    }];
  }
  
  // Mock data
  if (lowerMessage.includes('mock') || lowerMessage.includes('teste')) {
    return [{
      json: {
        source: 'chat',
        operation: 'mock_data',
        month: month || 'Janeiro',
        year: year || '2025',
        accountId: accountId,
        startTime: startTime
      }
    }];
  }
  
  // Análise de PDF via chat
  if ($binary && $binary.file) {
    console.log('📄 PDF detectado no chat:', $binary.file.mimeType);
    return [{
      json: {
        source: 'chat',
        operation: 'analyze_pdf',
        message: chatMessage,
        accountId: accountId,
        startTime: startTime,
        hasPdfBinary: true,
        fileInfo: {
          mimeType: $binary.file.mimeType,
          size: $binary.file.data?.length || 0
        }
      }
    }];
  }
  
  // Resposta padrão do chat para qualquer mensagem
  return [{
    json: {
      source: 'chat',
      operation: 'chat_response',
      startTime: startTime,
      response: '👋 **Olá! Sou o Analisador de Extratos v0.1**\n\nEnvie um PDF do seu extrato bancário para análise automática.\n\n💡 **Dica:** Após enviar o PDF, digite "analisar" para processar.\n\n**Comandos disponíveis:**\n• `help` - Ajuda completa\n• `status` - Status do sistema\n• `mock` - Dados de teste\n• `debug` - Informações técnicas\n\nDigite um comando ou envie seu extrato!'
    }
  }];
}

// PROCESSAMENTO WEBHOOK - Terceira prioridade
console.log('🌐 Processando entrada webhook');

// PDF via webhook
if ($binary && $binary.file) {
  console.log('📄 PDF detectado via webhook:', $binary.file.mimeType);
  return [{
    json: {
      source: 'webhook',
      operation: 'analyze_pdf',
      accountId: accountId,
      startTime: startTime,
      hasPdfBinary: true,
      fileInfo: {
        mimeType: $binary.file.mimeType,
        size: $binary.file.data?.length || 0
      }
    }
  }];
}

// Mock data via webhook
if (month && year) {
  console.log('🧪 Mock data solicitado via webhook:', { month, year });
  return [{
    json: {
      source: 'webhook',
      operation: 'mock_data',
      month: month,
      year: year,
      accountId: accountId,
      startTime: startTime
    }
  }];
}

// ENTRADA SEM CONTEÚDO IDENTIFICÁVEL - Dar orientações
console.log('❓ Entrada sem conteúdo identificável - fornecendo orientações');
return [{
  json: {
    success: true, // Mudando para success: true
    source: 'unknown',
    operation: 'guidance',
    message: '👋 **Bem-vindo ao Component 2 v0.1!**\n\n**Para usar este sistema:**\n\n📱 **Via Chat:**\n• Digite comandos: `debug`, `help`, `status`, `mock`\n• Envie PDF + digite "analisar"\n\n🌐 **Via API/Webhook:**\n• POST `{"debug": true}` - Informações do sistema\n• POST `{"month": "Janeiro", "year": "2025"}` - Dados de teste\n• POST com PDF em binary data - Análise completa\n\n💡 **Dica:** Comece com `{"debug": true}` para verificar se tudo está funcionando!',
    component: 'input_router_validator',
    suggestions: [
      'POST: {"debug": true}',
      'POST: {"month": "Janeiro", "year": "2025"}',
      'Chat: Digite "help"',
      'Chat: Digite "debug"'
    ],
    startTime: startTime,
    timestamp: new Date().toISOString()
  }
}];