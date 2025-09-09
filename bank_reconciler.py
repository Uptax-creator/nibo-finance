#!/usr/bin/env python3
"""
CONCILIADOR BANCÁRIO - Comparar dados PDF vs Nibo
OBJETIVO: Identificar diferenças entre extrato bancário e dados do Nibo
"""

import pandas as pd
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BankReconciler:
    def __init__(self):
        """Inicializar conciliador bancário"""
        logger.info("✅ Bank Reconciler inicializado")
    
    def load_pdf_data(self, json_file: str) -> pd.DataFrame:
        """Carregar dados extraídos do PDF"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            transactions = data.get('transactions', [])
            df = pd.DataFrame(transactions)
            
            if df.empty:
                logger.warning("⚠️ Nenhuma transação encontrada no PDF")
                return df
            
            # Normalizar dados do PDF
            df['data'] = pd.to_datetime(df['data'], format='%d/%m/%Y', errors='coerce')
            df['valor'] = df['creditAmount'] - df['debitAmount']  # Valor líquido
            df['fonte'] = 'PDF'
            
            # Renomear colunas para padrão comum
            df = df.rename(columns={
                'data': 'date',
                'lancamento': 'description',
                'dcto': 'document',
                'saldo': 'balance',
                'valor': 'amount'
            })
            
            logger.info(f"📄 PDF: {len(df)} transações carregadas")
            return df[['date', 'description', 'document', 'amount', 'balance', 'fonte', 'valido']]
            
        except Exception as e:
            logger.error(f"❌ Erro ao carregar PDF: {e}")
            return pd.DataFrame()
    
    def load_nibo_data(self, json_file: str) -> pd.DataFrame:
        """Carregar dados do Nibo"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            transactions = data.get('transactions', [])
            df = pd.DataFrame(transactions)
            
            if df.empty:
                logger.warning("⚠️ Nenhuma transação encontrada no Nibo")
                return df
            
            # Normalizar dados do Nibo
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df['fonte'] = 'NIBO'
            
            logger.info(f"🏦 NIBO: {len(df)} transações carregadas")
            return df[['date', 'description', 'amount', 'balance', 'fonte']]
            
        except Exception as e:
            logger.error(f"❌ Erro ao carregar Nibo: {e}")
            return pd.DataFrame()
    
    def reconcile_transactions(self, pdf_df: pd.DataFrame, nibo_df: pd.DataFrame) -> Dict:
        """Realizar conciliação entre PDF e Nibo"""
        
        logger.info("🔄 Iniciando conciliação...")
        
        # Filtrar apenas transações válidas do PDF
        pdf_valid = pdf_df[pdf_df['valido'] == True].copy() if 'valido' in pdf_df.columns else pdf_df.copy()
        
        logger.info(f"📊 Dados para conciliação:")
        logger.info(f"   PDF (válidas): {len(pdf_valid)} transações")
        logger.info(f"   NIBO: {len(nibo_df)} transações")
        
        # Análise por data
        pdf_dates = pdf_valid['date'].dt.date.value_counts().sort_index()
        nibo_dates = nibo_df['date'].dt.date.value_counts().sort_index()
        
        # Conciliação por valor e data
        matches = []
        pdf_matched = set()
        nibo_matched = set()
        
        tolerance = 0.01  # Tolerância de R$ 0,01
        
        for pdf_idx, pdf_row in pdf_valid.iterrows():
            pdf_date = pdf_row['date'].date()
            pdf_amount = pdf_row['amount']
            
            # Procurar matches no Nibo na mesma data
            nibo_same_date = nibo_df[nibo_df['date'].dt.date == pdf_date]
            
            for nibo_idx, nibo_row in nibo_same_date.iterrows():
                if nibo_idx in nibo_matched:
                    continue
                    
                nibo_amount = nibo_row['amount']
                
                # Verificar se valores coincidem (com tolerância)
                if abs(pdf_amount - nibo_amount) <= tolerance:
                    matches.append({
                        'pdf_index': pdf_idx,
                        'nibo_index': nibo_idx,
                        'date': pdf_date,
                        'amount': pdf_amount,
                        'pdf_description': pdf_row['description'][:50],
                        'nibo_description': nibo_row['description'][:50],
                        'difference': abs(pdf_amount - nibo_amount),
                        'status': 'MATCH'
                    })
                    
                    pdf_matched.add(pdf_idx)
                    nibo_matched.add(nibo_idx)
                    break
        
        # Identificar transações não conciliadas
        pdf_unmatched = pdf_valid[~pdf_valid.index.isin(pdf_matched)]
        nibo_unmatched = nibo_df[~nibo_df.index.isin(nibo_matched)]
        
        # Resumo da conciliação
        reconciliation_summary = {
            'total_pdf_transactions': len(pdf_valid),
            'total_nibo_transactions': len(nibo_df),
            'matched_transactions': len(matches),
            'pdf_unmatched': len(pdf_unmatched),
            'nibo_unmatched': len(nibo_unmatched),
            'match_rate': len(matches) / max(len(pdf_valid), len(nibo_df)),
            'matches': matches,
            'pdf_unmatched_list': pdf_unmatched.to_dict('records'),
            'nibo_unmatched_list': nibo_unmatched.to_dict('records')
        }
        
        logger.info("📊 RESULTADO DA CONCILIAÇÃO:")
        logger.info(f"   ✅ Transações conciliadas: {len(matches)}")
        logger.info(f"   📄 PDF não conciliadas: {len(pdf_unmatched)}")
        logger.info(f"   🏦 NIBO não conciliadas: {len(nibo_unmatched)}")
        logger.info(f"   📈 Taxa de conciliação: {reconciliation_summary['match_rate']:.1%}")
        
        return reconciliation_summary
    
    def generate_reconciliation_report(self, reconciliation: Dict, output_file: str):
        """Gerar relatório detalhado da conciliação"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        report = {
            "reconciliation_timestamp": timestamp,
            "summary": {
                "total_pdf_transactions": reconciliation['total_pdf_transactions'],
                "total_nibo_transactions": reconciliation['total_nibo_transactions'],
                "matched_transactions": reconciliation['matched_transactions'],
                "pdf_unmatched": reconciliation['pdf_unmatched'],
                "nibo_unmatched": reconciliation['nibo_unmatched'],
                "match_rate": reconciliation['match_rate']
            },
            "detailed_matches": reconciliation['matches'],
            "pdf_unmatched": reconciliation['pdf_unmatched_list'],
            "nibo_unmatched": reconciliation['nibo_unmatched_list']
        }
        
        # Salvar relatório
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"📋 Relatório de conciliação salvo: {output_path}")
        return report
    
    def create_reconciliation_dashboard_data(self, reconciliation: Dict) -> Dict:
        """Preparar dados para dashboard de conciliação"""
        
        matches = reconciliation.get('matches', [])
        pdf_unmatched = reconciliation.get('pdf_unmatched_list', [])
        nibo_unmatched = reconciliation.get('nibo_unmatched_list', [])
        
        # Agrupar por data para gráfico
        daily_stats = {}
        
        for match in matches:
            date_str = str(match['date'])
            if date_str not in daily_stats:
                daily_stats[date_str] = {
                    'date': date_str,
                    'matched': 0,
                    'pdf_only': 0,
                    'nibo_only': 0,
                    'total_amount': 0
                }
            daily_stats[date_str]['matched'] += 1
            daily_stats[date_str]['total_amount'] += match['amount']
        
        dashboard_data = {
            'summary_cards': {
                'total_matches': reconciliation['matched_transactions'],
                'match_rate': f"{reconciliation['match_rate']:.1%}",
                'pdf_exclusive': reconciliation['pdf_unmatched'],
                'nibo_exclusive': reconciliation['nibo_unmatched']
            },
            'daily_breakdown': list(daily_stats.values()),
            'recent_matches': matches[:10],  # Últimos 10 matches
            'pending_review': {
                'pdf_unmatched': pdf_unmatched[:10],
                'nibo_unmatched': nibo_unmatched[:10]
            }
        }
        
        return dashboard_data


def main():
    """Pipeline de conciliação Janeiro 2020"""
    
    logger.info("🚀 PIPELINE DE CONCILIAÇÃO - JANEIRO 2020")
    logger.info("=" * 60)
    
    # Arquivos de entrada
    pdf_file = "./validated_batch_extractions/Janeiro 2020_validated.json"
    nibo_file = "./nibo_data/janeiro_2020_nibo.json"
    
    # Verificar se arquivos existem
    if not Path(pdf_file).exists():
        logger.error(f"❌ Arquivo PDF não encontrado: {pdf_file}")
        logger.info("💡 Execute o batch processor primeiro para gerar dados PDF")
        return
    
    if not Path(nibo_file).exists():
        logger.error(f"❌ Arquivo Nibo não encontrado: {nibo_file}")
        logger.info("💡 Execute o nibo_api_client.py primeiro para baixar dados Nibo")
        return
    
    # Inicializar conciliador
    reconciler = BankReconciler()
    
    try:
        # Carregar dados
        pdf_df = reconciler.load_pdf_data(pdf_file)
        nibo_df = reconciler.load_nibo_data(nibo_file)
        
        if pdf_df.empty or nibo_df.empty:
            logger.error("❌ Dados insuficientes para conciliação")
            return
        
        # Realizar conciliação
        reconciliation_result = reconciler.reconcile_transactions(pdf_df, nibo_df)
        
        # Gerar relatórios
        report_file = "./reconciliation_reports/janeiro_2020_reconciliation.json"
        report = reconciler.generate_reconciliation_report(reconciliation_result, report_file)
        
        # Dados para dashboard
        dashboard_data = reconciler.create_reconciliation_dashboard_data(reconciliation_result)
        
        dashboard_file = "./reconciliation_reports/janeiro_2020_dashboard.json"
        with open(dashboard_file, 'w', encoding='utf-8') as f:
            json.dump(dashboard_data, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"📊 Dashboard data salvo: {dashboard_file}")
        
        logger.info("\n✅ PIPELINE DE CONCILIAÇÃO CONCLUÍDO!")
        logger.info("🎯 Próximos passos: Revisar relatório e implementar frontend")
        
    except Exception as e:
        logger.error(f"❌ Erro no pipeline: {e}")


if __name__ == "__main__":
    main()