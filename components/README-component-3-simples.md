# Component 3 - API Nibo Simples

## 📋 Descrição
Component 3 simples e funcional para integração com API Nibo. Este é o resultado de todos os testes e iterações - **a versão que funciona!**

## 📁 Arquivo
- **Arquivo:** `component-3-simples-formatado.json`
- **Webhook:** `component3-simples/nibo`

## 🚀 Como Usar

### 1. Importar no N8N
1. Abra o N8N
2. Clique em **"Import Workflow"**
3. Copie o conteúdo do arquivo `component-3-simples-formatado.json`
4. Cole no N8N
5. Clique em **"Import"**

### 2. Configurar Token
1. Abra o node **"Router Simples"**
2. Encontre a linha: `apitoken: $json.apitoken || 'TOKEN_PADRAO'`
3. Substitua `TOKEN_PADRAO` pelo seu token real da API Nibo
4. Salve o workflow

### 3. Ativar Workflow
1. Clique no toggle para **ativar** o workflow
2. O webhook estará disponível em: `https://SEU_DOMINIO/webhook/component3-simples/nibo`

## 🧪 Testes

### Listar Contas
```bash
curl -X POST "https://primary-production-56785.up.railway.app/webhook/component3-simples/nibo" \
-H "Content-Type: application/json" \
-d '{
  "action": "list_accounts",
  "chatInput": "listar contas"
}'
```

### Buscar Extrato
```bash
curl -X POST "https://primary-production-56785.up.railway.app/webhook/component3-simples/nibo" \
-H "Content-Type: application/json" \
-d '{
  "action": "get_statement",
  "account_id": "f1760167-02c5-45a8-a750-96ff384330d4",
  "start_date": "2020-01-01",
  "end_date": "2020-01-31",
  "chatInput": "buscar extrato conta 1"
}'
```

### Selecionar Conta
```bash
curl -X POST "https://primary-production-56785.up.railway.app/webhook/component3-simples/nibo" \
-H "Content-Type: application/json" \
-d '{
  "action": "select_account",
  "chatInput": "selecionar conta 2"
}'
```

## 🔧 Funcionalidades

### ✅ O que funciona:
- **Listar contas bancárias** da API Nibo
- **Buscar extratos** de contas específicas
- **Seleção de contas** por número
- **Tratamento de erros** com mensagens claras
- **Headers corretos** para API Nibo (`apitoken`)
- **Timeout configurado** (10 segundos)
- **neverError: true** para capturar erros da API

### 📊 Respostas:
- **Sucesso:** Retorna dados formatados com contadores
- **Erro 401:** Indica token inválido com sugestão de verificação
- **Outros erros:** Exibe código e mensagem do erro

## 🏦 Contas Disponíveis
1. **1.2.1.Bradesco - C/C** (ID: f1760167-02c5-45a8-a750-96ff384330d4)
2. **Bradesco POUPANÇA** (ID: d4d1965c-a41f-46d7-a0e5-8c36e8ea5b7a)
3. **1.3.2.Bradesco Aplicação Automática** (ID: 51621850-3210-45b6-b077-6d9ddc3f5573)
4. **1.1.1.Fundo de Caixa** (ID: 7cfa8c2c-72c7-485d-82e2-ae3b3f50a758)

## 🔐 Segurança
- **Token configurável:** Pode receber token via payload ou usar o configurado no código
- **Validação de dados:** Filtra apenas contas bancárias ativas e reconciliáveis
- **Timeouts:** Evita travamento em requisições longas

## 📝 Notas Técnicas
- **Baseado na configuração que funcionou** nos testes anteriores
- **Headers simples:** Apenas `apitoken` e `accept`
- **User-Agent específico:** Identifica como N8N
- **Processamento robusto:** Trata diferentes formatos de resposta
- **Logs detalhados:** Para debug no console do N8N

## 🎯 Próximos Passos
1. Testar com seu token real
2. Validar listagem de contas
3. Testar busca de extrato
4. Integrar com outros components do sistema

---

**Criado em:** 2025-09-08  
**Versão:** 1.0 - Funcional  
**Status:** ✅ Pronto para produção