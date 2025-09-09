#!/usr/bin/env python3
"""
EXTRATOR FINAL v3.0 - Com Pandas e Validação Completa
OBJETIVO: Extrair TODAS as transações com precisão máxima e validação de saldo
"""

import os
import json
import fitz
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime
from typing import List, Dict, Tuple
import re
from tabulate import tabulate

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FinalExtractorPandas:
    def __init__(self):
        """Inicializar extrator final com Pandas"""
        logger.info("✅ Final Extractor v3.0 (Pandas) inicializado")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extrair texto do PDF"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text() + "\n"
            doc.close()
            return text
        except Exception as e:
            logger.error(f"Erro ao extrair texto de {pdf_path}: {e}")
            return ""
    
    def parse_transaction_lines(self, text: str) -> List[Dict]:
        """Parsear linhas usando padrão Bradesco: Data -> Descrição -> Documento -> Valor -> Saldo"""
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # Encontrar início das transações (após "Saldo (R$)")
        start_idx = -1
        for i, line in enumerate(lines):
            if 'Saldo (R$)' in line:
                start_idx = i + 1
                break
        
        if start_idx == -1:
            logger.warning("Não encontrou início das transações")
            start_idx = 0
        
        transactions = []
        current_date = None
        i = start_idx
        
        while i < len(lines):
            line = lines[i]
            
            # 1. VERIFICAR SE É UMA DATA
            date_match = re.match(r'^(\d{2}/\d{2}/\d{4})', line)
            if date_match:
                current_date = date_match.group(1)
                i += 1
                continue
            
            # 2. VERIFICAR SE É UMA LINHA DE SALDO FINAL (valor isolado positivo grande)
            if re.match(r'^\d{1,3}(?:\.\d{3})*,\d{2}$', line.strip()):
                balance_value = self._parse_brazilian_money(line.strip())
                # Só considerar como saldo se for um valor razoável (> R$ 100)
                if current_date and balance_value > 100:
                    # Esta é uma linha de saldo - construir transação olhando para trás
                    transaction = self._extract_transaction_backward(lines, i, current_date)
                    if transaction and (transaction['creditAmount'] > 0 or transaction['debitAmount'] > 0):
                        transactions.append(transaction)
                        logger.debug(f"Transação válida: {transaction['data']} - Mov: {transaction.get('creditAmount', 0) or transaction.get('debitAmount', 0)} - Saldo: {transaction['saldo']}")
            
            i += 1
        
        logger.info(f"Parsing usando padrão Bradesco: {len(transactions)} transações encontradas")
        return transactions
    
    def _extract_transaction_backward(self, lines: List[str], balance_line_idx: int, date: str) -> Dict:
        """Extrair transação usando padrão Bradesco: Date -> Description -> Document -> Movement -> Balance"""
        
        # O saldo está na linha atual
        balance_value = self._parse_brazilian_money(lines[balance_line_idx])
        
        # A linha imediatamente anterior ao saldo deve ser o valor da movimentação
        movement_value = 0.0
        description_lines = []
        document = ""
        
        # Verificar linha anterior como valor de movimentação
        if balance_line_idx > 0:
            prev_line = lines[balance_line_idx - 1].strip()
            if re.match(r'^-?\d{1,3}(?:\.\d{3})*,\d{2}$', prev_line):
                movement_value = self._parse_brazilian_money(prev_line)
                logger.debug(f"Movimento encontrado: {movement_value}")
        
        # Procurar documento e descrição nas linhas anteriores (máximo 8 linhas)
        start_search = max(0, balance_line_idx - 8)
        
        for j in range(balance_line_idx - 2, start_search - 1, -1):  # Começar 2 linhas antes (pular movimento)
            prev_line = lines[j].strip()
            
            # Parar se encontrar uma data (indica início de outra transação)
            if re.match(r'^\d{2}/\d{2}/\d{4}', prev_line):
                break
                
            # Parar se encontrar outro saldo (linha anterior completa)
            if re.match(r'^-?\d{1,3}(?:\.\d{3})*,\d{2}$', prev_line):
                break
            
            # Verificar se é número de documento
            if re.match(r'^\d{5,9}$', prev_line) and not document:
                document = prev_line
                logger.debug(f"Documento encontrado: {document}")
                continue
            
            # Adicionar à descrição se não for cabeçalho ou vazia
            if prev_line and prev_line not in ['Data', 'Lançamento', 'Dcto.', 'Crédito (R$)', 'Débito (R$)', 'Saldo (R$)', 'SALDO ANTERIOR']:
                description_lines.append(prev_line)
        
        # Montar descrição final
        description = ' '.join(reversed(description_lines))
        description = re.sub(r'\s+', ' ', description).strip()[:100]
        
        # Determinar crédito ou débito baseado no saldo anterior
        credit_amount = 0.0
        debit_amount = 0.0
        
        if movement_value < 0:
            debit_amount = abs(movement_value)
        elif movement_value > 0:
            credit_amount = movement_value
        
        logger.debug(f"Transação: {date} | Desc: {description[:30]} | Mov: {movement_value} | Saldo: {balance_value}")
        
        return {
            "data": date,
            "lancamento": description,
            "dcto": document,
            "creditAmount": credit_amount,
            "debitAmount": debit_amount,
            "saldo": balance_value
        }
    
    def _build_transaction_from_context(self, context_lines: List[str], date: str) -> Dict:
        """Construir transação a partir do contexto"""
        
        full_context = ' '.join(context_lines)
        
        # Extrair TODOS os valores monetários
        money_matches = re.findall(r'(-?\d{1,3}(?:\.\d{3})*,\d{2})', full_context)
        values = [self._parse_brazilian_money(m) for m in money_matches]
        
        if not values:
            return None
        
        # Montar descrição (remover valores monetários e limpar)
        description = full_context
        for match in money_matches:
            description = description.replace(match, '')
        description = re.sub(r'\s+', ' ', description).strip()
        
        # Extrair documento (números grandes)
        doc_match = re.search(r'\b(\d{5,9})\b', full_context)
        documento = doc_match.group(1) if doc_match else ""
        
        # Lógica de valores:
        credit_amount = 0.0
        debit_amount = 0.0
        balance = 0.0
        
        if len(values) == 1:
            # Apenas um valor - pode ser movimento ou saldo
            value = values[0]
            if value < 0:
                debit_amount = abs(value)
            else:
                # Se valor é grande (>10000), provavelmente é saldo
                if value > 10000:
                    balance = value
                else:
                    credit_amount = value
        elif len(values) >= 2:
            # Múltiplos valores - primeiro é movimento, último é saldo
            movement = values[0]
            balance = values[-1]
            
            if movement < 0:
                debit_amount = abs(movement)
            else:
                credit_amount = movement
        
        return {
            "data": date,
            "lancamento": description[:100],  # Limitar tamanho
            "dcto": documento,
            "creditAmount": credit_amount,
            "debitAmount": debit_amount,
            "saldo": balance
        }
    
    def _parse_brazilian_money(self, money_str: str) -> float:
        """Converter formato brasileiro para float"""
        try:
            # Remove sinal negativo temporariamente
            is_negative = money_str.startswith('-')
            clean_str = money_str.lstrip('-')
            
            # Converte formato brasileiro: 1.234.567,89 -> 1234567.89
            if ',' in clean_str:
                integer_part, decimal_part = clean_str.split(',')
                integer_part = integer_part.replace('.', '')
                result = float(f"{integer_part}.{decimal_part}")
            else:
                result = float(clean_str.replace('.', ''))
            
            return -result if is_negative else result
        except:
            return 0.0
    
    def create_dataframe_and_validate(self, transactions: List[Dict]) -> Tuple[pd.DataFrame, Dict]:
        """Criar DataFrame e validar com Pandas"""
        
        if not transactions:
            return pd.DataFrame(), {"error": "Nenhuma transação encontrada"}
        
        # Criar DataFrame
        df = pd.DataFrame(transactions)
        
        # Garantir colunas numéricas
        df['creditAmount'] = pd.to_numeric(df['creditAmount'], errors='coerce').fillna(0)
        df['debitAmount'] = pd.to_numeric(df['debitAmount'], errors='coerce').fillna(0)
        df['saldo'] = pd.to_numeric(df['saldo'], errors='coerce').fillna(0)
        
        # Converter data para datetime
        df['data_dt'] = pd.to_datetime(df['data'], format='%d/%m/%Y', errors='coerce')
        
        # CORREÇÃO DE DATAS: repetir data anterior quando ausente
        df = df.sort_values('data_dt')  # Ordenar por data
        df['data_corrigida'] = df['data_dt'].ffill()  # Forward fill (updated syntax)
        df['data'] = df['data_corrigida'].dt.strftime('%d/%m/%Y')
        
        # VALIDAÇÃO DE SALDO SEQUENCIAL
        df['saldo_esperado'] = 0.0
        df['erro_saldo'] = 0.0
        df['valido'] = True
        
        for i in range(len(df)):
            if i == 0:
                # Primeira transação - usar saldo como base
                df.loc[df.index[i], 'saldo_esperado'] = df.loc[df.index[i], 'saldo']
            else:
                # Calcular saldo esperado baseado na transação anterior
                prev_idx = df.index[i-1]
                curr_idx = df.index[i]
                
                prev_balance = df.loc[prev_idx, 'saldo']
                credit = df.loc[curr_idx, 'creditAmount']
                debit = df.loc[curr_idx, 'debitAmount']
                
                expected_balance = prev_balance + credit - debit
                actual_balance = df.loc[curr_idx, 'saldo']
                
                df.loc[curr_idx, 'saldo_esperado'] = expected_balance
                df.loc[curr_idx, 'erro_saldo'] = actual_balance - expected_balance
                df.loc[curr_idx, 'valido'] = abs(df.loc[curr_idx, 'erro_saldo']) <= 0.10
        
        # ESTATÍSTICAS DE VALIDAÇÃO
        validation_stats = {
            "total_transactions": int(len(df)),
            "valid_transactions": int(df['valido'].sum()),
            "invalid_transactions": int((~df['valido']).sum()),
            "balance_accuracy": float(df['valido'].mean()),
            "total_credits": float(df['creditAmount'].sum()),
            "total_debits": float(df['debitAmount'].sum()),
            "date_corrections": int(df['data_dt'].isna().sum()),
            "avg_balance_error": float(df['erro_saldo'].abs().mean())
        }
        
        return df, validation_stats
    
    def process_single_file(self, pdf_path: str, output_dir: str = None) -> Dict:
        """Processar um único arquivo com validação completa"""
        
        filename = Path(pdf_path).name
        logger.info(f"🎯 Processando: {filename}")
        
        try:
            # 1. Extrair texto
            text_content = self.extract_text_from_pdf(pdf_path)
            if not text_content:
                return {"error": "Falha na extração de texto"}
            
            # 2. Parsear transações
            raw_transactions = self.parse_transaction_lines(text_content)
            
            # 3. Criar DataFrame e validar
            df, validation_stats = self.create_dataframe_and_validate(raw_transactions)
            
            if df.empty:
                return {"error": "Nenhuma transação extraída"}
            
            # 4. Extrair informações da conta
            account_info = self._extract_account_info(text_content)
            account_info['period'] = filename.replace('.pdf', '')
            
            # Definir saldos inicial e final
            if not df.empty:
                account_info['initialBalance'] = float(df.iloc[0]['saldo']) - float(df.iloc[0]['creditAmount']) + float(df.iloc[0]['debitAmount'])
                account_info['finalBalance'] = float(df.iloc[-1]['saldo'])
            
            # 5. Converter DataFrame para lista de dicts (JSON-friendly)
            # Garantir que todos os valores são tipos nativos do Python
            df_clean = df.copy()
            df_clean['creditAmount'] = df_clean['creditAmount'].astype(float)
            df_clean['debitAmount'] = df_clean['debitAmount'].astype(float)
            df_clean['saldo'] = df_clean['saldo'].astype(float)
            df_clean['valido'] = df_clean['valido'].astype(bool)
            
            # Converter para lista de dicts com tipos Python nativos
            transactions_list = []
            for _, row in df_clean[['data', 'lancamento', 'dcto', 'creditAmount', 'debitAmount', 'saldo', 'valido']].iterrows():
                transactions_list.append({
                    'data': str(row['data']),
                    'lancamento': str(row['lancamento']),
                    'dcto': str(row['dcto']),
                    'creditAmount': float(row['creditAmount']),
                    'debitAmount': float(row['debitAmount']),
                    'saldo': float(row['saldo']),
                    'valido': bool(row['valido'])
                })
            
            # 6. Salvar resultado
            result = {
                "accountInfo": account_info,
                "transactions": transactions_list,
                "validation": validation_stats,
                "quality_metrics": {
                    "extraction_success": True,
                    "balance_accuracy": validation_stats['balance_accuracy'],
                    "total_transactions": len(transactions_list),
                    "data_integrity_score": validation_stats['balance_accuracy']
                }
            }
            
            # Salvar arquivo JSON se diretório especificado
            if output_dir:
                output_path = Path(output_dir)
                output_path.mkdir(exist_ok=True)
                
                output_file = output_path / f"{Path(filename).stem}_validated.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
            
            # 7. Log de qualidade
            logger.info(f"✅ {filename}:")
            logger.info(f"   📊 Transações: {validation_stats['total_transactions']}")
            logger.info(f"   🎯 Precisão: {validation_stats['balance_accuracy']:.1%}")
            logger.info(f"   💰 Créditos: R$ {validation_stats['total_credits']:,.2f}")
            logger.info(f"   💸 Débitos: R$ {validation_stats['total_debits']:,.2f}")
            logger.info(f"   ⚠️ Inválidas: {validation_stats['invalid_transactions']}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Erro processando {filename}: {e}")
            return {"error": str(e)}
    
    def _extract_account_info(self, text: str) -> Dict:
        """Extrair informações da conta"""
        account_info = {
            "bank": "Banco Bradesco S.A.",
            "accountNumber": "N/A",
            "initialBalance": 0.0,
            "finalBalance": 0.0
        }
        
        lines = text.split('\n')
        
        for line in lines:
            # Número da conta (padrão: AGÊNCIA | CONTA)
            if '|' in line and re.search(r'\d{4,5}\s*\|\s*\d{6,8}-\d', line):
                parts = line.split('|')
                if len(parts) >= 2:
                    account_info['accountNumber'] = parts[1].strip()
                    break
        
        return account_info

def main():
    """Função principal - processar um arquivo de teste"""
    
    # Arquivo de teste
    test_pdf = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/movimento_pdf/2021_pdf/Janeiro.pdf"
    output_dir = "./validated_extractions"
    
    extractor = FinalExtractorPandas()
    
    logger.info("🧪 TESTE DO EXTRATOR FINAL (PANDAS)")
    logger.info("=" * 60)
    
    result = extractor.process_single_file(test_pdf, output_dir)
    
    if "error" not in result:
        # Mostrar resumo detalhado
        validation = result['validation']
        
        print(f"\n📊 RESUMO DETALHADO:")
        print(f"   ✅ Sucesso: {result['quality_metrics']['extraction_success']}")
        print(f"   📈 Transações: {validation['total_transactions']}")
        print(f"   🎯 Precisão: {validation['balance_accuracy']:.1%}")
        print(f"   💰 Total Créditos: R$ {validation['total_credits']:,.2f}")
        print(f"   💸 Total Débitos: R$ {validation['total_debits']:,.2f}")
        print(f"   ⚠️ Transações inválidas: {validation['invalid_transactions']}")
        print(f"   📅 Correções de data: {validation['date_corrections']}")
        
        # Mostrar primeiras 5 transações
        print(f"\n📋 PRIMEIRAS 5 TRANSAÇÕES:")
        transactions = result['transactions'][:5]
        
        table_data = []
        for tx in transactions:
            table_data.append([
                tx['data'],
                tx['lancamento'][:30] + '...' if len(tx['lancamento']) > 30 else tx['lancamento'],
                f"R$ {tx['creditAmount']:,.2f}" if tx['creditAmount'] > 0 else "-",
                f"R$ {tx['debitAmount']:,.2f}" if tx['debitAmount'] > 0 else "-",
                f"R$ {tx['saldo']:,.2f}",
                "✅" if tx['valido'] else "❌"
            ])
        
        print(tabulate(table_data, 
                      headers=['Data', 'Lançamento', 'Crédito', 'Débito', 'Saldo', 'Válido'],
                      tablefmt='grid'))
        
    else:
        logger.error(f"❌ Erro no teste: {result['error']}")

if __name__ == "__main__":
    main()