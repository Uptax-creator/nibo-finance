#!/usr/bin/env python3
"""
CLIENTE API NIBO - Integração para buscar dados bancários
OBJETIVO: Buscar transações do Nibo para conciliação com extratos
"""

import requests
import json
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NiboApiClient:
    def __init__(self, api_token: str = None, base_url: str = "https://api.nibo.com.br", use_n8n: bool = True):
        """Inicializar cliente API Nibo"""
        self.api_token = api_token
        self.base_url = base_url
        self.use_n8n = use_n8n
        self.n8n_webhook = "https://primary-production-56785.up.railway.app/webhook/component3-credencial/nibo"
        
        # Carregar configuração de integração se existir
        self.config = self._load_integration_config()
        
        # Determinar modo de operação
        if self.config and self.config.get('integration_mode') == 'mock':
            self.mode = 'mock'
            logger.info("🎭 Modo MOCK ativado - usando dados locais")
        elif use_n8n:
            self.mode = 'n8n'
            logger.info("🌐 Modo N8N ativado - usando webhook")
        else:
            self.mode = 'direct'
            logger.info("🔗 Modo API DIRETA ativado")
            
        if not use_n8n and api_token:
            self.session = requests.Session()
            self.session.headers.update({
                'apitoken': api_token,
                'accept': 'application/json',
                'Content-Type': 'application/json'
            })
        
        logger.info(f"✅ Cliente Nibo API inicializado - Modo: {self.mode.upper()}")
    
    def _load_integration_config(self) -> Optional[Dict]:
        """Carregar configuração de integração"""
        config_file = Path("./nibo_integration_config.json")
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"⚠️ Erro carregando config: {e}")
        return None
    
    def test_connection(self) -> bool:
        """Testar conexão com API Nibo"""
        try:
            response = self.session.get(f"{self.base_url}/empresas/v1/accounts")
            if response.status_code == 200:
                accounts = response.json()
                logger.info(f"✅ Conexão OK - {len(accounts)} contas encontradas")
                return True
            else:
                logger.error(f"❌ Erro de conexão: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Erro na conexão: {e}")
            return False
    
    def get_accounts(self) -> List[Dict]:
        """Buscar contas bancárias disponíveis"""
        try:
            response = self.session.get(f"{self.base_url}/empresas/v1/accounts")
            response.raise_for_status()
            accounts = response.json()
            
            logger.info(f"📋 {len(accounts)} contas encontradas")
            for account in accounts:
                logger.info(f"   🏦 {account.get('bank', 'N/A')} - {account.get('accountNumber', 'N/A')}")
            
            return accounts
        except Exception as e:
            logger.error(f"❌ Erro ao buscar contas: {e}")
            return []
    
    def get_transactions(self, account_id: str, start_date: str, end_date: str) -> List[Dict]:
        """
        Buscar transações de uma conta em período específico
        
        Args:
            account_id: ID da conta bancária
            start_date: Data início (YYYY-MM-DD)
            end_date: Data fim (YYYY-MM-DD)
        """
        try:
            params = {
                'accountId': account_id,
                'startDate': start_date,
                'endDate': end_date,
                'limit': 1000  # Máximo por requisição
            }
            
            logger.info(f"🔍 Buscando transações: {start_date} a {end_date}")
            response = self.session.get(f"{self.base_url}/empresas/v1/bank-transactions", params=params)
            response.raise_for_status()
            
            transactions = response.json()
            logger.info(f"📊 {len(transactions)} transações encontradas")
            
            return transactions
            
        except Exception as e:
            logger.error(f"❌ Erro ao buscar transações: {e}")
            return []
    
    def get_transactions_from_mock(self, year: int = 2020, month: int = 1) -> List[Dict]:
        """Buscar transações dos dados mock"""
        try:
            if not self.config or 'mock_data' not in self.config:
                logger.error("❌ Dados mock não disponíveis")
                return []
            
            mock_data = self.config['mock_data']
            logger.info(f"📄 Carregando dados mock: {len(mock_data)} transações")
            
            # Filtrar por período se especificado
            filtered_transactions = []
            target_period = f"{year}-{month:02d}"
            
            for transaction in mock_data:
                try:
                    transaction_date = transaction.get('date', '')
                    if target_period in transaction_date:
                        filtered_transactions.append(transaction)
                except Exception:
                    continue  # Ignorar transações com formato de data inválido
            
            logger.info(f"📅 {len(filtered_transactions)} transações encontradas para {target_period}")
            return filtered_transactions
            
        except Exception as e:
            logger.error(f"❌ Erro carregando dados mock: {e}")
            return []
    
    def get_monthly_transactions(self, account_id: str = None, year: int = 2020, month: int = 1, account_filter: str = None) -> List[Dict]:
        """Buscar transações de um mês específico com filtro de conta"""
        
        # Determinar modo de operação baseado na configuração
        if hasattr(self, 'mode'):
            if self.mode == 'mock':
                logger.info(f"🎭 Usando dados mock para {year}-{month:02d}")
                return self.get_transactions_from_mock(year, month)
            elif self.mode == 'n8n':
                logger.info(f"🌐 Usando N8N webhook para {year}-{month:02d}")
                return self.get_transactions_via_n8n(year, month, account_filter)
            elif self.mode == 'direct':
                logger.info(f"🔗 Usando API direta para {year}-{month:02d}")
                # Implementar API direta aqui
                pass
        
        # Fallback para modo original
        if self.use_n8n:
            return self.get_transactions_via_n8n(year, month, account_filter)
        else:
            start_date = f"{year}-{month:02d}-01"
            
            # Calcular último dia do mês
            if month == 12:
                end_date = f"{year + 1}-01-01"
            else:
                end_date = f"{year}-{month + 1:02d}-01"
            
            # Subtrair um dia para ficar no último dia do mês atual
            end_dt = datetime.strptime(end_date, "%Y-%m-%d") - timedelta(days=1)
            end_date = end_dt.strftime("%Y-%m-%d")
            
            logger.info(f"📅 Buscando transações: {start_date} a {end_date}")
            return self.get_transactions(account_id, start_date, end_date)
    
    def get_transactions_via_n8n(self, year: int, month: int, account_filter: str = None) -> List[Dict]:
        """Buscar transações via N8N Component 3 webhook com seleção de conta"""
        try:
            payload = {
                "year": year,
                "month": month,
                "action": "get_transactions",
                "bank": "bradesco",
                "format": "oceandive",
                "account_filter": account_filter or "default"
            }
            
            logger.info(f"🔗 Buscando dados via N8N: {year}-{month:02d}")
            logger.info(f"🏦 Filtro conta: {account_filter or 'Todas'}")
            logger.info(f"📍 Webhook: {self.n8n_webhook}")
            
            response = requests.post(
                self.n8n_webhook, 
                json=payload, 
                timeout=30,
                headers={'Content-Type': 'application/json'}
            )
            
            logger.info(f"📡 Response Status: {response.status_code}")
            
            if response.status_code == 200:
                nibo_data = response.json()
                
                # Verificar se o N8N retornou sucesso
                if isinstance(nibo_data, dict) and nibo_data.get('success') == False:
                    logger.warning(f"⚠️ N8N retornou erro: {nibo_data.get('message', 'Erro desconhecido')}")
                    logger.info("🔄 Usando dados mock como fallback")
                    return self._load_mock_data(year, month, account_filter)
                
                # Processar resposta do formato OceanDive
                if 'items' in nibo_data:
                    transactions = self._process_oceandive_format(nibo_data['items'], year, month, account_filter)
                    logger.info(f"✅ {len(transactions)} transações processadas via N8N")
                    return transactions
                else:
                    logger.warning("⚠️ Formato de resposta inesperado do N8N")
                    logger.info("🔄 Usando dados mock como fallback")
                    return self._load_mock_data(year, month, account_filter)
            else:
                logger.error(f"❌ Erro HTTP {response.status_code}: {response.text}")
                return []
                
        except Exception as e:
            logger.error(f"❌ Erro buscando via N8N: {e}")
            # Fallback para dados mock se N8N falhar
            return self._load_mock_data(year, month, account_filter)
    
    def _process_oceandive_format(self, items: List[Dict], year: int, month: int, account_filter: str = None) -> List[Dict]:
        """Processar formato OceanDive para formato padronizado com filtros"""
        transactions = []
        
        # Filtros de período
        target_year = year
        target_month = month
        
        logger.info(f"🔍 Processando items para período {target_year}-{target_month:02d}")
        logger.info(f"🔍 Filtro de conta: {account_filter or 'Todas'}")
        
        # Identificar contas disponíveis primeiro
        accounts = {}
        for item in items:
            if item.get('stakeholderName') and item.get('stakeholderId'):
                acc_id = item.get('stakeholderId')
                acc_name = item.get('stakeholderName')
                if acc_id not in accounts:
                    accounts[acc_id] = acc_name
        
        logger.info(f"🏦 Contas encontradas: {len(accounts)}")
        for acc_id, acc_name in accounts.items():
            logger.info(f"   📋 {acc_name} ({acc_id[:8]}...)")
        
        for item in items:
            # Filtrar apenas transações (não saldos iniciais)
            if item.get('type') == 'Entry' and item.get('value') != 0:
                
                # Extrair data da transação
                item_date = item.get('date', '')
                if 'T' in item_date:
                    item_date_obj = datetime.fromisoformat(item_date.replace('Z', '+00:00'))
                    
                    # Filtrar por ano/mês
                    if item_date_obj.year != target_year or item_date_obj.month != target_month:
                        continue
                else:
                    continue
                
                # Filtrar por conta se especificado
                if account_filter and account_filter != "default":
                    stakeholder_name = item.get('stakeholderName', '')
                    if account_filter.lower() not in stakeholder_name.lower():
                        continue
                
                transaction = {
                    "date": item_date.split('T')[0],  # Remover parte do tempo
                    "description": item.get('description', ''),
                    "amount": float(item.get('value', 0)),
                    "balance": float(item.get('currentBalance', 0)),
                    "type": "credit" if item.get('value', 0) > 0 else "debit",
                    "category": "entry",
                    "document": str(item.get('index', '')),
                    "accountId": item.get('stakeholderId', ''),
                    "stakeholderName": item.get('stakeholderName', ''),
                    "isReconciliated": item.get('isReconciliated', False),
                    "entryId": item.get('entryId', ''),
                    "scheduleId": item.get('scheduleId', '')
                }
                transactions.append(transaction)
        
        # Ordenar por data e index
        transactions.sort(key=lambda x: (x['date'], int(x['document']) if x['document'].isdigit() else 0))
        
        logger.info(f"📊 {len(transactions)} transações filtradas para {target_year}-{target_month:02d}")
        
        return transactions
    
    def _load_mock_data(self, year: int, month: int, account_filter: str = None) -> List[Dict]:
        """Carregar dados mock do arquivo exemplo com filtros"""
        try:
            mock_file = f"./nibo_data/janeiro_2020_nibo_real.json"
            if Path(mock_file).exists():
                with open(mock_file, 'r') as f:
                    data = json.load(f)
                
                if 'items' in data:
                    transactions = self._process_oceandive_format(data['items'], year, month, account_filter)
                    logger.info(f"📁 Usando dados mock: {len(transactions)} transações para {year}-{month:02d}")
                    return transactions
            
            logger.warning("⚠️ Arquivo mock não encontrado, usando dados mínimos")
            return []
            
        except Exception as e:
            logger.error(f"❌ Erro carregando mock: {e}")
            return []
    
    def save_transactions_json(self, transactions: List[Dict], output_file: str):
        """Salvar transações em arquivo JSON"""
        try:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'timestamp': datetime.now().isoformat(),
                    'total_transactions': len(transactions),
                    'transactions': transactions
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Transações salvas: {output_path}")
            
        except Exception as e:
            logger.error(f"❌ Erro ao salvar: {e}")
    
    def transactions_to_dataframe(self, transactions: List[Dict]) -> pd.DataFrame:
        """Converter transações para DataFrame pandas"""
        if not transactions:
            return pd.DataFrame()
        
        df = pd.DataFrame(transactions)
        
        # Normalizar colunas esperadas
        expected_columns = [
            'date', 'description', 'amount', 'balance', 
            'type', 'category', 'document', 'accountId'
        ]
        
        for col in expected_columns:
            if col not in df.columns:
                df[col] = None
        
        # Converter data para datetime
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Converter valores monetários
        if 'amount' in df.columns:
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        if 'balance' in df.columns:
            df['balance'] = pd.to_numeric(df['balance'], errors='coerce')
        
        logger.info(f"📊 DataFrame criado: {len(df)} transações")
        return df

    def get_available_accounts(self, year: int = 2020, month: int = 1) -> Dict[str, str]:
        """Obter lista de contas disponíveis do período"""
        try:
            mock_file = f"./nibo_data/janeiro_2020_nibo_real.json"
            if Path(mock_file).exists():
                with open(mock_file, 'r') as f:
                    data = json.load(f)
                
                if 'items' in data:
                    accounts = {}
                    for item in data['items']:
                        if item.get('stakeholderName') and item.get('stakeholderId'):
                            acc_id = item.get('stakeholderId')
                            acc_name = item.get('stakeholderName')
                            if acc_id not in accounts:
                                accounts[acc_id] = acc_name
                    
                    logger.info(f"🏦 {len(accounts)} contas encontradas para {year}-{month:02d}")
                    return accounts
            
            return {}
            
        except Exception as e:
            logger.error(f"❌ Erro obtendo contas: {e}")
            return {}


def main():
    """Função de teste - buscar dados Janeiro 2020"""
    
    logger.info("🚀 TESTE INTEGRADO - NIBO VIA N8N")
    logger.info("=" * 50)
    
    # Inicializar cliente com modo N8N (padrão)
    client = NiboApiClient(use_n8n=True)
    
    # Buscar transações Janeiro 2020 via N8N
    logger.info("🔗 Modo 1: Tentando via N8N Webhook Component 3")
    transactions = client.get_monthly_transactions(year=2020, month=1)
    
    if transactions:
        # Salvar em JSON
        output_file = "./nibo_data/janeiro_2020_nibo.json"
        client.save_transactions_json(transactions, output_file)
        
        # Criar DataFrame
        df = client.transactions_to_dataframe(transactions)
        
        # Mostrar resumo
        logger.info("📊 RESUMO JANEIRO 2020 (NIBO via N8N):")
        logger.info(f"   Total transações: {len(df)}")
        if not df.empty:
            logger.info(f"   Período: {df['date'].min()} a {df['date'].max()}")
            if 'amount' in df.columns:
                total_credits = df[df['amount'] > 0]['amount'].sum()
                total_debits = df[df['amount'] < 0]['amount'].abs().sum()
                logger.info(f"   Total créditos: R$ {total_credits:,.2f}")
                logger.info(f"   Total débitos: R$ {total_debits:,.2f}")
        
        logger.info("✅ Dados Nibo Janeiro 2020 prontos para conciliação!")
        logger.info("🎯 Próximo passo: Execute python bank_reconciler.py")
    else:
        logger.error("❌ Nenhuma transação encontrada")
        
        # Tentar fallback para dados mock
        logger.info("🔄 Tentando fallback para dados mock...")
        mock_transactions = client._load_mock_data(2020, 1)
        if mock_transactions:
            output_file = "./nibo_data/janeiro_2020_nibo.json"
            client.save_transactions_json(mock_transactions, output_file)
            logger.info(f"✅ Fallback executado: {len(mock_transactions)} transações mock salvas")


if __name__ == "__main__":
    main()