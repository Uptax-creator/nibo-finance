#!/usr/bin/env python3
"""DEBUG - Entender estrutura detalhada do PDF"""

import fitz
import re

def debug_pdf_structure():
    pdf_path = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/movimento_pdf/2021_pdf/Janeiro.pdf"
    
    doc = fitz.open(pdf_path)
    
    print("=== ESTRUTURA DETALHADA DO PDF ===")
    print(f"Páginas: {doc.page_count}")
    
    for page_num in range(min(3, doc.page_count)):
        print(f"\n--- PÁGINA {page_num + 1} ---")
        page = doc[page_num]
        text = page.get_text()
        
        lines = text.split('\n')
        print(f"Total de linhas: {len(lines)}")
        
        # Procurar por padrões importantes
        date_lines = []
        money_lines = []
        header_lines = []
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            # Linhas com data
            if re.search(r'\d{2}/\d{2}/\d{4}', line):
                date_lines.append((i, line))
            
            # Linhas com valores monetários
            if re.search(r'\d+,\d{2}', line):
                money_lines.append((i, line))
            
            # Possíveis cabeçalhos
            if any(word in line.upper() for word in ['DATA', 'LANÇAMENTO', 'SALDO', 'DÉBITO', 'CRÉDITO']):
                header_lines.append((i, line))
        
        print(f"\n📅 PRIMEIRAS 5 LINHAS COM DATAS:")
        for i, (line_num, line) in enumerate(date_lines[:5]):
            print(f"  {line_num:3d}: {line}")
        
        print(f"\n💰 PRIMEIRAS 5 LINHAS COM VALORES:")
        for i, (line_num, line) in enumerate(money_lines[:5]):
            print(f"  {line_num:3d}: {line}")
        
        print(f"\n📋 CABEÇALHOS ENCONTRADOS:")
        for line_num, line in header_lines:
            print(f"  {line_num:3d}: {line}")
        
        # Procurar por seção específica de transações
        transaction_start = -1
        for i, line in enumerate(lines):
            if 'Saldo (R$)' in line or 'Saldo(R$)' in line:
                transaction_start = i
                print(f"\n🎯 INÍCIO DAS TRANSAÇÕES ENCONTRADO NA LINHA {i}:")
                print(f"  {line}")
                
                # Mostrar próximas 10 linhas
                print(f"\n📊 PRÓXIMAS 10 LINHAS APÓS CABEÇALHO:")
                for j in range(i+1, min(i+11, len(lines))):
                    if lines[j].strip():
                        print(f"  {j:3d}: {lines[j].strip()}")
                break
        
        if transaction_start == -1:
            print("\n❌ Não encontrou início da seção de transações")
            
            # Mostrar algumas linhas no meio do documento
            mid_start = len(lines) // 3
            print(f"\n🔍 LINHAS NO MEIO DO DOCUMENTO ({mid_start}-{mid_start+20}):")
            for i in range(mid_start, min(mid_start + 20, len(lines))):
                if lines[i].strip():
                    print(f"  {i:3d}: {lines[i].strip()}")
    
    doc.close()

if __name__ == "__main__":
    debug_pdf_structure()