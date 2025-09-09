# 📋 INSTRUÇÕES - COMPONENTES ISOLADOS NIBO

## 🎯 Objetivo
Testar cada componente individualmente antes de integrar no workflow principal.

## 🚀 Como Usar

### Passo 1: Adicionar Componentes ao Workflow

1. Acesse seu workflow: https://primary-production-56785.up.railway.app/workflow/FXZU2xODcaAAQwsa
2. Para cada componente:
   - Copie o conteúdo do arquivo JSON
   - No N8N: **Settings → Import from Clipboard**
   - Cole o JSON
   - **NÃO marque** "Replace workflow" 
   - Clique **Import**
   - Os nodes aparecerão no canvas

### Passo 2: Posicionar os Componentes

Arraste os componentes para baixo do workflow principal:
- **Component 1 - Menu**: Y=800
- **Component 2 - PDF**: Y=1000  
- **Component 3 - Nibo**: Y=1200
- **Component 4 - Conciliador**: Y=1400
- **Component 5 - Relatório**: Y=1600

### Passo 3: Ativar e Testar

1. **Ative o workflow** (toggle verde)
2. Teste cada componente individualmente

## 🧪 URLs de Teste

Após ativar, cada componente terá sua URL:

### Component 1 - Menu
```bash
curl -X POST https://primary-production-56785.up.railway.app/webhook/test/menu \
  -H "Content-Type: application/json" \
  -d '{"chatInput": "menu"}'
```

### Component 2 - PDF to JSON
```bash
curl -X POST https://primary-production-56785.up.railway.app/webhook/test/pdf \
  -H "Content-Type: application/json" \
  -d '{"chatInput": "processar"}'
```

### Component 3 - API Nibo
```bash
curl -X POST https://primary-production-56785.up.railway.app/webhook/test/nibo \
  -H "Content-Type: application/json" \
  -d '{"chatInput": "buscar"}'
```

### Component 4 - Conciliador
```bash
curl -X POST https://primary-production-56785.up.railway.app/webhook/test/conciliar \
  -H "Content-Type: application/json" \
  -d '{"chatInput": "reconcile"}'
```

### Component 5 - Relatório
```bash
curl -X POST https://primary-production-56785.up.railway.app/webhook/test/relatorio \
  -H "Content-Type: application/json" \
  -d '{"chatInput": "gerar"}'
```

## 📊 Estrutura dos Componentes

Cada componente tem 3 nodes:
1. **Webhook** - Recebe requisições (path único)
2. **Code** - Processa lógica do componente
3. **Respond** - Retorna resposta

## ✅ Checklist de Validação

Para cada componente:
- [ ] Importado no workflow
- [ ] Webhook configurado com `responseMode: responseNode`
- [ ] Code node com console.log para debug
- [ ] Respond node conectado
- [ ] Teste executado com sucesso

## 🔄 Integração Final

Após todos funcionarem isoladamente:
1. Conecte ao Switch principal
2. Remova webhooks de teste
3. Use apenas entrada principal (Chat/Webhook API)

## 🐛 Troubleshooting

### Erro: "Webhook not registered"
- Workflow não está ativo
- Ative o toggle superior direito

### Erro: "Workflow could not be started"
- Verificar conexões entre nodes
- Verificar sintaxe JavaScript nos Code nodes

### Erro: "Respond parameter not set"
- No Webhook, definir: `responseMode: "responseNode"`

## 📁 Arquivos dos Componentes

```
/components/
├── component-1-menu-test.json
├── component-2-pdf-json.json
├── component-3-api-nibo.json
├── component-4-conciliador.json
├── component-5-relatorio.json
└── INSTRUCTIONS.md
```

## 🎯 Benefícios desta Abordagem

1. **Teste isolado** - Cada componente funciona independentemente
2. **Debug facilitado** - Console.log em cada componente
3. **Desenvolvimento incremental** - Adicione um por vez
4. **Reusabilidade** - Componentes podem ser copiados para outros workflows
5. **Menor complexidade** - Problemas isolados são mais fáceis de resolver