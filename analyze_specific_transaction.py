#!/usr/bin/env python3
"""
ANALISADOR ESPECÍFICO DE TRANSAÇÕES
OBJETIVO: Entender padrão exato de uma transação específica
"""

import fitz
import re

def analyze_specific_lines():
    pdf_path = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/movimento_pdf/2021_pdf/Janeiro.pdf"
    
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Encontrar seção de transações
    start_idx = -1
    for i, line in enumerate(lines):
        if 'Saldo (R$)' in line:
            start_idx = i + 1
            break
    
    print("=== ANÁLISE DE TRANSAÇÃO ESPECÍFICA ===")
    print(f"Início das transações: linha {start_idx}")
    
    # Analisar primeiro grupo de transações do dia 04/01
    print("\n--- TRANSAÇÕES DO DIA 04/01/2021 ---")
    
    current_line = start_idx
    date_found = False
    transaction_lines = []
    
    for i in range(start_idx, min(start_idx + 50, len(lines))):
        line = lines[i]
        print(f"{i:3d}: {line}")
        
        # Procurar data 04/01/2021
        if '04/01/2021' in line:
            date_found = True
            print(f"     >>> DATA ENCONTRADA")
            transaction_lines = [i]
            continue
        
        # Se já encontrou a data, coletar próximas linhas
        if date_found and len(transaction_lines) < 8:
            transaction_lines.append(i)
            
            # Identificar padrões
            if re.search(r'-?\d{1,3}(?:\.\d{3})*,\d{2}', line):
                print(f"     >>> VALOR: {line}")
            
            if re.search(r'\b\d{5,9}\b', line):
                print(f"     >>> DOCUMENTO: {line}")
            
            # Parar se encontrar próxima data
            if re.match(r'^\d{2}/\d{2}/\d{4}', line) and '04/01/2021' not in line:
                break
    
    print(f"\n--- ANÁLISE DETALHADA DA PRIMEIRA TRANSAÇÃO ---")
    if transaction_lines:
        print("Linhas da transação:")
        for line_idx in transaction_lines:
            line = lines[line_idx]
            print(f"  {line_idx}: {line}")
            
            # Análise linha por linha
            if re.match(r'^\d{2}/\d{2}/\d{4}', line):
                print(f"       → DATA")
            elif re.search(r'-\d{1,3}(?:\.\d{3})*,\d{2}', line):
                debit_match = re.search(r'-\d{1,3}(?:\.\d{3})*,\d{2}', line)
                print(f"       → VALOR DÉBITO: {debit_match.group()}")
            elif re.match(r'^\d{1,3}(?:\.\d{3})*,\d{2}$', line):
                print(f"       → SALDO FINAL: {line}")
            elif re.search(r'\b\d{5,9}\b', line):
                doc_match = re.search(r'\b\d{5,9}\b', line)
                print(f"       → DOCUMENTO: {doc_match.group()}")
            else:
                print(f"       → DESCRIÇÃO: {line}")

if __name__ == "__main__":
    analyze_specific_lines()