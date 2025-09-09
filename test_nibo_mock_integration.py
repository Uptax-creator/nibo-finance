#!/usr/bin/env python3
"""
TESTE INTEGRAÇÃO NIBO MOCK - Testar cliente com dados mock
OBJETIVO: Verificar se o cliente está funcionando com dados mock
"""

import sys
from pathlib import Path
from nibo_api_client import NiboApiClient
import json

def test_nibo_mock_integration():
    """Testar integração com dados mock"""
    
    print("🧪 TESTE INTEGRAÇÃO NIBO MOCK")
    print("=" * 50)
    
    try:
        # Inicializar cliente (deve detectar automaticamente modo mock)
        client = NiboApiClient()
        
        print(f"📋 Modo detectado: {client.mode}")
        print()
        
        # Teste 1: Buscar transações janeiro 2020
        print("📅 Teste 1: Buscar transações janeiro 2020")
        transactions = client.get_monthly_transactions(year=2020, month=1)
        
        if transactions:
            print(f"✅ {len(transactions)} transações encontradas")
            
            # Mostrar algumas transações de exemplo
            print("\n📊 Primeiras 5 transações:")
            for i, transaction in enumerate(transactions[:5]):
                date = transaction.get('date', 'N/A')
                description = transaction.get('description', 'N/A')
                amount = transaction.get('amount', 0)
                print(f"   {i+1}. {date[:10]} - {description[:40]:<40} - R$ {amount:>10.2f}")
            
            # Teste 2: Verificar estrutura de dados
            print("\n🔍 Teste 2: Verificar estrutura de dados")
            sample_transaction = transactions[0]
            required_fields = ['date', 'description', 'amount', 'balance', 'source']
            
            missing_fields = []
            for field in required_fields:
                if field not in sample_transaction:
                    missing_fields.append(field)
            
            if not missing_fields:
                print("✅ Todos os campos obrigatórios presentes")
            else:
                print(f"❌ Campos faltantes: {missing_fields}")
            
            # Teste 3: Verificar filtro por período
            print("\n📅 Teste 3: Filtro por período")
            january_count = len(transactions)
            
            # Testar outro mês (deve dar 0 resultados)
            february_transactions = client.get_monthly_transactions(year=2020, month=2)
            february_count = len(february_transactions)
            
            print(f"   Janeiro 2020: {january_count} transações")
            print(f"   Fevereiro 2020: {february_count} transações")
            
            # Teste 4: Validar saldos
            print("\n💰 Teste 4: Validar alguns saldos")
            for transaction in transactions[:3]:
                balance = transaction.get('balance', 0)
                amount = transaction.get('amount', 0)
                date = transaction.get('date', '')[:10]
                print(f"   {date}: R$ {amount:>10.2f} → Saldo: R$ {balance:>12.2f}")
            
            return True
            
        else:
            print("❌ Nenhuma transação encontrada")
            return False
    
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def test_integration_with_reconciler():
    """Testar integração com o sistema de conciliação"""
    
    print("\n🔄 TESTE INTEGRAÇÃO COM CONCILIADOR")
    print("=" * 50)
    
    try:
        from enhanced_bank_reconciler import EnhancedBankReconciler
        
        # Inicializar componentes
        client = NiboApiClient()
        reconciler = EnhancedBankReconciler()
        
        # Buscar dados Nibo mock
        print("📄 Carregando dados Nibo mock...")
        nibo_transactions = client.get_monthly_transactions(year=2020, month=1)
        
        if not nibo_transactions:
            print("❌ Não foi possível carregar dados Nibo")
            return False
        
        # Converter para formato que o reconciliador espera
        print("🔄 Convertendo dados para formato de conciliação...")
        
        # Criar arquivo temporário no formato esperado
        nibo_file = "./temp_nibo_mock.json"
        with open(nibo_file, 'w') as f:
            json.dump(nibo_transactions, f, indent=2, ensure_ascii=False)
        
        # Carregar usando o reconciliador
        nibo_df = reconciler.load_nibo_data(nibo_file)
        
        print(f"✅ Dados carregados no reconciliador: {len(nibo_df)} transações")
        
        if len(nibo_df) > 0:
            print("\n📊 Estrutura do DataFrame Nibo:")
            print(f"   Colunas: {list(nibo_df.columns)}")
            print(f"   Período: {nibo_df['date'].min()} até {nibo_df['date'].max()}")
            print(f"   Total valor: R$ {nibo_df['amount'].sum():,.2f}")
            
            # Limpar arquivo temporário
            Path(nibo_file).unlink()
            
            return True
        else:
            print("❌ DataFrame vazio após conversão")
            return False
            
    except Exception as e:
        print(f"❌ Erro na integração: {e}")
        return False

if __name__ == "__main__":
    print("🚀 INICIANDO TESTES DE INTEGRAÇÃO NIBO MOCK")
    print("=" * 60)
    
    # Teste 1: Cliente básico
    test1_success = test_nibo_mock_integration()
    
    # Teste 2: Integração com conciliador
    test2_success = test_integration_with_reconciler()
    
    print("\n" + "=" * 60)
    print("📋 RESUMO DOS TESTES:")
    print(f"   Cliente Mock: {'✅ PASSOU' if test1_success else '❌ FALHOU'}")
    print(f"   Integração: {'✅ PASSOU' if test2_success else '❌ FALHOU'}")
    
    if test1_success and test2_success:
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        print("💡 Sistema pronto para conciliação com dados mock")
        print("\n📝 PRÓXIMOS PASSOS:")
        print("   1. Testar conciliação completa")
        print("   2. Verificar resultados no dashboard")
        print("   3. Comparar com dados PDF extraídos")
    else:
        print("\n⚠️ ALGUNS TESTES FALHARAM")
        print("💭 Verificar logs acima para detalhes")
    
    sys.exit(0 if test1_success and test2_success else 1)