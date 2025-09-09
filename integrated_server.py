#!/usr/bin/env python3
"""
SERVIDOR INTEGRADO - Backend para interface de conciliação
OBJETIVO: Servir frontend e gerenciar operações Python + N8N
"""

from flask import Flask, request, jsonify, send_file, render_template_string
from werkzeug.utils import secure_filename
import os
import json
import requests
from pathlib import Path
from datetime import datetime
import logging
import threading

# Importar nossos módulos
from final_extractor_pandas import FinalExtractorPandas
from bank_reconciler import BankReconciler
from enhanced_bank_reconciler import EnhancedBankReconciler
from batch_processor_validated import BatchProcessorValidated

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Configurações
UPLOAD_FOLDER = './uploads'
OUTPUT_FOLDER = './processed_extractions'
NIBO_DATA_FOLDER = './nibo_data'
RECONCILIATION_FOLDER = './reconciliation_reports'

# Criar diretórios necessários
for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER, NIBO_DATA_FOLDER, RECONCILIATION_FOLDER]:
    Path(folder).mkdir(exist_ok=True)

# Configuração N8N
N8N_WEBHOOK_URL = "https://primary-production-56785.up.railway.app/webhook/component2/pdf-analyzer-v3"
N8N_NIBO_WORKFLOW_URL = "https://primary-production-56785.up.railway.app/webhook/component3-credencial/nibo"

class IntegratedPipelineManager:
    def __init__(self):
        """Inicializar gerenciador do pipeline integrado"""
        self.extractor = FinalExtractorPandas()
        self.reconciler = BankReconciler()
        self.enhanced_reconciler = EnhancedBankReconciler()
        self.files_status = {}
        self.load_files_status()
        
        logger.info("✅ Pipeline Manager inicializado")
    
    def load_files_status(self):
        """Carregar status dos arquivos processados"""
        status_file = Path(OUTPUT_FOLDER) / 'files_status.json'
        if status_file.exists():
            with open(status_file, 'r') as f:
                self.files_status = json.load(f)
        else:
            self.files_status = {}
    
    def save_files_status(self):
        """Salvar status dos arquivos"""
        status_file = Path(OUTPUT_FOLDER) / 'files_status.json'
        with open(status_file, 'w') as f:
            json.dump(self.files_status, f, indent=2, default=str)
    
    def process_pdf_file(self, file_path: str, filename: str):
        """Processar arquivo PDF individual"""
        try:
            logger.info(f"🔄 Processando: {filename}")
            
            # Atualizar status para processando
            self.files_status[filename] = {
                'status': 'processing',
                'timestamp': datetime.now().isoformat(),
                'transactions': 0,
                'accuracy': 0,
                'error': None
            }
            self.save_files_status()
            
            # Processar com extrator
            result = self.extractor.process_single_file(file_path, OUTPUT_FOLDER)
            
            if result and "error" not in result:
                validation = result['validation']
                
                # Atualizar status para concluído
                self.files_status[filename] = {
                    'status': 'completed',
                    'timestamp': datetime.now().isoformat(),
                    'transactions': validation['total_transactions'],
                    'accuracy': validation['balance_accuracy'],
                    'credits': validation['total_credits'],
                    'debits': validation['total_debits'],
                    'json_file': f"{Path(filename).stem}_validated.json",
                    'error': None
                }
                
                logger.info(f"✅ Processado: {filename} - {validation['total_transactions']} transações")
                
            else:
                # Erro no processamento
                error_msg = result.get('error', 'Erro desconhecido') if result else 'Falha na extração'
                self.files_status[filename] = {
                    'status': 'error',
                    'timestamp': datetime.now().isoformat(),
                    'error': error_msg
                }
                logger.error(f"❌ Erro: {filename} - {error_msg}")
            
            self.save_files_status()
            return self.files_status[filename]
            
        except Exception as e:
            logger.error(f"❌ Exceção processando {filename}: {e}")
            self.files_status[filename] = {
                'status': 'error',
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }
            self.save_files_status()
            return self.files_status[filename]
    
    def get_nibo_data_via_n8n(self, year: int, month: int):
        """Buscar dados do Nibo via N8N workflow"""
        try:
            payload = {
                'year': year,
                'month': month,
                'action': 'get_transactions'
            }
            
            logger.info(f"🔄 Buscando dados Nibo via N8N: {year}-{month:02d}")
            
            response = requests.post(N8N_NIBO_WORKFLOW_URL, 
                                   json=payload, 
                                   timeout=60)
            response.raise_for_status()
            
            nibo_data = response.json()
            
            # Salvar dados do Nibo
            output_file = Path(NIBO_DATA_FOLDER) / f"{year}_{month:02d}_nibo.json"
            with open(output_file, 'w') as f:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'period': f"{year}-{month:02d}",
                    'transactions': nibo_data
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Dados Nibo salvos: {output_file}")
            return nibo_data
            
        except Exception as e:
            logger.error(f"❌ Erro buscando dados Nibo: {e}")
            return None
    
    def perform_reconciliation(self, year: int, month: int):
        """Executar conciliação para período específico"""
        try:
            # Arquivos necessários
            pdf_file = None
            for filename, status in self.files_status.items():
                if status.get('status') == 'completed':
                    # Verificar se é do período correto
                    period_match = f"{year}" in filename or f"{month:02d}" in filename
                    if period_match:
                        pdf_file = Path(OUTPUT_FOLDER) / status['json_file']
                        break
            
            nibo_file = Path(NIBO_DATA_FOLDER) / f"{year}_{month:02d}_nibo.json"
            
            if not pdf_file or not pdf_file.exists():
                return {'error': f'Dados PDF não encontrados para {year}-{month:02d}'}
            
            if not nibo_file.exists():
                # Tentar buscar dados do Nibo via N8N
                self.get_nibo_data_via_n8n(year, month)
                
                if not nibo_file.exists():
                    return {'error': f'Dados Nibo não encontrados para {year}-{month:02d}'}
            
            logger.info(f"🔄 Iniciando conciliação: {year}-{month:02d}")
            
            # Carregar dados
            pdf_df = self.reconciler.load_pdf_data(str(pdf_file))
            nibo_df = self.reconciler.load_nibo_data(str(nibo_file))
            
            if pdf_df.empty or nibo_df.empty:
                return {'error': 'Dados insuficientes para conciliação'}
            
            # Executar conciliação
            reconciliation_result = self.reconciler.reconcile_transactions(pdf_df, nibo_df)
            
            # Gerar relatório
            report_file = Path(RECONCILIATION_FOLDER) / f"{year}_{month:02d}_reconciliation.json"
            report = self.reconciler.generate_reconciliation_report(reconciliation_result, str(report_file))
            
            # Dados para dashboard
            dashboard_data = self.reconciler.create_reconciliation_dashboard_data(reconciliation_result)
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"❌ Erro na conciliação: {e}")
            return {'error': str(e)}

# Instanciar gerenciador global
pipeline_manager = IntegratedPipelineManager()

# Routes
@app.route('/')
def index():
    """Servir dashboard principal"""
    with open('./frontend/reconciliation_dashboard.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/api/files/status')
def get_files_status():
    """API: Obter status dos arquivos"""
    return jsonify(pipeline_manager.files_status)

@app.route('/api/files/upload', methods=['POST'])
def upload_files():
    """API: Upload de arquivos PDF"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'Nenhum arquivo enviado'}), 400
        
        files = request.files.getlist('files')
        results = []
        
        for file in files:
            if file.filename == '' or not file.filename.endswith('.pdf'):
                continue
                
            filename = secure_filename(file.filename)
            file_path = Path(UPLOAD_FOLDER) / filename
            
            # Salvar arquivo
            file.save(str(file_path))
            
            # Processar em background
            def process_async():
                pipeline_manager.process_pdf_file(str(file_path), filename)
            
            threading.Thread(target=process_async, daemon=True).start()
            
            results.append({
                'filename': filename,
                'status': 'uploaded',
                'message': 'Arquivo enviado, processamento iniciado'
            })
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        logger.error(f"❌ Erro no upload: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/files/reprocess/<filename>', methods=['POST'])
def reprocess_file(filename):
    """API: Reprocessar arquivo"""
    try:
        file_path = Path(UPLOAD_FOLDER) / filename
        
        if not file_path.exists():
            return jsonify({'error': 'Arquivo não encontrado'}), 404
        
        # Reprocessar em background
        def reprocess_async():
            pipeline_manager.process_pdf_file(str(file_path), filename)
        
        threading.Thread(target=reprocess_async, daemon=True).start()
        
        return jsonify({
            'success': True,
            'message': 'Reprocessamento iniciado'
        })
        
    except Exception as e:
        logger.error(f"❌ Erro no reprocessamento: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/files/delete/<filename>', methods=['DELETE'])
def delete_file(filename):
    """API: Excluir arquivo"""
    try:
        # Remover arquivo físico
        file_path = Path(UPLOAD_FOLDER) / filename
        if file_path.exists():
            file_path.unlink()
        
        # Remover JSON processado
        if filename in pipeline_manager.files_status:
            json_file = pipeline_manager.files_status[filename].get('json_file')
            if json_file:
                json_path = Path(OUTPUT_FOLDER) / json_file
                if json_path.exists():
                    json_path.unlink()
            
            # Remover do status
            del pipeline_manager.files_status[filename]
            pipeline_manager.save_files_status()
        
        return jsonify({
            'success': True,
            'message': 'Arquivo excluído'
        })
        
    except Exception as e:
        logger.error(f"❌ Erro na exclusão: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/reconciliation/start', methods=['POST'])
def start_reconciliation():
    """API: Iniciar conciliação"""
    try:
        data = request.json
        year = int(data.get('year', 2020))
        month = int(data.get('month', 1))
        
        # Executar conciliação em background
        def reconcile_async():
            result = pipeline_manager.perform_reconciliation(year, month)
            # Armazenar resultado para consulta posterior
            reconciliation_file = Path(RECONCILIATION_FOLDER) / f"{year}_{month:02d}_dashboard.json"
            with open(reconciliation_file, 'w') as f:
                json.dump(result, f, indent=2, default=str)
        
        threading.Thread(target=reconcile_async, daemon=True).start()
        
        return jsonify({
            'success': True,
            'message': 'Conciliação iniciada',
            'period': f"{year}-{month:02d}"
        })
        
    except Exception as e:
        logger.error(f"❌ Erro iniciando conciliação: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/reconciliation/result/<int:year>/<int:month>')
def get_reconciliation_result(year, month):
    """API: Obter resultado da conciliação"""
    try:
        result_file = Path(RECONCILIATION_FOLDER) / f"{year}_{month:02d}_dashboard.json"
        
        if result_file.exists():
            with open(result_file, 'r') as f:
                return jsonify(json.load(f))
        else:
            return jsonify({'error': 'Resultado não encontrado'}), 404
            
    except Exception as e:
        logger.error(f"❌ Erro obtendo resultado: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/n8n/trigger-nibo', methods=['POST'])
def trigger_nibo_workflow():
    """API: Triggerar workflow N8N para buscar dados Nibo"""
    try:
        data = request.json
        year = int(data.get('year', 2020))
        month = int(data.get('month', 1))
        
        # Buscar dados via N8N
        def fetch_nibo_async():
            pipeline_manager.get_nibo_data_via_n8n(year, month)
        
        threading.Thread(target=fetch_nibo_async, daemon=True).start()
        
        return jsonify({
            'success': True,
            'message': f'Workflow N8N iniciado para {year}-{month:02d}'
        })
        
    except Exception as e:
        logger.error(f"❌ Erro triggering N8N: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    """API: Obter estatísticas gerais"""
    try:
        completed_files = [f for f in pipeline_manager.files_status.values() if f.get('status') == 'completed']
        total_transactions = sum(f.get('transactions', 0) for f in completed_files)
        
        stats = {
            'total_files': len(pipeline_manager.files_status),
            'processed_files': len(completed_files),
            'pending_files': len([f for f in pipeline_manager.files_status.values() if f.get('status') in ['processing', 'pending']]),
            'total_transactions': total_transactions,
            'average_accuracy': sum(f.get('accuracy', 0) for f in completed_files) / max(len(completed_files), 1)
        }
        
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"❌ Erro obtendo stats: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/reconciliation/enhanced', methods=['POST'])
def enhanced_reconciliation():
    """API: Conciliação aprimorada com regras pandas"""
    try:
        data = request.json
        year = int(data.get('year', 2020))
        month = int(data.get('month', 1))
        account_filter = data.get('account_filter')
        
        logger.info(f"🔄 Conciliação aprimorada: {year}-{month:02d}")
        if account_filter:
            logger.info(f"🏦 Filtro conta: {account_filter}")
        
        # Arquivos necessários
        pdf_file = None
        for filename, status in pipeline_manager.files_status.items():
            if status.get('status') == 'completed':
                period_match = f"{year}" in filename or f"{month:02d}" in filename
                if period_match:
                    pdf_file = Path(OUTPUT_FOLDER) / status['json_file']
                    break
        
        if not pdf_file or not pdf_file.exists():
            # Buscar em validated_batch_extractions
            batch_files = list(Path('./validated_batch_extractions').glob(f"*{year}*validated.json"))
            if batch_files:
                pdf_file = batch_files[0]
        
        # Buscar dados Nibo
        if account_filter and account_filter != 'all':
            nibo_file = Path(NIBO_DATA_FOLDER) / f"{year}_{month:02d}_nibo_{account_filter}.json"
        else:
            nibo_file = Path(NIBO_DATA_FOLDER) / f"{year}_{month:02d}_nibo.json"
        
        if not nibo_file.exists():
            pipeline_manager.get_nibo_data_via_n8n(year, month)
            if not nibo_file.exists():
                # Tentar arquivo padrão
                nibo_file = Path(NIBO_DATA_FOLDER) / f"{year}_{month:02d}_nibo.json"
        
        if not pdf_file or not nibo_file.exists():
            return jsonify({'error': f'Dados necessários não encontrados para {year}-{month:02d}'}), 404
        
        logger.info(f"📄 PDF: {pdf_file}")
        logger.info(f"🏦 Nibo: {nibo_file}")
        
        # Carregar dados
        pdf_df = pipeline_manager.enhanced_reconciler.load_pdf_data(str(pdf_file))
        nibo_df = pipeline_manager.enhanced_reconciler.load_nibo_data(str(nibo_file))
        
        if pdf_df.empty or nibo_df.empty:
            return jsonify({'error': 'Dados insuficientes para conciliação'}), 400
        
        # Executar conciliação aprimorada
        result = pipeline_manager.enhanced_reconciler.enhanced_reconcile_transactions(pdf_df, nibo_df)
        
        # Gerar relatório aprimorado
        report_file = Path(RECONCILIATION_FOLDER) / f"{year}_{month:02d}_enhanced_reconciliation.json"
        dashboard_data = pipeline_manager.enhanced_reconciler.generate_enhanced_report(result, str(report_file))
        
        # Notificar N8N sobre conclusão (opcional)
        try:
            n8n_report_payload = {
                'type': 'reconciliation_completed',
                'period': f"{year}-{month:02d}",
                'summary': result['summary'],
                'report_file': str(report_file)
            }
            requests.post("https://primary-production-56785.up.railway.app/webhook/test/relatorio", 
                         json=n8n_report_payload, timeout=10)
        except:
            pass  # N8N notification é opcional
        
        return jsonify(dashboard_data)
        
    except Exception as e:
        logger.error(f"❌ Erro conciliação aprimorada: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/reconciliation/report/<int:year>/<int:month>')
def get_enhanced_report(year, month):
    """API: Obter relatório aprimorado"""
    try:
        report_file = Path(RECONCILIATION_FOLDER) / f"{year}_{month:02d}_enhanced_reconciliation.json"
        
        if report_file.exists():
            with open(report_file, 'r') as f:
                return jsonify(json.load(f))
        else:
            return jsonify({'error': 'Relatório não encontrado'}), 404
            
    except Exception as e:
        logger.error(f"❌ Erro obtendo relatório: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/accounts/list/<int:year>/<int:month>')
def list_available_accounts(year, month):
    """API: Listar contas disponíveis para período"""
    try:
        from nibo_api_client import NiboApiClient
        client = NiboApiClient(use_n8n=True)
        accounts = client.get_available_accounts(year, month)
        
        return jsonify({
            'success': True,
            'accounts': [{'id': acc_id, 'name': acc_name} for acc_id, acc_name in accounts.items()],
            'total': len(accounts)
        })
        
    except Exception as e:
        logger.error(f"❌ Erro obtendo contas: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/n8n/status')
def n8n_components_status():
    """API: Status dos componentes N8N"""
    try:
        components = {
            'component3_nibo': 'https://primary-production-56785.up.railway.app/webhook/component3-credencial/nibo',
            'conciliador': 'https://primary-production-56785.up.railway.app/webhook/test/conciliar', 
            'relatorio': 'https://primary-production-56785.up.railway.app/webhook/test/relatorio'
        }
        
        status = {}
        for name, url in components.items():
            try:
                response = requests.get(url, timeout=5)
                status[name] = {
                    'status': 'online' if response.status_code in [200, 404] else 'error',
                    'url': url,
                    'last_check': datetime.now().isoformat()
                }
            except:
                status[name] = {
                    'status': 'offline',
                    'url': url,
                    'last_check': datetime.now().isoformat()
                }
        
        return jsonify({
            'success': True,
            'components': status,
            'architecture': 'Python handles reconciliation, N8N handles data fetching'
        })
        
    except Exception as e:
        logger.error(f"❌ Erro status N8N: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    logger.info("🚀 Servidor Integrado iniciando...")
    logger.info(f"📁 Upload folder: {UPLOAD_FOLDER}")
    logger.info(f"📁 Output folder: {OUTPUT_FOLDER}")
    logger.info(f"🔗 N8N Webhook: {N8N_WEBHOOK_URL}")
    
    app.run(host='0.0.0.0', port=5001, debug=True)