#!/usr/bin/env python3
"""
DEBUG PDF CONTENT - Ver conteúdo do PDF para ajustar parsing
"""

import fitz  # PyMuPDF

def debug_pdf_content():
    pdf_path = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/modelos/Janeiro 2020.pdf"
    
    try:
        doc = fitz.open(pdf_path)
        
        print("=== CONTEÚDO DO PDF ===")
        print(f"Páginas: {doc.page_count}")
        print("")
        
        for page_num in range(min(2, doc.page_count)):  # Primeiras 2 páginas
            print(f"--- PÁGINA {page_num + 1} ---")
            page = doc[page_num]
            text = page.get_text()
            
            # Mostrar primeiras 50 linhas
            lines = text.split('\n')
            for i, line in enumerate(lines[:50]):
                if line.strip():
                    print(f"{i+1:2d}: {line}")
            print("")
        
        doc.close()
        
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    debug_pdf_content()