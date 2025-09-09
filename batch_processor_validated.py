#!/usr/bin/env python3
"""
PROCESSADOR EM LOTE COM VALIDAÇÃO
OBJETIVO: Processar todos os PDFs individualmente com controles de qualidade
"""

import os
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
from final_extractor_pandas import FinalExtractorPandas
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BatchProcessorValidated:
    def __init__(self, pdf_directory: str, output_directory: str):
        """Inicializar processador em lote"""
        self.pdf_directory = Path(pdf_directory)
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(exist_ok=True)
        self.extractor = FinalExtractorPandas()
        
        logger.info(f"✅ Batch Processor inicializado")
        logger.info(f"   📁 PDFs: {self.pdf_directory}")
        logger.info(f"   📁 Saída: {self.output_directory}")
    
    def find_all_pdfs(self):
        """Encontrar todos os PDFs na estrutura de diretórios"""
        pdfs = list(self.pdf_directory.rglob("*.pdf"))
        logger.info(f"📄 Encontrados {len(pdfs)} arquivos PDF")
        return sorted(pdfs)
    
    def process_all_files(self):
        """Processar todos os arquivos com validação individual"""
        
        pdf_files = self.find_all_pdfs()
        
        if not pdf_files:
            logger.error("❌ Nenhum arquivo PDF encontrado")
            return None
        
        results_summary = []
        successful_extractions = 0
        
        logger.info("🚀 INICIANDO PROCESSAMENTO EM LOTE")
        logger.info("=" * 70)
        
        for i, pdf_path in enumerate(pdf_files, 1):
            logger.info(f"\n📄 PROCESSANDO ARQUIVO {i}/{len(pdf_files)}: {pdf_path.name}")
            
            try:
                # Processar arquivo individual
                result = self.extractor.process_single_file(str(pdf_path), str(self.output_directory))
                
                if result and "error" not in result:
                    # Extrair métricas principais
                    validation = result['validation']
                    quality = result['quality_metrics']
                    
                    file_summary = {
                        "file_name": pdf_path.name,
                        "file_path": str(pdf_path),
                        "transactions_extracted": validation['total_transactions'],
                        "balance_accuracy": validation['balance_accuracy'],
                        "total_credits": validation['total_credits'],
                        "total_debits": validation['total_debits'],
                        "invalid_transactions": validation['invalid_transactions'],
                        "data_integrity_score": quality['data_integrity_score'],
                        "processing_status": "SUCCESS"
                    }
                    
                    successful_extractions += 1
                    
                    # Log do resultado
                    logger.info(f"✅ SUCESSO: {pdf_path.name}")
                    logger.info(f"   📊 Transações: {validation['total_transactions']}")
                    logger.info(f"   🎯 Precisão: {validation['balance_accuracy']:.1%}")
                    logger.info(f"   💰 Créditos: R$ {validation['total_credits']:,.2f}")
                    logger.info(f"   💸 Débitos: R$ {validation['total_debits']:,.2f}")
                    
                else:
                    # Erro no processamento
                    error_msg = result.get('error', 'Erro desconhecido') if result else 'Falha na extração'
                    
                    file_summary = {
                        "file_name": pdf_path.name,
                        "file_path": str(pdf_path),
                        "processing_status": "ERROR",
                        "error_message": error_msg
                    }
                    
                    logger.error(f"❌ ERRO: {pdf_path.name} - {error_msg}")
                
                results_summary.append(file_summary)
                
            except Exception as e:
                logger.error(f"❌ EXCEÇÃO: {pdf_path.name} - {str(e)}")
                results_summary.append({
                    "file_name": pdf_path.name,
                    "file_path": str(pdf_path),
                    "processing_status": "EXCEPTION",
                    "error_message": str(e)
                })
        
        # Gerar relatório final
        self.generate_batch_report(results_summary, successful_extractions, len(pdf_files))
        
        return results_summary
    
    def generate_batch_report(self, results_summary: list, successful: int, total: int):
        """Gerar relatório consolidado do processamento em lote"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_directory / f"batch_processing_report_{timestamp}.json"
        
        # Calcular estatísticas gerais
        successful_results = [r for r in results_summary if r['processing_status'] == 'SUCCESS']
        
        if successful_results:
            total_transactions = sum(r['transactions_extracted'] for r in successful_results)
            avg_accuracy = sum(r['balance_accuracy'] for r in successful_results) / len(successful_results)
            total_credits = sum(r['total_credits'] for r in successful_results)
            total_debits = sum(r['total_debits'] for r in successful_results)
        else:
            total_transactions = avg_accuracy = total_credits = total_debits = 0
        
        # Relatório consolidado
        batch_report = {
            "processing_timestamp": timestamp,
            "summary": {
                "total_files_processed": total,
                "successful_extractions": successful,
                "failed_extractions": total - successful,
                "success_rate": successful / total if total > 0 else 0,
                "total_transactions_extracted": total_transactions,
                "average_balance_accuracy": avg_accuracy,
                "total_credits_processed": total_credits,
                "total_debits_processed": total_debits
            },
            "file_details": results_summary
        }
        
        # Salvar relatório
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(batch_report, f, indent=2, ensure_ascii=False)
        
        # Log do resultado final
        logger.info("\n" + "=" * 70)
        logger.info("📊 RELATÓRIO FINAL DO PROCESSAMENTO EM LOTE")
        logger.info("=" * 70)
        logger.info(f"📄 Arquivos processados: {total}")
        logger.info(f"✅ Sucessos: {successful}")
        logger.info(f"❌ Falhas: {total - successful}")
        logger.info(f"📈 Taxa de sucesso: {successful / total:.1%}")
        logger.info(f"📊 Total de transações: {total_transactions:,}")
        logger.info(f"🎯 Precisão média: {avg_accuracy:.1%}")
        logger.info(f"💰 Total créditos: R$ {total_credits:,.2f}")
        logger.info(f"💸 Total débitos: R$ {total_debits:,.2f}")
        logger.info(f"📋 Relatório salvo: {report_file}")
        logger.info("=" * 70)
        
        return batch_report


def main():
    """Função principal - processar todos os PDFs"""
    
    # Diretórios
    pdf_base_dir = "/Users/kleber.ribeiro/Library/CloudStorage/OneDrive-UPTAXSolucoestributarias/uptaxdev/N8N/zprojects/nibo_finance/movimento_pdf"
    output_dir = "./validated_batch_extractions"
    
    # Verificar se diretório existe
    if not Path(pdf_base_dir).exists():
        logger.error(f"❌ Diretório não encontrado: {pdf_base_dir}")
        return
    
    # Inicializar processador
    processor = BatchProcessorValidated(pdf_base_dir, output_dir)
    
    # Processar todos os arquivos
    results = processor.process_all_files()
    
    if results:
        logger.info("🎉 PROCESSAMENTO EM LOTE CONCLUÍDO COM SUCESSO!")
    else:
        logger.error("❌ FALHA NO PROCESSAMENTO EM LOTE")


if __name__ == "__main__":
    main()