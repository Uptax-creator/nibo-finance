#!/usr/bin/env node

/**
 * N8N Node Validator & Component Standards
 * 
 * Sistema de verificação e padronização de components N8N
 * Versão mínima suportada: 1.108.2+
 */

const fs = require('fs');
const path = require('path');

class N8NNodeValidator {
  constructor() {
    this.minVersion = '1.108.2';
    this.supportedNodeTypes = new Map();
    this.componentStandards = {
      required: ['webhook', 'error_handling', 'variable_standardization'],
      aiAgent: ['json_prompts', 'llm_integration'],
      tool: ['external_integration', 'standard_nodes_only']
    };
    
    this.loadNodeTypes();
  }
  
  /**
   * Carrega tipos de nodes do arquivo nodes_n8n.json
   */
  loadNodeTypes() {
    try {
      const nodesFile = path.join(__dirname, '../../nodes_n8n.json');
      const data = JSON.parse(fs.readFileSync(nodesFile, 'utf8'));
      
      console.log('🔍 Analisando nodes N8N...');
      
      data.nodes.forEach(node => {
        const nodeType = node.type;
        const typeVersion = node.typeVersion || '1.0';
        
        // Categorizar nodes
        const category = this.categorizeNode(nodeType);
        
        if (!this.supportedNodeTypes.has(nodeType)) {
          this.supportedNodeTypes.set(nodeType, {
            category,
            versions: new Set([typeVersion]),
            isStandard: nodeType.startsWith('n8n-nodes-base.'),
            isLangChain: nodeType.startsWith('@n8n/n8n-nodes-langchain.'),
            isExternal: !nodeType.startsWith('n8n-nodes-base.') && !nodeType.startsWith('@n8n/n8n-nodes-langchain.')
          });
        } else {
          this.supportedNodeTypes.get(nodeType).versions.add(typeVersion);
        }
      });
      
      console.log(`✅ Carregados ${this.supportedNodeTypes.size} tipos de nodes`);
      this.generateReport();
      
    } catch (error) {
      console.error('❌ Erro ao carregar nodes:', error.message);
    }
  }
  
  /**
   * Categoriza um node type
   */
  categorizeNode(nodeType) {
    if (nodeType.startsWith('n8n-nodes-base.webhook')) return 'trigger';
    if (nodeType.startsWith('n8n-nodes-base.code')) return 'logic';
    if (nodeType.startsWith('n8n-nodes-base.if')) return 'logic';
    if (nodeType.startsWith('n8n-nodes-base.switch')) return 'logic';
    if (nodeType.startsWith('n8n-nodes-base.merge')) return 'logic';
    if (nodeType.startsWith('n8n-nodes-base.httpRequest')) return 'communication';
    if (nodeType.startsWith('n8n-nodes-base.respondToWebhook')) return 'communication';
    if (nodeType.startsWith('@n8n/n8n-nodes-langchain.')) return 'ai_agent';
    if (nodeType.startsWith('n8n-nodes-base.')) return 'standard';
    return 'external';
  }
  
  /**
   * Valida um componente N8N
   */
  validateComponent(componentPath) {
    console.log(`\\n🧪 Validando componente: ${componentPath}`);
    
    try {
      const component = JSON.parse(fs.readFileSync(componentPath, 'utf8'));
      const results = {
        valid: true,
        issues: [],
        recommendations: [],
        nodeTypes: new Set(),
        categories: new Set()
      };
      
      // Verificar estrutura básica
      if (!component.nodes || !Array.isArray(component.nodes)) {
        results.valid = false;
        results.issues.push('Estrutura inválida: propriedade "nodes" não encontrada');
        return results;
      }
      
      // Verificar nodes
      component.nodes.forEach(node => {
        const nodeType = node.type;
        results.nodeTypes.add(nodeType);
        
        if (this.supportedNodeTypes.has(nodeType)) {
          const nodeInfo = this.supportedNodeTypes.get(nodeType);
          results.categories.add(nodeInfo.category);
          
          // Verificar se é LangChain (problemático)
          if (nodeInfo.isLangChain) {
            results.issues.push(`Node LangChain detectado: ${nodeType} - pode não funcionar`);
            results.recommendations.push(`Substituir ${nodeType} por HTTP Request + nodes padrão`);
          }
        } else {
          results.issues.push(`Node type desconhecido: ${nodeType}`);
        }
      });
      
      // Verificar padrões obrigatórios
      this.checkStandards(component, results);
      
      return results;
      
    } catch (error) {
      return {
        valid: false,
        issues: [`Erro ao ler componente: ${error.message}`],
        recommendations: [],
        nodeTypes: new Set(),
        categories: new Set()
      };
    }
  }
  
  /**
   * Verifica padrões obrigatórios do componente
   */
  checkStandards(component, results) {
    const hasWebhook = component.nodes.some(n => n.type === 'n8n-nodes-base.webhook');
    const hasErrorHandling = component.nodes.some(n => n.parameters?.continueOnFail);
    const hasResponse = component.nodes.some(n => n.type === 'n8n-nodes-base.respondToWebhook');
    
    if (!hasWebhook) {
      results.issues.push('Falta webhook de entrada');
    }
    
    if (!hasResponse) {
      results.issues.push('Falta respond to webhook');
    }
    
    if (!hasErrorHandling) {
      results.recommendations.push('Adicionar tratamento de erro (continueOnFail: true)');
    }
    
    // Verificar se tem nodes de validação/sanitização
    const hasValidation = component.nodes.some(n => 
      n.type === 'n8n-nodes-base.code' && 
      n.parameters?.jsCode?.includes('validation')
    );
    
    if (!hasValidation) {
      results.recommendations.push('Adicionar node de validação de entrada');
    }
  }
  
  /**
   * Gera relatório de nodes suportados
   */
  generateReport() {
    console.log('\\n📋 RELATÓRIO DE NODES N8N v1.108.2+');
    console.log('=====================================');
    
    const categories = {};
    
    for (const [nodeType, info] of this.supportedNodeTypes.entries()) {
      if (!categories[info.category]) {
        categories[info.category] = [];
      }
      categories[info.category].push({
        type: nodeType,
        versions: Array.from(info.versions),
        standard: info.isStandard,
        langchain: info.isLangChain,
        external: info.isExternal
      });
    }
    
    Object.keys(categories).forEach(category => {
      console.log(`\\n🏷️  ${category.toUpperCase()}:`);
      categories[category].forEach(node => {
        const status = node.standard ? '✅' : node.langchain ? '⚠️' : '❓';
        console.log(`  ${status} ${node.type} (v${node.versions.join(', v')})`);
      });
    });
    
    console.log('\\n📊 ESTATÍSTICAS:');
    console.log(`   Nodes padrão: ${Array.from(this.supportedNodeTypes.values()).filter(n => n.isStandard).length}`);
    console.log(`   Nodes LangChain: ${Array.from(this.supportedNodeTypes.values()).filter(n => n.isLangChain).length}`);
    console.log(`   Nodes externos: ${Array.from(this.supportedNodeTypes.values()).filter(n => n.isExternal).length}`);
  }
  
  /**
   * Cria template de componente padrão
   */
  createComponentTemplate(name, type = 'standard') {
    const template = {
      name: name,
      description: `Component ${type} - ${name}`,
      version: '1.0.0',
      compatibility: {
        n8nVersion: this.minVersion,
        requiredNodes: ['webhook', 'code', 'if', 'respondToWebhook']
      },
      nodes: [
        {
          id: 'webhook_entry',
          name: 'Webhook Entry',
          type: 'n8n-nodes-base.webhook',
          typeVersion: 2,
          position: [-1000, 300],
          parameters: {
            httpMethod: 'POST',
            path: `${name.toLowerCase().replace(/\\s+/g, '-')}`,
            responseMode: 'responseNode',
            options: {}
          }
        },
        {
          id: 'input_validation',
          name: 'Input Validation',
          type: 'n8n-nodes-base.code',
          typeVersion: 2,
          position: [-800, 300],
          parameters: {
            jsCode: `// Input validation and standardization
const input = $json;
const debugMode = input.debug || false;

// Log para debug
console.log('=== ${name.toUpperCase()} START ===');
console.log('Input:', JSON.stringify(input));

// Modo debug
if (debugMode) {
  return [{
    success: true,
    mode: 'DEBUG',
    message: 'Component ${name} funcionando!',
    timestamp: new Date().toISOString()
  }];
}

// Validação específica do componente
// TODO: Implementar validações específicas

return [{ 
  ...input,
  validated: true,
  timestamp: new Date().toISOString()
}];`
          }
        },
        {
          id: 'error_handler',
          name: 'Error Handler',
          type: 'n8n-nodes-base.code',
          typeVersion: 2,
          position: [-400, 400],
          continueOnFail: true,
          parameters: {
            jsCode: `// Error handling
return [{
  success: false,
  error: 'Processing Error',
  message: $error.message || 'Unknown error occurred',
  component: '${name}',
  timestamp: new Date().toISOString()
}];`
          }
        },
        {
          id: 'response',
          name: 'Response',
          type: 'n8n-nodes-base.respondToWebhook',
          typeVersion: 1.1,
          position: [0, 300],
          parameters: {
            options: {}
          }
        }
      ],
      connections: {
        'Webhook Entry': {
          main: [[{ node: 'Input Validation', type: 'main', index: 0 }]]
        },
        'Input Validation': {
          main: [[{ node: 'Response', type: 'main', index: 0 }]]
        }
      },
      settings: {
        executionOrder: 'v1'
      },
      staticData: null
    };
    
    // Adicionar nodes específicos por tipo
    if (type === 'ai_agent') {
      template.compatibility.requiredNodes.push('httpRequest');
      // TODO: Adicionar template de AI agent
    }
    
    return template;
  }
}

// CLI Interface
if (require.main === module) {
  const validator = new N8NNodeValidator();
  
  const command = process.argv[2];
  const target = process.argv[3];
  
  switch (command) {
    case 'validate':
      if (!target) {
        console.log('Uso: node node-validator.js validate <caminho-do-componente>');
        process.exit(1);
      }
      
      const results = validator.validateComponent(target);
      console.log('\\n📋 RESULTADO DA VALIDAÇÃO:');
      console.log(`Status: ${results.valid ? '✅ VÁLIDO' : '❌ INVÁLIDO'}`);
      
      if (results.issues.length > 0) {
        console.log('\\n⚠️  PROBLEMAS:');
        results.issues.forEach(issue => console.log(`  • ${issue}`));
      }
      
      if (results.recommendations.length > 0) {
        console.log('\\n💡 RECOMENDAÇÕES:');
        results.recommendations.forEach(rec => console.log(`  • ${rec}`));
      }
      
      console.log('\\n🏷️  CATEGORIAS DE NODES:');
      Array.from(results.categories).forEach(cat => console.log(`  • ${cat}`));
      
      break;
      
    case 'template':
      if (!target) {
        console.log('Uso: node node-validator.js template <nome-do-componente> [tipo]');
        process.exit(1);
      }
      
      const componentType = process.argv[4] || 'standard';
      const template = validator.createComponentTemplate(target, componentType);
      
      const templatePath = `./components/${target.toLowerCase().replace(/\\s+/g, '-')}-template.json`;
      fs.writeFileSync(templatePath, JSON.stringify(template, null, 2));
      
      console.log(`✅ Template criado: ${templatePath}`);
      break;
      
    default:
      console.log('🔧 N8N Node Validator & Component Standards');
      console.log('');
      console.log('Comandos:');
      console.log('  validate <componente>  - Valida um componente');
      console.log('  template <nome> [tipo] - Cria template de componente');
      console.log('');
      console.log('Tipos de componente:');
      console.log('  standard   - Componente padrão');
      console.log('  ai_agent   - Agente AI');
      console.log('  tool       - Ferramenta externa');
      break;
  }
}

module.exports = N8NNodeValidator;