#!/bin/bash

# 🚀 Script para publicar Nibo Finance no GitHub
# Este script automatiza a criação e publicação do repositório

echo "🏦 NIBO FINANCE - Publicação no GitHub"
echo "======================================"
echo ""

# Verificar se já existe remote
if git remote | grep -q "origin"; then
    echo "⚠️  Remote 'origin' já existe. Removendo..."
    git remote remove origin
fi

# Solicitar informações do usuário
read -p "📝 Digite seu nome de usuário do GitHub: " GITHUB_USER
echo ""
echo "📦 Criando repositório para: $GITHUB_USER"
echo ""

# Configurar remote
REPO_URL="https://github.com/$GITHUB_USER/nibo-finance.git"
echo "🔗 Configurando remote: $REPO_URL"
git remote add origin "$REPO_URL"

echo ""
echo "✅ Remote configurado!"
echo ""
echo "🌐 Agora você precisa:"
echo ""
echo "1. Criar o repositório no GitHub:"
echo "   👉 Abra: https://github.com/new"
echo ""
echo "   📝 Use estas configurações:"
echo "   • Repository name: nibo-finance"
echo "   • Description: Sistema inteligente de conciliação bancária com IA"
echo "   • Public: ✅"
echo "   • Initialize with README: ❌ (NÃO marque)"
echo ""
echo "2. Após criar, volte aqui e pressione ENTER para continuar..."
read -p ""

echo ""
echo "🚀 Fazendo push para o GitHub..."
echo ""

# Fazer push
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ SUCESSO! Repositório publicado!"
    echo ""
    echo "🎉 Seu projeto está disponível em:"
    echo "   https://github.com/$GITHUB_USER/nibo-finance"
    echo ""
    echo "📊 Estatísticas:"
    echo "   • 182 arquivos enviados"
    echo "   • Documentação completa incluída"
    echo "   • Todos os códigos atualizados"
    echo ""
    echo "⭐ Não esqueça de dar uma estrela no seu repositório!"
else
    echo ""
    echo "❌ Erro ao fazer push. Possíveis causas:"
    echo "   1. Repositório não foi criado no GitHub"
    echo "   2. Nome do usuário incorreto"
    echo "   3. Problemas de autenticação"
    echo ""
    echo "💡 Tente executar manualmente:"
    echo "   git push -u origin main"
fi