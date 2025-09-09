#!/usr/bin/env python3
"""
PDF EXTRACTOR MVP - Processamento em lote de extratos bancários
OBJETIVO: Extrair dados de 60 PDFs rapidamente usando PyMuPDF + Gemini API
"""

import os
import json
import fitz  # PyMuPDF
import google.generativeai as genai
from pathlib import Path
import time
from datetime import datetime
import logging
from typing import List, Dict, Optional

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PDFExtractorMVP:
    def __init__(self, api_key: str):
        """Inicializar extrator com API key do Gemini"""
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-pro')
        
        # Prompt otimizado para extração de extratos bancários
        self.prompt = """
Analise este extrato bancário PDF e extraia os dados no formato JSON EXATO abaixo.

REGRAS CRÍTICAS:
1. Repetir a data anterior quando uma transação não tem data
2. Usar creditAmount (valores positivos) e debitAmount (valores negativos) 
3. Manter saldo como está no documento
4. Não inventar dados - usar "N/A" se não encontrar

FORMATO JSON OBRIGATÓRIO:
{
  "accountInfo": {
    "bank": "Banco Bradesco S.A.",
    "accountNumber": "XXXXX-X",
    "period": "Janeiro 2020",
    "initialBalance": 0.0,
    "finalBalance": 0.0
  },
  "transactions": [
    {
      "data": "02/01/2020",
      "lancamento": "Descrição da transação",
      "dcto": "DOC número",
      "creditAmount": 1000.50,
      "debitAmount": 0,
      "saldo": 1000.50
    }
  ]
}

IMPORTANTE: Retorne APENAS o JSON, sem explicações ou texto adicional.
"""

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extrair texto do PDF usando PyMuPDF"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            logger.error(f"Erro ao extrair texto de {pdf_path}: {e}")
            return ""

    def process_with_gemini(self, text_content: str, pdf_name: str) -> Optional[Dict]:
        """Processar texto com Gemini API"""
        try:
            logger.info(f"Processando {pdf_name} com Gemini...")
            
            response = self.model.generate_content(
                f"{self.prompt}\n\nTexto do PDF:\n{text_content[:8000]}",  # Limitar tamanho
                generation_config={
                    "temperature": 0.1,
                    "top_p": 0.8,
                    "top_k": 1,
                    "max_output_tokens": 4096,
                }
            )
            
            if response.text:
                # Limpar resposta e tentar parse JSON
                cleaned_response = response.text.strip()
                if cleaned_response.startswith('```json'):
                    cleaned_response = cleaned_response[7:]
                if cleaned_response.endswith('```'):
                    cleaned_response = cleaned_response[:-3]
                
                cleaned_response = cleaned_response.strip()
                
                # Parse JSON
                data = json.loads(cleaned_response)
                logger.info(f"✅ {pdf_name}: {len(data.get('transactions', []))} transações extraídas")
                return data
            else:
                logger.error(f"❌ {pdf_name}: Resposta vazia do Gemini")
                return None
                
        except json.JSONDecodeError as e:
            logger.error(f"❌ {pdf_name}: Erro JSON - {e}")
            logger.error(f"Resposta problemática: {response.text[:200]}...")
            return None
        except Exception as e:
            logger.error(f"❌ {pdf_name}: Erro geral - {e}")
            return None

    def process_directory(self, pdf_dir: str, output_dir: str) -> Dict:
        """Processar todos os PDFs de um diretório"""
        pdf_path = Path(pdf_dir)
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        pdf_files = list(pdf_path.glob("*.pdf"))
        logger.info(f"Encontrados {len(pdf_files)} arquivos PDF")
        
        results = {
            "processed": 0,
            "successful": 0,
            "failed": 0,
            "files": []
        }
        
        for i, pdf_file in enumerate(pdf_files, 1):
            logger.info(f"[{i}/{len(pdf_files)}] Processando: {pdf_file.name}")
            
            # Extrair texto
            text_content = self.extract_text_from_pdf(str(pdf_file))
            if not text_content:
                results["failed"] += 1
                continue
            
            # Processar com Gemini
            extracted_data = self.process_with_gemini(text_content, pdf_file.name)
            
            if extracted_data:
                # Salvar resultado
                output_file = output_path / f"{pdf_file.stem}_extracted.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(extracted_data, f, indent=2, ensure_ascii=False)
                
                results["successful"] += 1
                results["files"].append({
                    "pdf": pdf_file.name,
                    "json": output_file.name,
                    "transactions": len(extracted_data.get("transactions", [])),
                    "status": "success"
                })
            else:
                results["failed"] += 1
                results["files"].append({
                    "pdf": pdf_file.name,
                    "status": "failed"
                })
            
            results["processed"] += 1
            
            # Pausa para não sobrecarregar API
            time.sleep(2)
        
        return results

    def create_consolidated_json(self, output_dir: str) -> str:
        """Consolidar todos os JSONs em um arquivo único"""
        output_path = Path(output_dir)
        json_files = list(output_path.glob("*_extracted.json"))
        
        consolidated_data = {
            "metadata": {
                "total_files": len(json_files),
                "generated_at": datetime.now().isoformat(),
                "extractor": "PDF_Extractor_MVP_v1.0"
            },
            "extracts": []
        }
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    consolidated_data["extracts"].append({
                        "source_file": json_file.stem.replace("_extracted", ""),
                        "data": data
                    })
            except Exception as e:
                logger.error(f"Erro ao consolidar {json_file}: {e}")
        
        # Salvar consolidado
        consolidated_file = output_path / "consolidated_extracts.json"
        with open(consolidated_file, 'w', encoding='utf-8') as f:
            json.dump(consolidated_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ Consolidado salvo: {consolidated_file}")
        return str(consolidated_file)

def main():
    """Função principal"""
    # CONFIGURAÇÃO
    API_KEY = "YOUR_GEMINI_API_KEY_HERE"  # Substituir pela sua API key
    PDF_DIR = "/path/to/your/pdfs"        # Diretório com os PDFs
    OUTPUT_DIR = "./extracted_data"       # Diretório de saída
    
    # Validar configuração
    if API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        print("❌ Configure sua API_KEY do Gemini no script!")
        return
    
    if not os.path.exists(PDF_DIR):
        print(f"❌ Diretório de PDFs não encontrado: {PDF_DIR}")
        return
    
    # Inicializar extrator
    extractor = PDFExtractorMVP(API_KEY)
    
    # Processar PDFs
    logger.info("🚀 Iniciando processamento em lote...")
    start_time = time.time()
    
    results = extractor.process_directory(PDF_DIR, OUTPUT_DIR)
    
    # Consolidar resultados
    consolidated_file = extractor.create_consolidated_json(OUTPUT_DIR)
    
    # Relatório final
    duration = time.time() - start_time
    logger.info("=" * 50)
    logger.info("📊 RELATÓRIO FINAL")
    logger.info(f"Processados: {results['processed']}")
    logger.info(f"Sucessos: {results['successful']}")
    logger.info(f"Falhas: {results['failed']}")
    logger.info(f"Tempo total: {duration:.1f} segundos")
    logger.info(f"Consolidado: {consolidated_file}")
    logger.info("=" * 50)
    
    return results

if __name__ == "__main__":
    main()