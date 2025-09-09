#!/usr/bin/env python3
"""
CONCILIADOR BANCÁRIO APRIMORADO - Regras de conciliação otimizadas
OBJETIVO: Conciliação precisa usando data/valor com validação de saldo
"""

import pandas as pd
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging
from collections import defaultdict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedBankReconciler:
    def __init__(self):
        """Inicializar conciliador bancário aprimorado"""
        self.tolerance = 0.01  # Tolerância para diferenças monetárias
        logger.info("✅ Enhanced Bank Reconciler inicializado")
    
    def load_pdf_data(self, json_file: str) -> pd.DataFrame:
        """Carregar e normalizar dados extraídos do PDF"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            transactions = data.get('transactions', [])
            df = pd.DataFrame(transactions)
            
            if df.empty:
                logger.warning("⚠️ Nenhuma transação encontrada no PDF")
                return df
            
            # Normalizar dados do PDF
            df['date'] = pd.to_datetime(df['data'], format='%d/%m/%Y', errors='coerce')
            df['date'] = df['date'].dt.normalize()  # Remove hora, mantém apenas data
            
            # Calcular valor líquido (positivo para crédito, negativo para débito)
            df['amount'] = df['creditAmount'] - df['debitAmount']
            
            # Normalizar outras colunas
            df = df.rename(columns={
                'lancamento': 'description',
                'dcto': 'document',
                'saldo': 'balance'
            })
            
            df['source'] = 'PDF'
            
            # Filtrar apenas transações válidas com data e valor
            valid_df = df[(df['date'].notna()) & (df['valido'] == True) & (df['amount'] != 0)].copy()
            
            logger.info(f"📄 PDF: {len(valid_df)} transações válidas de {len(df)} total")
            return valid_df[['date', 'description', 'document', 'amount', 'balance', 'source']]
            
        except Exception as e:
            logger.error(f"❌ Erro carregando PDF: {e}")
            return pd.DataFrame()
    
    def load_nibo_data(self, json_file: str) -> pd.DataFrame:
        """Carregar e normalizar dados do Nibo"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Detectar formato dos dados
            if isinstance(data, list):
                # Formato: lista direta de transações
                transactions = data
                logger.info("🔍 Formato detectado: Lista direta")
            elif isinstance(data, dict):
                # Formato: objeto com transações
                if 'transactions' in data:
                    transactions = data['transactions']
                elif 'items' in data:
                    transactions = data['items']
                else:
                    # Assumir que é uma transação única
                    transactions = [data]
                logger.info("🔍 Formato detectado: Objeto com transações")
            else:
                logger.error("❌ Formato de dados não reconhecido")
                return pd.DataFrame()
            
            df = pd.DataFrame(transactions)
            
            if df.empty:
                logger.warning("⚠️ Nenhuma transação encontrada no Nibo")
                return df
            
            # Normalizar dados do Nibo
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df['date'] = df['date'].dt.normalize()  # Remove hora, mantém apenas data
            
            # Garantir que amount é numérico
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
            
            # Garantir que balance existe (opcional)
            if 'balance' not in df.columns:
                df['balance'] = 0
            else:
                df['balance'] = pd.to_numeric(df['balance'], errors='coerce').fillna(0)
            
            # Garantir que description existe
            if 'description' not in df.columns:
                df['description'] = 'Transação Nibo'
            else:
                df['description'] = df['description'].fillna('')
            
            df['source'] = 'NIBO'
            
            # Filtrar apenas transações válidas
            valid_df = df[(df['date'].notna()) & (df['amount'].notna()) & (df['amount'] != 0)].copy()
            
            logger.info(f"🏦 NIBO: {len(valid_df)} transações válidas de {len(df)} total")
            return valid_df[['date', 'description', 'amount', 'balance', 'source']]
            
        except Exception as e:
            logger.error(f"❌ Erro carregando Nibo: {e}")
            return pd.DataFrame()
    
    def enhanced_reconcile_transactions(self, pdf_df: pd.DataFrame, nibo_df: pd.DataFrame) -> Dict:
        """
        Conciliação aprimorada usando regras otimizadas:
        1. Matching por data + valor exato
        2. Se múltiplas transações mesmo dia/valor, usar descrição
        3. Validação de saldo quando possível
        """
        logger.info("🔄 Iniciando conciliação aprimorada...")
        
        if pdf_df.empty or nibo_df.empty:
            return {'matches': [], 'pdf_unmatched': [], 'nibo_unmatched': [], 'divergences': []}
        
        # Criar cópias para evitar modificar originais
        pdf_work = pdf_df.copy().reset_index(drop=True)
        nibo_work = nibo_df.copy().reset_index(drop=True)
        
        # Adicionar flags de matching
        pdf_work['matched'] = False
        nibo_work['matched'] = False
        
        matches = []
        divergences = []
        
        logger.info(f"📊 Dados para conciliação:")
        logger.info(f"   PDF: {len(pdf_work)} transações")
        logger.info(f"   NIBO: {len(nibo_work)} transações")
        
        # FASE 1: Matching exato por data + valor
        for pdf_idx, pdf_row in pdf_work.iterrows():
            if pdf_work.loc[pdf_idx, 'matched']:
                continue
                
            pdf_date = pdf_row['date']
            pdf_amount = pdf_row['amount']
            
            # Buscar correspondências no Nibo
            nibo_candidates = nibo_work[
                (nibo_work['date'] == pdf_date) & 
                (abs(nibo_work['amount'] - pdf_amount) <= self.tolerance) &
                (nibo_work['matched'] == False)
            ]
            
            if len(nibo_candidates) == 1:
                # Match único - ideal
                nibo_idx = nibo_candidates.index[0]
                match = self._create_match(pdf_row, nibo_work.loc[nibo_idx], pdf_idx, nibo_idx, 'EXACT')
                matches.append(match)
                
                # Marcar como matched
                pdf_work.loc[pdf_idx, 'matched'] = True
                nibo_work.loc[nibo_idx, 'matched'] = True
                
            elif len(nibo_candidates) > 1:
                # Múltiplas correspondências - usar descrição
                best_match = self._find_best_description_match(
                    pdf_row, nibo_candidates, pdf_idx
                )
                
                if best_match:
                    nibo_idx = best_match['nibo_index']
                    match = self._create_match(pdf_row, nibo_work.loc[nibo_idx], pdf_idx, nibo_idx, 'DESCRIPTION')
                    matches.append(match)
                    
                    # Marcar como matched
                    pdf_work.loc[pdf_idx, 'matched'] = True
                    nibo_work.loc[nibo_idx, 'matched'] = True
        
        # FASE 2: Análise de divergências
        divergences = self._analyze_divergences(pdf_work, nibo_work)
        
        # FASE 3: Validação de saldo
        balance_validation = self._validate_balance_consistency(pdf_work, nibo_work, matches)
        
        # Coletar não conciliados
        pdf_unmatched = pdf_work[pdf_work['matched'] == False].to_dict('records')
        nibo_unmatched = nibo_work[nibo_work['matched'] == False].to_dict('records')
        
        result = {
            'matches': matches,
            'pdf_unmatched': pdf_unmatched,
            'nibo_unmatched': nibo_unmatched,
            'divergences': divergences,
            'balance_validation': balance_validation,
            'summary': {
                'total_pdf': len(pdf_work),
                'total_nibo': len(nibo_work),
                'matched': len(matches),
                'pdf_unmatched': len(pdf_unmatched),
                'nibo_unmatched': len(nibo_unmatched),
                'match_rate_pdf': (len(matches) / len(pdf_work)) * 100 if len(pdf_work) > 0 else 0,
                'match_rate_nibo': (len(matches) / len(nibo_work)) * 100 if len(nibo_work) > 0 else 0
            }
        }
        
        logger.info(f"📊 CONCILIAÇÃO CONCLUÍDA:")
        logger.info(f"   ✅ Transações conciliadas: {len(matches)}")
        logger.info(f"   📄 PDF não conciliadas: {len(pdf_unmatched)}")
        logger.info(f"   🏦 NIBO não conciliadas: {len(nibo_unmatched)}")
        logger.info(f"   📈 Taxa conciliação PDF: {result['summary']['match_rate_pdf']:.1f}%")
        logger.info(f"   📈 Taxa conciliação NIBO: {result['summary']['match_rate_nibo']:.1f}%")
        
        return result
    
    def _create_match(self, pdf_row: pd.Series, nibo_row: pd.Series, pdf_idx: int, nibo_idx: int, match_type: str) -> Dict:
        """Criar objeto de match"""
        return {
            'pdf_index': int(pdf_idx),
            'nibo_index': int(nibo_idx),
            'date': pdf_row['date'].strftime('%Y-%m-%d'),
            'amount': float(pdf_row['amount']),
            'pdf_description': str(pdf_row['description']),
            'nibo_description': str(nibo_row['description']),
            'pdf_balance': float(pdf_row.get('balance', 0)),
            'nibo_balance': float(nibo_row.get('balance', 0)),
            'difference': float(abs(pdf_row['amount'] - nibo_row['amount'])),
            'match_type': match_type,
            'status': 'MATCHED'
        }
    
    def _find_best_description_match(self, pdf_row: pd.Series, nibo_candidates: pd.DataFrame, pdf_idx: int) -> Optional[Dict]:
        """Encontrar melhor match usando descrição quando há múltiplos candidatos"""
        pdf_desc = str(pdf_row['description']).lower()
        best_score = 0
        best_match = None
        
        for nibo_idx, nibo_row in nibo_candidates.iterrows():
            nibo_desc = str(nibo_row['description']).lower()
            
            # Calcular similaridade simples
            score = self._calculate_description_similarity(pdf_desc, nibo_desc)
            
            if score > best_score:
                best_score = score
                best_match = {
                    'nibo_index': nibo_idx,
                    'score': score
                }
        
        # Retornar apenas se score for significativo (>0.3)
        return best_match if best_match and best_match['score'] > 0.3 else None
    
    def _calculate_description_similarity(self, desc1: str, desc2: str) -> float:
        """Calcular similaridade entre descrições"""
        if not desc1 or not desc2:
            return 0.0
        
        # Dividir em palavras
        words1 = set(desc1.split())
        words2 = set(desc2.split())
        
        # Interseção / União (Jaccard)
        if not words1 and not words2:
            return 1.0
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union
    
    def _analyze_divergences(self, pdf_df: pd.DataFrame, nibo_df: pd.DataFrame) -> List[Dict]:
        """Analisar divergências por data"""
        divergences = []
        
        # Agrupar por data
        pdf_by_date = pdf_df.groupby(pdf_df['date'].dt.date).agg({
            'amount': 'sum',
            'description': 'count'
        }).rename(columns={'description': 'count'})
        
        nibo_by_date = nibo_df.groupby(nibo_df['date'].dt.date).agg({
            'amount': 'sum',
            'description': 'count'
        }).rename(columns={'description': 'count'})
        
        # Comparar por data
        all_dates = set(pdf_by_date.index) | set(nibo_by_date.index)
        
        for date in all_dates:
            pdf_amount = pdf_by_date.loc[date, 'amount'] if date in pdf_by_date.index else 0
            nibo_amount = nibo_by_date.loc[date, 'amount'] if date in nibo_by_date.index else 0
            
            pdf_count = pdf_by_date.loc[date, 'count'] if date in pdf_by_date.index else 0
            nibo_count = nibo_by_date.loc[date, 'count'] if date in nibo_by_date.index else 0
            
            if abs(pdf_amount - nibo_amount) > self.tolerance or pdf_count != nibo_count:
                divergences.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'pdf_amount': float(pdf_amount),
                    'nibo_amount': float(nibo_amount),
                    'pdf_count': int(pdf_count),
                    'nibo_count': int(nibo_count),
                    'amount_difference': float(pdf_amount - nibo_amount),
                    'count_difference': int(pdf_count - nibo_count),
                    'type': 'AMOUNT_DIVERGENCE' if abs(pdf_amount - nibo_amount) > self.tolerance else 'COUNT_DIVERGENCE'
                })
        
        return divergences
    
    def _validate_balance_consistency(self, pdf_df: pd.DataFrame, nibo_df: pd.DataFrame, matches: List[Dict]) -> Dict:
        """Validar consistência de saldo"""
        validation = {
            'pdf_balance_consistent': True,
            'nibo_balance_consistent': True,
            'cross_validation': True,
            'issues': []
        }
        
        # Validar PDF (saldo inicial + transações = saldo final)
        if 'balance' in pdf_df.columns and not pdf_df['balance'].isna().all():
            pdf_sorted = pdf_df.sort_values('date')
            for i in range(1, len(pdf_sorted)):
                prev_balance = pdf_sorted.iloc[i-1]['balance']
                curr_transaction = pdf_sorted.iloc[i]['amount']
                curr_balance = pdf_sorted.iloc[i]['balance']
                
                expected_balance = prev_balance + curr_transaction
                
                if abs(expected_balance - curr_balance) > self.tolerance:
                    validation['pdf_balance_consistent'] = False
                    validation['issues'].append({
                        'type': 'PDF_BALANCE_INCONSISTENCY',
                        'date': pdf_sorted.iloc[i]['date'].strftime('%Y-%m-%d'),
                        'expected': float(expected_balance),
                        'actual': float(curr_balance),
                        'difference': float(abs(expected_balance - curr_balance))
                    })
        
        return validation
    
    def generate_enhanced_report(self, reconciliation_result: Dict, output_file: str) -> Dict:
        """Gerar relatório detalhado de conciliação"""
        try:
            timestamp = datetime.now().isoformat()
            
            # Relatório completo
            report = {
                'timestamp': timestamp,
                'reconciliation_summary': reconciliation_result['summary'],
                'matches': reconciliation_result['matches'],
                'divergences': reconciliation_result['divergences'],
                'balance_validation': reconciliation_result['balance_validation'],
                'unmatched_analysis': {
                    'pdf_unmatched': reconciliation_result['pdf_unmatched'],
                    'nibo_unmatched': reconciliation_result['nibo_unmatched']
                },
                'recommendations': self._generate_recommendations(reconciliation_result)
            }
            
            # Salvar relatório
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"📄 Relatório detalhado salvo: {output_path}")
            
            # Dashboard data
            dashboard_data = self._create_dashboard_data(reconciliation_result)
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"❌ Erro gerando relatório: {e}")
            return {}
    
    def _generate_recommendations(self, result: Dict) -> List[str]:
        """Gerar recomendações baseadas nos resultados"""
        recommendations = []
        
        match_rate = result['summary']['match_rate_pdf']
        
        if match_rate < 50:
            recommendations.append("Taxa de conciliação baixa - verificar qualidade dos dados de origem")
        
        if len(result['divergences']) > 0:
            recommendations.append(f"Encontradas {len(result['divergences'])} divergências por data - revisar lançamentos")
        
        if not result['balance_validation']['pdf_balance_consistent']:
            recommendations.append("Inconsistências no saldo PDF - verificar sequência de transações")
        
        if result['summary']['pdf_unmatched'] > result['summary']['nibo_unmatched']:
            recommendations.append("Mais transações no PDF que no Nibo - verificar importação Nibo")
        elif result['summary']['nibo_unmatched'] > result['summary']['pdf_unmatched']:
            recommendations.append("Mais transações no Nibo que no PDF - verificar extração PDF")
        
        return recommendations
    
    def _create_dashboard_data(self, result: Dict) -> Dict:
        """Criar dados para dashboard"""
        return {
            'summary_cards': {
                'total_matches': result['summary']['matched'],
                'match_rate_pdf': f"{result['summary']['match_rate_pdf']:.1f}%",
                'match_rate_nibo': f"{result['summary']['match_rate_nibo']:.1f}%",
                'pdf_exclusive': result['summary']['pdf_unmatched'],
                'nibo_exclusive': result['summary']['nibo_unmatched'],
                'divergences_count': len(result['divergences'])
            },
            'recent_matches': result['matches'][-10:] if result['matches'] else [],
            'divergences': result['divergences'],
            'balance_validation': result['balance_validation'],
            'recommendations': self._generate_recommendations(result)
        }


def main():
    """Teste da conciliação aprimorada"""
    logger.info("🚀 TESTE CONCILIAÇÃO APRIMORADA")
    logger.info("=" * 50)
    
    reconciler = EnhancedBankReconciler()
    
    # Arquivos de teste
    pdf_file = 'validated_batch_extractions/Janeiro 2020_validated.json'
    nibo_file = 'nibo_data/janeiro_2020_nibo_bradesco.json'
    
    # Carregar dados
    pdf_df = reconciler.load_pdf_data(pdf_file)
    nibo_df = reconciler.load_nibo_data(nibo_file)
    
    if not pdf_df.empty and not nibo_df.empty:
        # Executar conciliação aprimorada
        result = reconciler.enhanced_reconcile_transactions(pdf_df, nibo_df)
        
        # Gerar relatório
        dashboard_data = reconciler.generate_enhanced_report(
            result, 
            'reconciliation_reports/janeiro_2020_enhanced_reconciliation.json'
        )
        
        logger.info("✅ Conciliação aprimorada concluída!")
        logger.info(f"📊 Dashboard data gerado com {len(dashboard_data)} seções")
        
    else:
        logger.error("❌ Dados insuficientes para teste")


if __name__ == "__main__":
    main()