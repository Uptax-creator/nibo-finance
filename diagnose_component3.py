#!/usr/bin/env python3
"""
DIAGNÓSTICO COMPONENT 3 - Testar diferentes payloads e formatos
OBJETIVO: Identificar o formato correto para acessar dados Nibo reais
"""

import requests
import json
from datetime import datetime

def test_component3_variations():
    """Testar diferentes variações de payload para o Component 3"""
    
    base_url = "https://primary-production-56785.up.railway.app/webhook/component3-credencial/nibo"
    
    # Diferentes variações de payload para testar
    test_cases = [
        {
            "name": "Payload Vazio",
            "payload": {}
        },
        {
            "name": "Formato Original",
            "payload": {
                "year": 2020,
                "month": 1,
                "action": "get_transactions",
                "bank": "bradesco",
                "format": "oceandive"
            }
        },
        {
            "name": "Teste Credenciais",
            "payload": {
                "action": "test_credentials"
            }
        },
        {
            "name": "Listar Contas",
            "payload": {
                "action": "list_accounts"
            }
        },
        {
            "name": "Formato Simplificado",
            "payload": {
                "year": "2020",
                "month": "01"
            }
        },
        {
            "name": "Formato N8N Padrão",
            "payload": {
                "operation": "get_transactions",
                "period": "2020-01",
                "bank": "bradesco"
            }
        },
        {
            "name": "Teste com Token",
            "payload": {
                "action": "get_transactions",
                "year": 2020,
                "month": 1,
                "token_required": True
            }
        }
    ]
    
    print("🔍 DIAGNÓSTICO COMPONENT 3 N8N")
    print("=" * 60)
    print(f"URL: {base_url}")
    print()
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"📋 Teste {i}: {test_case['name']}")
        print(f"Payload: {json.dumps(test_case['payload'], indent=2)}")
        
        try:
            response = requests.post(
                base_url,
                json=test_case['payload'],
                timeout=15,
                headers={'Content-Type': 'application/json'}
            )
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"Resposta: {json.dumps(data, indent=2)[:200]}...")
                    
                    # Analisar resposta
                    analysis = analyze_response(data, test_case)
                    results.append({
                        'test': test_case['name'],
                        'status': response.status_code,
                        'success': data.get('success', False),
                        'analysis': analysis
                    })
                    
                except Exception as e:
                    print(f"Erro parsing JSON: {e}")
                    print(f"Raw response: {response.text[:200]}...")
                    
            else:
                print(f"Erro HTTP: {response.status_code}")
                print(f"Response: {response.text[:200]}...")
                
        except Exception as e:
            print(f"❌ Erro na requisição: {e}")
            
        print("-" * 40)
        print()
    
    # Sumário dos resultados
    print("📊 SUMÁRIO DOS TESTES")
    print("=" * 60)
    
    for result in results:
        status_icon = "✅" if result.get('success') else "❌"
        print(f"{status_icon} {result['test']}: {result['analysis']}")
    
    print()
    print("💡 RECOMENDAÇÕES:")
    
    successful_tests = [r for r in results if r.get('success')]
    if successful_tests:
        print("✅ Testes bem-sucedidos encontrados!")
        for test in successful_tests:
            print(f"   - {test['test']}")
    else:
        print("⚠️ Nenhum teste retornou sucesso. Possíveis problemas:")
        print("   1. Credenciais Nibo podem estar expiradas")
        print("   2. Formato de payload pode estar incorreto")  
        print("   3. Workflow N8N pode estar inativo")
        print("   4. API Nibo pode ter mudado")
    
    return results

def analyze_response(data, test_case):
    """Analisar resposta do Component 3"""
    
    if not isinstance(data, dict):
        return "Resposta não é JSON válido"
    
    success = data.get('success', False)
    message = data.get('message', '')
    token_source = data.get('tokenSource', '')
    
    if success:
        accounts = data.get('accounts', [])
        return f"SUCESSO! {len(accounts)} contas encontradas"
    
    # Analisar erros específicos
    if 'undefined' in message.lower():
        return "Erro 'undefined' - possível problema de configuração"
    
    if token_source == 'unknown':
        return "Token desconhecido - possível problema de credenciais"
    
    if 'expired' in message.lower():
        return "Token expirado - necessário renovar credenciais"
    
    if 'invalid' in message.lower():
        return "Credenciais inválidas"
    
    return f"Erro: {message[:50]}..."

def test_webhook_endpoint():
    """Testar se o endpoint do webhook está respondendo"""
    
    print("🌐 TESTE BÁSICO DE CONECTIVIDADE")
    print("=" * 50)
    
    try:
        # Teste básico de HEAD request
        response = requests.head(
            "https://primary-production-56785.up.railway.app",
            timeout=10
        )
        print(f"✅ Servidor principal: {response.status_code}")
        
        # Teste GET no webhook (deve dar 405 Method Not Allowed)
        response = requests.get(
            "https://primary-production-56785.up.railway.app/webhook/component3-credencial/nibo",
            timeout=10
        )
        print(f"📡 Webhook GET: {response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro conectividade: {e}")
        return False

if __name__ == "__main__":
    print(f"🚀 Iniciando diagnóstico - {datetime.now()}")
    print()
    
    # Teste básico de conectividade
    if test_webhook_endpoint():
        print()
        # Teste variações de payload
        results = test_component3_variations()
    else:
        print("❌ Problemas básicos de conectividade detectados")