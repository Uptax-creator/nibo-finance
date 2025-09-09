#!/usr/bin/env python3
"""
EXTRATOR SIMPLES MVP - Processamento rápido de extratos bancários
OBJETIVO: Extrair dados usando PyMuPDF + parsing simples - SEM APIs externas
"""

import os
import json
import fitz  # PyMuPDF
from pathlib import Path
import logging
from datetime import datetime
from typing import List, Dict
import re

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimpleExtractorMVP:
    def __init__(self):
        """Inicializar extrator simples"""
        logger.info("✅ Simple Extractor MVP inicializado")
    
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
    
    def parse_banking_text(self, text: str, filename: str) -> Dict:
        """Parsear texto do extrato bancário usando regex"""
        
        extracted_data = {
            "accountInfo": {
                "bank": "Banco Bradesco S.A.",
                "accountNumber": self._extract_account_number(text),
                "period": filename.replace('.pdf', ''),
                "initialBalance": self._extract_initial_balance(text),
                "finalBalance": self._extract_final_balance(text)
            },
            "transactions": self._extract_transactions(text)
        }
        
        return extracted_data
    
    def _extract_account_number(self, text: str) -> str:
        """Extrair número da conta"""
        patterns = [
            r'Conta[:\s]+(\d+[-\s]*\d*)',
            r'Account[:\s]+(\d+[-\s]*\d*)',
            r'C/C[:\s]+(\d+[-\s]*\d*)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return "N/A"
    
    def _extract_initial_balance(self, text: str) -> float:
        """Extrair saldo inicial"""
        patterns = [
            r'Saldo Anterior[:\s]+([R$\s]*)([\d.,]+)',
            r'Saldo Inicial[:\s]+([R$\s]*)([\d.,]+)',
            r'Previous Balance[:\s]+([R$\s]*)([\d.,]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value_str = match.group(2).replace('.', '').replace(',', '.')
                try:
                    return float(value_str)
                except:
                    continue
        return 0.0
    
    def _extract_final_balance(self, text: str) -> float:
        """Extrair saldo final"""
        patterns = [
            r'Saldo Atual[:\s]+([R$\s]*)([\d.,]+)',
            r'Saldo Final[:\s]+([R$\s]*)([\d.,]+)',
            r'Current Balance[:\s]+([R$\s]*)([\d.,]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value_str = match.group(2).replace('.', '').replace(',', '.')
                try:
                    return float(value_str)
                except:
                    continue
        return 0.0
    
    def _extract_transactions(self, text: str) -> List[Dict]:
        """Extrair transações do texto"""
        transactions = []
        current_date = None
        
        # Padrões para linhas de transação
        # Formato típico: DD/MM/YYYY DESCRIÇÃO DOCUMENTO VALOR SALDO
        transaction_pattern = r'(\\d{2}/\\d{2}/\\d{4})?\\s+([^\\d]+?)\\s+(\\S+)?\\s+(\\d[\\d.,]*)?\\s+(\\d[\\d.,]*)$'
        
        lines = text.split('\\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Tentar extrair data da linha
            date_match = re.search(r'(\\d{2}/\\d{2}/\\d{4})', line)
            if date_match:
                current_date = date_match.group(1)
            
            # Tentar extrair valores monetários (números com vírgula)
            money_values = re.findall(r'\\d+[\\d.,]*,\\d{2}', line)
            
            if len(money_values) >= 1 and current_date:
                # Tentar determinar se é crédito ou débito
                credit_amount = 0.0
                debit_amount = 0.0
                balance = 0.0
                
                # Lógica simples: último valor é saldo, penúltimo é movimentação
                if len(money_values) >= 2:
                    balance = self._parse_money_value(money_values[-1])
                    movement = self._parse_money_value(money_values[-2])
                    
                    # Determinar se é crédito ou débito baseado no contexto
                    if any(keyword in line.lower() for keyword in ['credito', 'deposito', 'pix recebido', 'ted recebido']):
                        credit_amount = movement
                    else:
                        debit_amount = movement
                elif len(money_values) == 1:
                    balance = self._parse_money_value(money_values[0])
                
                # Extrair descrição (aproximação)
                description = re.sub(r'\\d{2}/\\d{2}/\\d{4}', '', line)
                description = re.sub(r'\\d+[\\d.,]*,\\d{2}', '', description)
                description = description.strip()[:50]  # Limitar tamanho
                
                transaction = {
                    "data": current_date,
                    "lancamento": description,
                    "dcto": "N/A",
                    "creditAmount": credit_amount,
                    "debitAmount": debit_amount,
                    "saldo": balance
                }
                
                transactions.append(transaction)
        
        logger.info(f"Extraídas {len(transactions)} transações (parsing simples)")
        return transactions
    
    def _parse_money_value(self, value_str: str) -> float:
        """Converter string monetária para float"""
        try:
            # Remover pontos de milhares e trocar vírgula por ponto decimal
            cleaned = value_str.replace('.', '').replace(',', '.')
            return float(cleaned)
        except:
            return 0.0
    
    def process_pdf(self, pdf_path: str) -> Dict:
        """Processar um PDF"""
        try:
            logger.info(f"📄 Processando: {Path(pdf_path).name}")
            
            # Extrair texto
            text_content = self.extract_text_from_pdf(pdf_path)
            if not text_content:
                return None
            
            # Parsear dados bancários
            extracted_data = self.parse_banking_text(text_content, Path(pdf_path).name)
            
            logger.info(f"✅ {Path(pdf_path).name}: {len(extracted_data['transactions'])} transações")
            return extracted_data
            
        except Exception as e:
            logger.error(f"❌ Erro ao processar {pdf_path}: {e}")
            return None
    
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
                "extractor": "Simple_Extractor_MVP_v1.0",
                "engine": "PyMuPDF + Regex Parsing"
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
    OUTPUT_DIR = "./extracted_data_simple"
    
    # Validar diretório
    if not os.path.exists(PDF_DIR):
        # Tentar outros caminhos possíveis
        alt_paths = [
            "./zprojects/nibo_finance/modelos",
            "../zprojects/nibo_finance/modelos"
        ]
        for alt_path in alt_paths:
            if os.path.exists(alt_path):
                PDF_DIR = alt_path
                break
        else:
            print(f"❌ Diretório de PDFs não encontrado: {PDF_DIR}")
            return
    
    # Inicializar extrator
    extractor = SimpleExtractorMVP()
    
    # Processar PDFs
    logger.info("🚀 Iniciando processamento com Simple Extractor...")
    logger.info(f"📁 Diretório: {PDF_DIR}")
    start_time = time.time()
    
    results = extractor.process_directory(PDF_DIR, OUTPUT_DIR)
    
    # Consolidar resultados
    consolidated_file = extractor.create_consolidated_json(OUTPUT_DIR)
    
    # Relatório final
    duration = time.time() - start_time
    logger.info("=" * 60)
    logger.info("📊 RELATÓRIO FINAL - SIMPLE EXTRACTOR")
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