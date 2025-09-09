#!/usr/bin/env python3
"""
EXTRATOR OTIMIZADO MVP - Baseado no formato real do Bradesco
OBJETIVO: Extrair dados dos extratos com 100% precisão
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

class OptimizedExtractor:
    def __init__(self):
        """Inicializar extrator otimizado"""
        logger.info("✅ Optimized Extractor inicializado")
    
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
    
    def parse_bradesco_statement(self, text: str, filename: str) -> Dict:
        """Parsear extrato Bradesco com formato específico"""
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        extracted_data = {
            "accountInfo": {
                "bank": "Banco Bradesco S.A.",
                "accountNumber": self._extract_account_number(lines),
                "period": filename.replace('.pdf', ''),
                "initialBalance": self._extract_initial_balance(lines),
                "finalBalance": self._extract_final_balance(lines)
            },
            "transactions": self._extract_transactions_optimized(lines)
        }
        
        return extracted_data
    
    def _extract_account_number(self, lines: List[str]) -> str:
        """Extrair número da conta do formato Bradesco"""
        for i, line in enumerate(lines):
            if 'CC:' in line and i > 0:
                # Próxima linha pode ter o número
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    if re.match(r'\\d+', next_line):
                        return next_line.strip()
            
            # Padrão: AGENCIA | CONTA
            if '|' in line and re.search(r'\d{4,5}\s*\|\s*\d{7}-\d', line):
                parts = line.split('|')
                if len(parts) >= 2:
                    return parts[1].strip()
        
        return "N/A"
    
    def _extract_initial_balance(self, lines: List[str]) -> float:
        """Extrair saldo anterior"""
        for i, line in enumerate(lines):
            if 'SALDO ANTERIOR' in line.upper():
                # Próxima linha deve ter o valor
                if i + 1 < len(lines):
                    return self._parse_money_value(lines[i + 1])
        return 0.0
    
    def _extract_final_balance(self, lines: List[str]) -> float:
        """Extrair saldo final (último saldo das transações)"""
        last_balance = 0.0
        
        for i in range(len(lines) - 1, -1, -1):
            line = lines[i]
            # Procurar por valores monetários
            money_match = re.search(r'(\\d{1,3}(?:\\.\\d{3})*,\\d{2})', line)
            if money_match:
                # Verificar se pode ser um saldo (não é muito pequeno)
                value = self._parse_money_value(money_match.group(1))
                if value > 1000:  # Assumir que saldo final > 1000
                    return value
        
        return last_balance
    
    def _extract_transactions_optimized(self, lines: List[str]) -> List[Dict]:
        """Extrair transações com base no formato real do Bradesco"""
        transactions = []
        current_date = None
        i = 0
        
        # Encontrar início das transações (depois do cabeçalho)
        start_idx = 0
        for idx, line in enumerate(lines):
            if 'Saldo (R$)' in line:
                start_idx = idx + 1
                break
        
        # Processar linha por linha a partir das transações
        i = start_idx
        while i < len(lines):
            line = lines[i]
            
            # Verificar se é uma data (DD/MM/YYYY)
            date_match = re.match(r'(\d{2}/\d{2}/\d{4})', line)
            if date_match:
                current_date = date_match.group(1)
                
                # Próxima linha deve ser a descrição
                if i + 1 < len(lines):
                    description_line = lines[i + 1]
                    
                    # Coletar todas as linhas da descrição até encontrar documento/valor
                    description_parts = [description_line]
                    j = i + 2
                    
                    while j < len(lines):
                        next_line = lines[j]
                        
                        # Se encontrar número de documento (só números) ou valor monetário, parar
                        if (re.match(r'^\\d+$', next_line) or 
                            re.search(r'\\d{1,3}(?:\\.\\d{3})*,\\d{2}', next_line)):
                            break
                        
                        description_parts.append(next_line)
                        j += 1
                    
                    # Montar transação
                    description = ' '.join(description_parts).strip()
                    
                    # Procurar documento e valores nas próximas linhas
                    documento = ""
                    credit_amount = 0.0
                    debit_amount = 0.0
                    balance = 0.0
                    
                    # Buscar nas próximas 5 linhas por valores
                    for k in range(j, min(j + 5, len(lines))):
                        line_k = lines[k]
                        
                        # Documento (linha com só números)
                        if re.match(r'^\\d+$', line_k) and not documento:
                            documento = line_k
                        
                        # Valores monetários
                        money_values = re.findall(r'(\\d{1,3}(?:\\.\\d{3})*,\\d{2})', line_k)
                        for money_val in money_values:
                            value = self._parse_money_value(money_val)
                            
                            # Lógica para determinar se é crédito/débito/saldo
                            if balance == 0 and value > 1000:  # Provável saldo
                                balance = value
                            elif credit_amount == 0 and debit_amount == 0:
                                # Primeiro valor - determinar se é crédito ou débito
                                if (any(word in description.upper() for word in 
                                       ['TED-TRANSF ELET DISPON REMET', 'TRANSF CC PARA CC PJ']) 
                                    and 'REMET' in description.upper()):
                                    credit_amount = value
                                else:
                                    debit_amount = value
                    
                    # Criar transação
                    if current_date:
                        transaction = {
                            "data": current_date,
                            "lancamento": description,
                            "dcto": documento,
                            "creditAmount": credit_amount,
                            "debitAmount": debit_amount,
                            "saldo": balance
                        }
                        transactions.append(transaction)
                    
                    i = k  # Avançar para próxima possível transação
                else:
                    i += 1
            else:
                i += 1
        
        logger.info(f"Extraídas {len(transactions)} transações (parsing otimizado)")
        return transactions
    
    def _parse_money_value(self, value_str: str) -> float:
        """Converter string monetária brasileira para float"""
        try:
            # Formato: 1.234.567,89 -> 1234567.89
            if ',' in value_str:
                parts = value_str.split(',')
                integer_part = parts[0].replace('.', '')
                decimal_part = parts[1]
                result = float(f"{integer_part}.{decimal_part}")
                return result
            else:
                return float(value_str.replace('.', ''))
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
            extracted_data = self.parse_bradesco_statement(text_content, Path(pdf_path).name)
            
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
            
            if extracted_data and extracted_data.get("transactions"):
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

def main():
    """Função principal"""
    import time
    
    # CONFIGURAÇÃO
    PDF_DIR = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/modelos"
    OUTPUT_DIR = "./extracted_data_final"
    
    # Inicializar extrator
    extractor = OptimizedExtractor()
    
    # Processar PDFs
    logger.info("🚀 INICIANDO PROCESSAMENTO FINAL")
    start_time = time.time()
    
    results = extractor.process_directory(PDF_DIR, OUTPUT_DIR)
    
    # Relatório final
    duration = time.time() - start_time
    logger.info("=" * 60)
    logger.info("🎯 RESULTADO FINAL")
    logger.info(f"✅ Sucessos: {results['successful']}/{results['processed']}")
    logger.info(f"📊 Total de transações: {results['total_transactions']}")
    logger.info(f"⏱️ Tempo: {duration:.1f}s")
    logger.info("=" * 60)
    
    return results

if __name__ == "__main__":
    main()