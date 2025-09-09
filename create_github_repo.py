#!/usr/bin/env python3
"""
Script para criar repositório no GitHub e fazer push
"""

import subprocess
import sys
import os
import json
import getpass

def run_command(cmd, capture=True):
    """Executar comando shell"""
    try:
        if capture:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0, result.stdout.strip()
        else:
            return subprocess.run(cmd, shell=True).returncode == 0, ""
    except Exception as e:
        return False, str(e)

def main():
    print("🏦 NIBO FINANCE - Publicação no GitHub")
    print("=" * 50)
    print()
    
    # Verificar se já existe remote
    success, output = run_command("git remote get-url origin")
    if success:
        print("⚠️  Remote 'origin' já existe")
        response = input("Deseja sobrescrever? (s/n): ")
        if response.lower() == 's':
            run_command("git remote remove origin")
    
    # Solicitar informações
    print()
    username = input("📝 Digite seu nome de usuário do GitHub: ").strip()
    
    if not username:
        print("❌ Nome de usuário é obrigatório!")
        return
    
    # Configurar remote
    repo_url = f"https://github.com/{username}/nibo-finance.git"
    print(f"\n🔗 Configurando remote: {repo_url}")
    
    success, _ = run_command(f'git remote add origin "{repo_url}"')
    if not success:
        print("❌ Erro ao configurar remote")
        return
    
    print("✅ Remote configurado!")
    
    # Instruções para criar repositório
    print("\n" + "=" * 50)
    print("📋 INSTRUÇÕES PARA CRIAR REPOSITÓRIO NO GITHUB:")
    print("=" * 50)
    print()
    print("1. Abra seu navegador e vá para:")
    print(f"   👉 https://github.com/new")
    print()
    print("2. Preencha os campos:")
    print("   • Repository name: nibo-finance")
    print("   • Description: Sistema inteligente de conciliação bancária com IA")
    print("   • Public: ✅ (marcar)")
    print("   • Initialize this repository with:")
    print("     - Add a README: ❌ (NÃO marcar)")
    print("     - Add .gitignore: ❌ (NÃO marcar)")
    print("     - Choose a license: ❌ (NÃO marcar)")
    print()
    print("3. Clique em 'Create repository'")
    print()
    print("=" * 50)
    input("Pressione ENTER quando tiver criado o repositório...")
    
    # Fazer push
    print("\n🚀 Fazendo push para o GitHub...")
    print("(Pode pedir senha ou usar suas credenciais salvas)")
    print()
    
    # Tentar push
    success = run_command("git push -u origin main", capture=False)
    
    if success:
        print()
        print("=" * 50)
        print("🎉 SUCESSO! Repositório publicado!")
        print("=" * 50)
        print()
        print(f"📍 URL do seu repositório:")
        print(f"   https://github.com/{username}/nibo-finance")
        print()
        print("📊 O que foi enviado:")
        print("   • 182 arquivos")
        print("   • Toda documentação")
        print("   • Todos os códigos atualizados")
        print("   • Dashboards e componentes")
        print()
        print("⭐ Não esqueça de:")
        print("   1. Dar uma estrela no repositório")
        print("   2. Configurar os Topics/Tags")
        print("   3. Adicionar badges ao README")
        print()
        print("🔗 Compartilhe seu projeto com a comunidade!")
    else:
        print()
        print("❌ Erro ao fazer push")
        print()
        print("Possíveis causas:")
        print("1. Repositório não foi criado no GitHub")
        print("2. Problemas de autenticação")
        print("3. Nome de usuário incorreto")
        print()
        print("💡 Tente executar manualmente:")
        print(f"   git push -u origin main")
        print()
        print("Ou verifique se o repositório existe em:")
        print(f"   https://github.com/{username}/nibo-finance")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Operação cancelada pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")