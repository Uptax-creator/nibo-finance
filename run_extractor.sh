#!/bin/bash

# PDF EXTRACTOR MVP - Script de execução
echo "=== PDF EXTRACTOR MVP ==="

# Configurar variáveis
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PDF_DIR="/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/modelos"
OUTPUT_DIR="$SCRIPT_DIR/extracted_data"

# Verificar se o diretório de PDFs existe
if [ ! -d "$PDF_DIR" ]; then
    echo "❌ Diretório de PDFs não encontrado: $PDF_DIR"
    exit 1
fi

# Contar PDFs
PDF_COUNT=$(find "$PDF_DIR" -name "*.pdf" | wc -l)
echo "📄 PDFs encontrados: $PDF_COUNT"

# Instalar dependências
echo "📦 Instalando dependências..."
pip install -r "$SCRIPT_DIR/requirements.txt"

# Configurar API key
echo ""
echo "🔑 CONFIGURAR API KEY:"
echo "1. Obtenha sua API key em: https://makersuite.google.com/app/apikey"
echo "2. Edite o arquivo pdf_extractor_mvp.py"
echo "3. Substitua 'YOUR_GEMINI_API_KEY_HERE' pela sua API key"
echo ""

# Executar extrator
echo "🚀 Para executar:"
echo "python3 $SCRIPT_DIR/pdf_extractor_mvp.py"
echo ""

# Mostrar próximos passos
echo "📋 PRÓXIMOS PASSOS:"
echo "1. Configure a API key no script"
echo "2. Execute: python3 pdf_extractor_mvp.py"
echo "3. Aguarde o processamento dos $PDF_COUNT PDFs"
echo "4. Verifique os resultados em: $OUTPUT_DIR"
echo ""

echo "⏱️  TEMPO ESTIMADO: $((PDF_COUNT * 5)) segundos (5s por PDF)"