#!/usr/bin/env python3
"""
SOLUÇÃO COMPONENT 3 - Implementar integração direta com API Nibo
OBJETIVO: Bypass do problema do Component 3 usando API direta
"""

import requests
import json
import os
from datetime import datetime
from pathlib import Path

def test_direct_nibo_api():
    """Testar integração direta com API Nibo"""
    
    # Tentar encontrar credenciais nos arquivos de config
    credentials = load_nibo_credentials()
    
    if not credentials:
        print("❌ Credenciais não encontradas")
        return suggest_credential_setup()
    
    print("🔍 TESTANDO API NIBO DIRETA")
    print("=" * 50)
    
    # Testar conexão básica
    nibo_base_url = "https://api.nibo.com.br"
    
    headers = {
        'apitoken': credentials['token'],
        'accept': 'application/json',
        'Content-Type': 'application/json'
    }
    
    try:
        # Teste 1: Listar contas
        print("📋 Teste 1: Listando contas...")
        response = requests.get(f"{nibo_base_url}/empresas/v1/accounts", headers=headers, timeout=15)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            accounts = response.json()
            print(f"✅ SUCESSO! {len(accounts)} contas encontradas")
            
            for account in accounts[:3]:  # Mostrar apenas 3 primeiras
                print(f"   🏦 {account.get('bank', 'N/A')} - {account.get('accountNumber', 'N/A')}")
            
            # Teste 2: Buscar transações de janeiro 2020
            if accounts:
                account_id = accounts[0].get('id')
                return test_nibo_transactions(headers, account_id, nibo_base_url)
                
        elif response.status_code == 401:
            print("❌ Token inválido ou expirado")
            return suggest_token_renewal()
            
        elif response.status_code == 403:
            print("❌ Acesso negado - verificar permissões")
            
        else:
            print(f"❌ Erro HTTP {response.status_code}: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ Erro na requisição: {e}")
        
    return False

def test_nibo_transactions(headers, account_id, base_url):
    """Testar busca de transações específicas"""
    
    print("\n📊 Teste 2: Buscando transações janeiro 2020...")
    
    params = {
        'accountId': account_id,
        'startDate': '2020-01-01',
        'endDate': '2020-01-31',
        'limit': 10
    }
    
    try:
        response = requests.get(
            f"{base_url}/empresas/v1/bank-transactions", 
            headers=headers, 
            params=params,
            timeout=15
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            transactions = response.json()
            print(f"✅ SUCESSO! {len(transactions)} transações encontradas")
            
            # Salvar dados para uso
            save_nibo_data(transactions, '2020', '01')
            
            # Mostrar algumas transações
            for i, transaction in enumerate(transactions[:3]):
                print(f"   {i+1}. {transaction.get('date', 'N/A')} - R$ {transaction.get('amount', 0):.2f}")
                
            return True
            
        else:
            print(f"❌ Erro buscando transações: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        
    return False

def load_nibo_credentials():
    """Carregar credenciais Nibo dos arquivos de configuração"""
    
    possible_paths = [
        './config/credentials.json',
        '../config/credentials.json',
        './credentials.json',
        os.path.expanduser('~/.nibo/credentials.json')
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    data = json.load(f)
                    
                if 'nibo_token' in data or 'apitoken' in data:
                    token = data.get('nibo_token') or data.get('apitoken')
                    print(f"✅ Credenciais encontradas em: {path}")
                    return {'token': token}
                    
            except Exception as e:
                print(f"⚠️ Erro lendo {path}: {e}")
                
    return None

def save_nibo_data(transactions, year, month):
    """Salvar dados Nibo para uso posterior"""
    
    output_file = f"./nibo_data/{year}_{month}_nibo_real_api.json"
    
    os.makedirs('./nibo_data', exist_ok=True)
    
    data = {
        'timestamp': datetime.now().isoformat(),
        'source': 'nibo_api_direct',
        'period': f"{year}-{month}",
        'total_transactions': len(transactions),
        'transactions': transactions
    }
    
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        
    print(f"💾 Dados salvos: {output_file}")

def suggest_credential_setup():
    """Sugerir configuração de credenciais"""
    
    print("\n💡 CONFIGURAÇÃO DE CREDENCIAIS NECESSÁRIA")
    print("=" * 50)
    
    credentials_template = {
        "nibo_token": "SEU_TOKEN_NIBO_AQUI"
    }
    
    config_path = "./config/credentials.json"
    os.makedirs('./config', exist_ok=True)
    
    with open(config_path, 'w') as f:
        json.dump(credentials_template, f, indent=2)
        
    print(f"📁 Arquivo criado: {config_path}")
    print("\n🔧 PRÓXIMOS PASSOS:")
    print("1. Obter token da API Nibo no painel administrativo")
    print("2. Editar o arquivo config/credentials.json")
    print("3. Substituir 'SEU_TOKEN_NIBO_AQUI' pelo token real")
    print("4. Executar este script novamente")
    
    return False

def suggest_token_renewal():
    """Sugerir renovação do token"""
    
    print("\n🔄 TOKEN NIBO PRECISA SER RENOVADO")
    print("=" * 40)
    print("1. Acesse o painel Nibo")
    print("2. Vá em Configurações > Integrações > API")
    print("3. Gere um novo token")
    print("4. Atualize config/credentials.json")
    
    return False

def create_direct_nibo_client():
    """Criar cliente Nibo que bypassa o Component 3"""
    
    print("\n🔧 CRIANDO CLIENTE NIBO DIRETO")
    print("=" * 40)
    
    client_code = '''
from nibo_api_client import NiboApiClient

# Cliente configurado para usar API direta
client = NiboApiClient(
    api_token="SEU_TOKEN_AQUI",  # Substituir pelo token real
    use_n8n=False  # Usar API direta, não N8N
)

# Testar conexão
if client.test_connection():
    # Buscar transações janeiro 2020
    transactions = client.get_monthly_transactions(year=2020, month=1)
    print(f"✅ {len(transactions)} transações encontradas!")
else:
    print("❌ Falha na conexão")
'''
    
    with open('./test_nibo_direct.py', 'w') as f:
        f.write(client_code)
        
    print("📁 Script criado: test_nibo_direct.py")
    
    return True

def fix_component3_workflow():
    """Gerar código para corrigir workflow N8N Component 3"""
    
    print("\n🔧 SOLUÇÃO PARA COMPONENT 3")
    print("=" * 40)
    
    print("O problema 'tokenSource: unknown' indica que o workflow N8N não está")
    print("conseguindo acessar as credenciais configuradas.")
    print()
    print("POSSÍVEIS SOLUÇÕES:")
    print("1. ✅ Usar API Nibo direta (mais confiável)")
    print("2. 🔄 Reativar workflow N8N")
    print("3. 🔧 Verificar configuração de credenciais no N8N")
    print()
    print("RECOMENDAÇÃO: Usar API direta enquanto o N8N não está funcional")

if __name__ == "__main__":
    print("🚀 SOLUCIONANDO PROBLEMA COMPONENT 3")
    print("=" * 60)
    print(f"Timestamp: {datetime.now()}")
    print()
    
    # Tentar API direta primeiro
    if test_direct_nibo_api():
        print("\n✅ SOLUÇÃO ENCONTRADA: API Nibo direta funcionando!")
        create_direct_nibo_client()
    else:
        print("\n⚠️ API direta não disponível")
        fix_component3_workflow()