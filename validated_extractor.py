#!/usr/bin/env python3
"""
EXTRATOR VALIDADO v2.0 - Com controle completo de qualidade
OBJETIVO: Extrair TODAS as transações com validação de saldo
"""

import os
import json
import fitz
from pathlib import Path
import logging
from datetime import datetime
from typing import List, Dict, Tuple
import re

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ValidatedExtractor:
    def __init__(self):
        """Inicializar extrator com validação"""
        logger.info("✅ Validated Extractor v2.0 inicializado")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extrair texto do PDF"""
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
    
    def find_transaction_section(self, lines: List[str]) -> Tuple[int, int]:
        """Encontrar início e fim da seção de transações"""
        start_idx = -1
        end_idx = len(lines)
        
        for i, line in enumerate(lines):
            # Início da seção (após cabeçalho)
            if 'Saldo (R$)' in line or 'Saldo(R$)' in line:
                start_idx = i + 1
            
            # Possíveis finais da seção
            if any(term in line.upper() for term in ['ÚLTIMOS LANÇAMENTOS', 'FIM DO EXTRATO', 'TOTAL DÉBITOS']):
                end_idx = min(end_idx, i)
        
        if start_idx == -1:
            logger.warning("Não encontrou início da seção de transações")
            start_idx = 0
        
        return start_idx, end_idx
    
    def extract_all_transactions_detailed(self, lines: List[str], start_idx: int, end_idx: int) -> List[Dict]:
        """Extrair TODAS as transações com análise detalhada linha por linha"""
        transactions = []
        current_date = None
        
        # Processar linha por linha na seção de transações
        i = start_idx
        while i < end_idx:
            line = lines[i].strip()
            
            if not line:
                i += 1
                continue
            
            # 1. VERIFICAR SE É UMA DATA
            date_match = re.match(r'^(\d{2}/\d{2}/\d{4})', line)
            if date_match:
                current_date = date_match.group(1)
                logger.debug(f"Nova data encontrada: {current_date}")
                i += 1
                continue
            
            # 2. VERIFICAR SE LINHA CONTÉM SALDO (valor monetário > 1000)
            money_values = re.findall(r'(\d{1,3}(?:\.\d{3})*,\d{2})', line)
            potential_balances = []
            
            for money_val in money_values:
                value = self._parse_money_value(money_val)
                if value > 100:  # Valor significativo (pode ser saldo)
                    potential_balances.append(value)
            
            # 3. SE TEM SALDO E DATA, PODE SER UMA TRANSAÇÃO
            if potential_balances and current_date:
                # Construir transação a partir desta linha e próximas
                transaction = self._build_transaction_from_lines(lines, i, current_date)
                
                if transaction:
                    transactions.append(transaction)
                    logger.debug(f"Transação extraída: {transaction['data']} - {transaction['saldo']}")
            
            i += 1
        
        logger.info(f"Extração detalhada: {len(transactions)} transações encontradas")
        return transactions
    
    def _build_transaction_from_lines(self, lines: List[str], start_idx: int, date: str) -> Dict:
        """Construir transação completa analisando múltiplas linhas"""
        
        # Coletar até 5 linhas consecutivas para análise
        context_lines = []
        for i in range(start_idx, min(start_idx + 5, len(lines))):
            if lines[i].strip():
                context_lines.append(lines[i].strip())
        
        combined_text = ' '.join(context_lines)
        
        # Extrair valores monetários
        money_values = re.findall(r'(\d{1,3}(?:\.\d{3})*,\d{2})', combined_text)
        parsed_values = [self._parse_money_value(v) for v in money_values]
        
        if not parsed_values:
            return None
        
        # Extrair descrição (remover valores e datas)
        description = combined_text
        description = re.sub(r'\d{2}/\d{2}/\d{4}', '', description)  # Remove datas
        description = re.sub(r'\d{1,3}(?:\.\d{3})*,\d{2}', '', description)  # Remove valores
        description = re.sub(r'\s+', ' ', description).strip()[:100]  # Limpar e limitar
        
        # Extrair documento (sequência de dígitos)
        doc_match = re.search(r'\b(\d{5,})\b', combined_text)
        documento = doc_match.group(1) if doc_match else ""
        
        # Determinar crédito, débito e saldo
        credit_amount = 0.0
        debit_amount = 0.0
        balance = 0.0
        
        if len(parsed_values) >= 1:
            # Último valor geralmente é o saldo
            balance = parsed_values[-1]
            
            # Se há múltiplos valores, o primeiro pode ser movimentação
            if len(parsed_values) >= 2:
                movement = parsed_values[-2]
                
                # Determinar se é crédito ou débito pela descrição
                if any(word in description.upper() for word in ['REMET', 'RECEB', 'CREDIT', 'DEPOSITO']):
                    credit_amount = movement
                else:
                    debit_amount = movement
        
        return {
            "data": date,
            "lancamento": description,
            "dcto": documento,
            "creditAmount": credit_amount,
            "debitAmount": debit_amount,
            "saldo": balance
        }
    
    def _parse_money_value(self, value_str: str) -> float:
        """Converter string monetária para float"""
        try:
            if ',' in value_str:
                parts = value_str.split(',')
                integer_part = parts[0].replace('.', '')
                decimal_part = parts[1]
                return float(f"{integer_part}.{decimal_part}")
            else:
                return float(value_str.replace('.', ''))
        except:
            return 0.0
    
    def validate_transaction_sequence(self, transactions: List[Dict]) -> Dict:
        """Validar sequência de transações e saldos"""
        validation_report = {
            "total_transactions": len(transactions),
            "balance_errors": [],
            "missing_dates": 0,
            "corrected_dates": 0,
            "balance_accuracy": 0.0
        }
        
        if not transactions:
            return validation_report
        
        # 1. CORRIGIR DATAS AUSENTES (usar data anterior)
        for i in range(len(transactions)):
            if not transactions[i].get('data') or transactions[i]['data'] == '':
                if i > 0:
                    transactions[i]['data'] = transactions[i-1]['data']
                    validation_report["corrected_dates"] += 1
                else:
                    validation_report["missing_dates"] += 1
        
        # 2. VALIDAR SEQUÊNCIA DE SALDOS
        balance_errors = 0
        for i in range(1, len(transactions)):
            prev_tx = transactions[i-1]
            curr_tx = transactions[i]
            
            prev_balance = prev_tx.get('saldo', 0)
            curr_balance = curr_tx.get('saldo', 0)
            credit = curr_tx.get('creditAmount', 0)
            debit = curr_tx.get('debitAmount', 0)
            
            expected_balance = prev_balance + credit - debit
            
            # Permitir diferença de até R$ 0.10 (arredondamento)
            if abs(expected_balance - curr_balance) > 0.10:
                validation_report["balance_errors"].append({
                    "transaction": i,
                    "date": curr_tx.get('data'),
                    "expected": round(expected_balance, 2),
                    "actual": round(curr_balance, 2),
                    "difference": round(curr_balance - expected_balance, 2)
                })
                balance_errors += 1
        
        validation_report["balance_accuracy"] = 1 - (balance_errors / max(len(transactions) - 1, 1))
        
        return validation_report
    
    def process_pdf_with_validation(self, pdf_path: str) -> Dict:
        """Processar PDF com validação completa"""
        filename = Path(pdf_path).name
        logger.info(f"📄 Processando com validação: {filename}")
        
        try:
            # 1. Extrair texto
            text_content = self.extract_text_from_pdf(pdf_path)
            if not text_content:
                return None
            
            lines = [line.strip() for line in text_content.split('\n') if line.strip()]
            
            # 2. Encontrar seção de transações
            start_idx, end_idx = self.find_transaction_section(lines)
            logger.info(f"Seção de transações: linhas {start_idx} a {end_idx} ({end_idx - start_idx} linhas)")
            
            # 3. Extrair transações com análise detalhada
            transactions = self.extract_all_transactions_detailed(lines, start_idx, end_idx)
            
            # 4. Validar sequência
            validation_report = self.validate_transaction_sequence(transactions)
            
            # 5. Extrair informações da conta
            account_info = self._extract_account_info_improved(lines)
            account_info['period'] = filename.replace('.pdf', '')
            
            # 6. Relatório de qualidade
            total_lines_with_money = len([l for l in lines if re.search(r'\d+,\d{2}', l)])
            extraction_rate = len(transactions) / max(total_lines_with_money, 1)
            
            logger.info(f"✅ {filename}:")
            logger.info(f"   📊 {len(transactions)} transações extraídas")
            logger.info(f"   📈 Taxa de extração: {extraction_rate:.1%}")
            logger.info(f"   🎯 Precisão de saldo: {validation_report['balance_accuracy']:.1%}")
            logger.info(f"   📅 Datas corrigidas: {validation_report['corrected_dates']}")
            
            return {
                "accountInfo": account_info,
                "transactions": transactions,
                "validation": validation_report,
                "quality_metrics": {
                    "extraction_rate": extraction_rate,
                    "balance_accuracy": validation_report['balance_accuracy'],
                    "total_lines_analyzed": total_lines_with_money,
                    "transactions_extracted": len(transactions)
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Erro ao processar {filename}: {e}")
            return None
    
    def _extract_account_info_improved(self, lines: List[str]) -> Dict:
        """Extrair informações da conta melhoradas"""
        account_info = {
            "bank": "Banco Bradesco S.A.",
            "accountNumber": "N/A",
            "initialBalance": 0.0,
            "finalBalance": 0.0
        }
        
        for i, line in enumerate(lines):
            # Número da conta
            if '|' in line and re.search(r'\d{4,5}\s*\|\s*\d{6,8}-\d', line):
                parts = line.split('|')
                if len(parts) >= 2:
                    account_info['accountNumber'] = parts[1].strip()
            
            # Saldo inicial
            if 'SALDO ANTERIOR' in line.upper():
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    money_match = re.search(r'(\d{1,3}(?:\.\d{3})*,\d{2})', next_line)
                    if money_match:
                        account_info['initialBalance'] = self._parse_money_value(money_match.group(1))
        
        return account_info

def main():
    """Função principal"""
    
    # Testar com um arquivo primeiro
    test_pdf = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/movimento_pdf/2021_pdf/Janeiro.pdf"
    
    extractor = ValidatedExtractor()
    
    logger.info("🧪 TESTE DO EXTRATOR VALIDADO")
    logger.info("=" * 50)
    
    result = extractor.process_pdf_with_validation(test_pdf)
    
    if result:
        output_file = "./test_validated_extraction.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📊 RESULTADO SALVO: {output_file}")
        logger.info("=" * 50)
        
        # Mostrar resumo
        metrics = result['quality_metrics']
        validation = result['validation']
        
        print(f"\n🎯 RESUMO DE QUALIDADE:")
        print(f"   Taxa de extração: {metrics['extraction_rate']:.1%}")
        print(f"   Precisão de saldo: {metrics['balance_accuracy']:.1%}")
        print(f"   Transações: {metrics['transactions_extracted']}")
        print(f"   Erros de saldo: {len(validation['balance_errors'])}")
        print(f"   Datas corrigidas: {validation['corrected_dates']}")
    else:
        logger.error("❌ Falha no teste")

if __name__ == "__main__":
    main()