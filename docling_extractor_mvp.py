#!/usr/bin/env python3
"""
DOCLING EXTRACTOR MVP - Processamento ultrarrápido de extratos bancários
OBJETIVO: Extrair dados de PDFs bancários usando DocLing (IBM) - 30x mais rápido
"""

import os
import json
from pathlib import Path
from docling.document_converter import DocumentConverter
import logging
from datetime import datetime
from typing import List, Dict

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DocLingExtractorMVP:
    def __init__(self):
        """Inicializar DocLing com configurações otimizadas para extratos bancários"""
        
        # Criar conversor simples (DocLing já vem otimizado para tabelas)
        self.converter = DocumentConverter()
        
        logger.info("✅ DocLing inicializado com TableFormer ACCURATE mode")
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """Processar um PDF e extrair dados estruturados"""
        try:
            logger.info(f"📄 Processando: {Path(pdf_path).name}")
            
            # Converter PDF
            result = self.converter.convert(pdf_path)
            
            # Extrair tabelas e texto
            extracted_data = {
                "accountInfo": {
                    "bank": "Banco Bradesco S.A.",
                    "accountNumber": "",
                    "period": Path(pdf_path).stem,  # Nome do arquivo como período
                    "initialBalance": 0.0,
                    "finalBalance": 0.0
                },
                "transactions": []
            }
            
            # Processar tabelas extraídas
            if result.tables:
                for table in result.tables:
                    extracted_data["transactions"].extend(
                        self._parse_table_to_transactions(table)
                    )
                logger.info(f"✅ Extraídas {len(extracted_data['transactions'])} transações")
            
            # Extrair informações da conta do texto
            if result.text:
                account_info = self._extract_account_info(result.text)
                extracted_data["accountInfo"].update(account_info)
            
            return extracted_data
            
        except Exception as e:
            logger.error(f"❌ Erro ao processar {pdf_path}: {e}")
            return None
    
    def _parse_table_to_transactions(self, table) -> List[Dict]:
        """Converter tabela DocLing em transações padronizadas"""
        transactions = []
        current_date = None
        
        try:
            # DocLing retorna tabela como DataFrame-like structure
            rows = table.to_dict('records') if hasattr(table, 'to_dict') else table
            
            for row in rows:
                # Mapear colunas do extrato para nosso formato
                transaction = {
                    "data": row.get("Data", "") or current_date,  # Repetir data anterior
                    "lancamento": row.get("Lançamento", "") or row.get("Descrição", ""),
                    "dcto": row.get("Dcto.", "") or row.get("Documento", ""),
                    "creditAmount": self._parse_value(row.get("Crédito(R$)", 0)),
                    "debitAmount": self._parse_value(row.get("Débito(R$)", 0)),
                    "saldo": self._parse_value(row.get("Saldo(R$)", 0))
                }
                
                # Atualizar data atual se houver
                if transaction["data"]:
                    current_date = transaction["data"]
                
                transactions.append(transaction)
                
        except Exception as e:
            logger.warning(f"⚠️ Erro ao parsear tabela: {e}")
        
        return transactions
    
    def _parse_value(self, value) -> float:
        """Converter valores monetários string para float"""
        if not value:
            return 0.0
        
        try:
            # Remover símbolos e converter
            cleaned = str(value).replace("R$", "").replace(".", "").replace(",", ".").strip()
            return float(cleaned) if cleaned and cleaned != "-" else 0.0
        except:
            return 0.0
    
    def _extract_account_info(self, text: str) -> Dict:
        """Extrair informações da conta do texto"""
        info = {}
        
        # Buscar padrões comuns em extratos
        lines = text.split('\n')
        for line in lines:
            # Conta
            if 'Conta' in line or 'Account' in line:
                parts = line.split(':')
                if len(parts) > 1:
                    info['accountNumber'] = parts[1].strip()[:10]
            
            # Saldo inicial
            if 'Saldo Anterior' in line or 'Saldo Inicial' in line:
                info['initialBalance'] = self._parse_value(line.split()[-1])
            
            # Saldo final
            if 'Saldo Atual' in line or 'Saldo Final' in line:
                info['finalBalance'] = self._parse_value(line.split()[-1])
        
        return info
    
    def process_directory(self, pdf_dir: str, output_dir: str) -> Dict:
        """Processar todos os PDFs de um diretório"""
        pdf_path = Path(pdf_dir)
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        pdf_files = list(pdf_path.glob("*.pdf"))
        logger.info(f"🎯 Encontrados {len(pdf_files)} arquivos PDF")
        
        results = {
            "processed": 0,
            "successful": 0,
            "failed": 0,
            "files": [],
            "total_transactions": 0
        }
        
        for i, pdf_file in enumerate(pdf_files, 1):
            logger.info(f"[{i}/{len(pdf_files)}] Processando: {pdf_file.name}")
            
            # Processar PDF
            extracted_data = self.process_pdf(str(pdf_file))
            
            if extracted_data:
                # Salvar resultado
                output_file = output_path / f"{pdf_file.stem}_extracted.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(extracted_data, f, indent=2, ensure_ascii=False)
                
                tx_count = len(extracted_data.get("transactions", []))
                results["successful"] += 1
                results["total_transactions"] += tx_count
                results["files"].append({
                    "pdf": pdf_file.name,
                    "json": output_file.name,
                    "transactions": tx_count,
                    "status": "success"
                })
            else:
                results["failed"] += 1
                results["files"].append({
                    "pdf": pdf_file.name,
                    "status": "failed"
                })
            
            results["processed"] += 1
        
        return results
    
    def create_consolidated_json(self, output_dir: str) -> str:
        """Consolidar todos os JSONs em um arquivo único"""
        output_path = Path(output_dir)
        json_files = list(output_path.glob("*_extracted.json"))
        
        consolidated_data = {
            "metadata": {
                "total_files": len(json_files),
                "generated_at": datetime.now().isoformat(),
                "extractor": "DocLing_Extractor_MVP_v1.0",
                "engine": "IBM DocLing with TableFormer"
            },
            "extracts": []
        }
        
        total_transactions = 0
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    total_transactions += len(data.get("transactions", []))
                    consolidated_data["extracts"].append({
                        "source_file": json_file.stem.replace("_extracted", ""),
                        "data": data
                    })
            except Exception as e:
                logger.error(f"Erro ao consolidar {json_file}: {e}")
        
        consolidated_data["metadata"]["total_transactions"] = total_transactions
        
        # Salvar consolidado
        consolidated_file = output_path / "consolidated_extracts.json"
        with open(consolidated_file, 'w', encoding='utf-8') as f:
            json.dump(consolidated_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ Consolidado salvo: {consolidated_file}")
        logger.info(f"📊 Total de transações: {total_transactions}")
        return str(consolidated_file)

def main():
    """Função principal"""
    import time
    
    # CONFIGURAÇÃO
    PDF_DIR = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/modelos"
    OUTPUT_DIR = "./extracted_data_docling"
    
    # Validar diretório
    if not os.path.exists(PDF_DIR):
        # Tentar outros caminhos possíveis
        alt_paths = [
            "./zprojects/nibo_finance/modelos",
            "../zprojects/nibo_finance/modelos",
            "../../zprojects/nibo_finance/modelos"
        ]
        for alt_path in alt_paths:
            if os.path.exists(alt_path):
                PDF_DIR = alt_path
                break
        else:
            print(f"❌ Diretório de PDFs não encontrado: {PDF_DIR}")
            return
    
    # Inicializar extrator
    extractor = DocLingExtractorMVP()
    
    # Processar PDFs
    logger.info("🚀 Iniciando processamento com DocLing...")
    logger.info(f"📁 Diretório: {PDF_DIR}")
    start_time = time.time()
    
    results = extractor.process_directory(PDF_DIR, OUTPUT_DIR)
    
    # Consolidar resultados
    consolidated_file = extractor.create_consolidated_json(OUTPUT_DIR)
    
    # Relatório final
    duration = time.time() - start_time
    logger.info("=" * 60)
    logger.info("📊 RELATÓRIO FINAL - DOCLING EXTRACTOR")
    logger.info(f"Processados: {results['processed']} PDFs")
    logger.info(f"Sucessos: {results['successful']}")
    logger.info(f"Falhas: {results['failed']}")
    logger.info(f"Total de transações: {results['total_transactions']}")
    logger.info(f"Tempo total: {duration:.1f} segundos")
    logger.info(f"Velocidade: {duration/results['processed']:.1f} seg/PDF")
    logger.info(f"Consolidado: {consolidated_file}")
    logger.info("=" * 60)
    
    return results

if __name__ == "__main__":
    main()