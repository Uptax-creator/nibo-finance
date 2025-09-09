#!/usr/bin/env python3
"""
ANALISADOR DE QUALIDADE DA EXTRAÇÃO
OBJETIVO: Identificar problemas na extração atual
"""

import json
import fitz
from pathlib import Path
import re
from typing import List, Dict

def analyze_single_pdf(pdf_path: str, extracted_json_path: str):
    """Analisar qualidade da extração de um PDF"""
    
    print(f"\n=== ANÁLISE: {Path(pdf_path).name} ===")
    
    # 1. Extrair texto bruto do PDF
    doc = fitz.open(pdf_path)
    raw_text = ""
    for page in doc:
        raw_text += page.get_text()
    doc.close()
    
    # 2. Carregar dados extraídos
    with open(extracted_json_path, 'r') as f:
        extracted_data = json.load(f)
    
    # 3. Contar linhas com valores monetários no PDF
    lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
    
    # Encontrar linhas com saldos (valores grandes com vírgula)
    balance_lines = []
    for line in lines:
        # Procurar por valores monetários grandes (possíveis saldos)
        money_matches = re.findall(r'\d{1,3}(?:\.\d{3})*,\d{2}', line)
        for match in money_matches:
            value = float(match.replace('.', '').replace(',', '.'))
            if value > 1000:  # Assumir que saldos são > 1000
                balance_lines.append({
                    'line': line,
                    'value': value,
                    'raw_match': match
                })
    
    # 4. Analisar dados extraídos
    transactions = extracted_data.get('transactions', [])
    
    # 5. Validar sequência de saldos
    balance_errors = []
    for i in range(1, len(transactions)):
        prev_tx = transactions[i-1]
        curr_tx = transactions[i]
        
        prev_balance = prev_tx.get('saldo', 0)
        curr_balance = curr_tx.get('saldo', 0)
        credit = curr_tx.get('creditAmount', 0)
        debit = curr_tx.get('debitAmount', 0)
        
        # Calcular saldo esperado
        expected_balance = prev_balance + credit - debit
        
        # Permitir diferença pequena (arredondamento)
        if abs(expected_balance - curr_balance) > 0.1:
            balance_errors.append({
                'transaction': i,
                'date': curr_tx.get('data'),
                'expected': expected_balance,
                'actual': curr_balance,
                'difference': curr_balance - expected_balance
            })
    
    # 6. Contar transações sem data
    no_date_count = sum(1 for tx in transactions if not tx.get('data') or tx.get('data') == 'N/A')
    
    # 7. Relatório
    print(f"📄 Arquivo: {Path(pdf_path).name}")
    print(f"📊 Linhas com valores monetários no PDF: {len(balance_lines)}")
    print(f"📊 Transações extraídas: {len(transactions)}")
    print(f"📊 Transações sem data: {no_date_count}")
    print(f"📊 Erros de saldo sequencial: {len(balance_errors)}")
    
    if balance_errors:
        print(f"\n⚠️ PRIMEIROS 3 ERROS DE SALDO:")
        for error in balance_errors[:3]:
            print(f"   Transação {error['transaction']}: esperado {error['expected']:.2f}, atual {error['actual']:.2f}")
    
    # 8. Retornar métricas
    return {
        'pdf_name': Path(pdf_path).name,
        'pdf_balance_lines': len(balance_lines),
        'extracted_transactions': len(transactions),
        'no_date_transactions': no_date_count,
        'balance_errors': len(balance_errors),
        'extraction_rate': len(transactions) / max(len(balance_lines), 1),
        'balance_accuracy': 1 - (len(balance_errors) / max(len(transactions), 1))
    }

def main():
    """Analisar qualidade geral da extração"""
    
    extracted_dir = Path("./extracted_data_mcp")
    json_files = list(extracted_dir.glob("*_extracted.json"))
    
    print("🔍 ANÁLISE DE QUALIDADE DA EXTRAÇÃO")
    print("=" * 50)
    
    all_metrics = []
    
    for json_file in json_files[:5]:  # Analisar primeiros 5 arquivos
        # Encontrar PDF correspondente
        pdf_name = json_file.stem.replace('_extracted', '') + '.pdf'
        
        # Buscar PDF na estrutura de diretórios
        pdf_base = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/movimento_pdf"
        pdf_path = None
        
        for pdf_file in Path(pdf_base).rglob("*.pdf"):
            if pdf_file.name == pdf_name:
                pdf_path = str(pdf_file)
                break
        
        if pdf_path:
            metrics = analyze_single_pdf(pdf_path, str(json_file))
            all_metrics.append(metrics)
    
    # Resumo geral
    if all_metrics:
        print(f"\n📊 RESUMO GERAL ({len(all_metrics)} arquivos analisados):")
        avg_extraction = sum(m['extraction_rate'] for m in all_metrics) / len(all_metrics)
        avg_balance_accuracy = sum(m['balance_accuracy'] for m in all_metrics) / len(all_metrics)
        total_no_dates = sum(m['no_date_transactions'] for m in all_metrics)
        
        print(f"   Taxa de extração média: {avg_extraction:.1%}")
        print(f"   Precisão de saldo média: {avg_balance_accuracy:.1%}")
        print(f"   Total de transações sem data: {total_no_dates}")
        
        if avg_extraction < 0.8:
            print(f"\n❌ PROBLEMA: Taxa de extração baixa ({avg_extraction:.1%})")
            print("   Muitas transações podem estar sendo perdidas")
        
        if avg_balance_accuracy < 0.9:
            print(f"\n❌ PROBLEMA: Precisão de saldo baixa ({avg_balance_accuracy:.1%})")
            print("   Cálculos de saldo inconsistentes")

if __name__ == "__main__":
    main()