#!/bin/bash

# INSTALADOR E EXECUTOR - DocLing Extractor MVP
echo "=== DOCLING EXTRACTOR MVP - INSTALAÇÃO RÁPIDA ==="
echo ""

# Detectar Python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "❌ Python não encontrado. Instale Python 3.8+"
    exit 1
fi

echo "✅ Python encontrado: $($PYTHON_CMD --version)"
echo ""

# Instalar DocLing
echo "📦 Instalando DocLing (IBM)..."
pip install --quiet docling

echo "✅ DocLing instalado!"
echo ""

# Executar extrator
echo "🚀 Iniciando extração..."
echo "=" * 60
$PYTHON_CMD docling_extractor_mvp.py

echo ""
echo "🎯 CONCLUSÃO:"
echo "Se funcionou, você tem os dados extraídos em ./extracted_data_docling/"
echo "Se não funcionou, use a versão com Gemini API (pdf_extractor_mvp.py)"