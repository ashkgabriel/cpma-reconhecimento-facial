#!/usr/bin/env python3
"""
Script para verificar qual banco de dados está sendo usado pelo programa.
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.shared.config import Config

def main():
    """Mostra informações sobre o banco de dados configurado"""
    print("=" * 60)
    print("📊 INFORMAÇÕES DO BANCO DE DADOS")
    print("=" * 60)
    
    print(f"\n🔹 Tipo de Banco: {Config.DB_TYPE.upper()}")
    
    if Config.DB_TYPE == 'sqlite':
        db_path = Config.SQLITE_DB_PATH
        abs_path = os.path.abspath(db_path) if not os.path.isabs(db_path) else db_path
        
        print(f"\n📁 Caminho do Banco SQLite:")
        print(f"   Configurado: {db_path}")
        print(f"   Absoluto: {abs_path}")
        
        if os.path.exists(abs_path):
            size = os.path.getsize(abs_path)
            size_mb = size / (1024 * 1024)
            print(f"   ✅ Existe: Sim")
            print(f"   📦 Tamanho: {size:,} bytes ({size_mb:.2f} MB)")
            
            # Verificar data de modificação
            import time
            mtime = os.path.getmtime(abs_path)
            mtime_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
            print(f"   📅 Última modificação: {mtime_str}")
        else:
            print(f"   ❌ Existe: Não")
            print(f"   ⚠️  O banco de dados não foi encontrado neste caminho!")
    
    elif Config.DB_TYPE == 'sqlserver':
        print(f"\n📁 Configurações SQL Server:")
        print(f"   Servidor: {Config.DB_SERVER}")
        print(f"   Porta: {Config.DB_PORT}")
        print(f"   Database: {Config.DB_NAME}")
        print(f"   Usuário: {Config.DB_USER or '(não configurado)'}")
        print(f"   Senha: {'***' if Config.DB_PASSWORD else '(não configurada)'}")
    
    # Verificar bancos disponíveis no diretório atual
    print(f"\n" + "=" * 60)
    print("📂 BANCOS DE DADOS ENCONTRADOS NO DIRETÓRIO ATUAL")
    print("=" * 60)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    db_files = [f for f in os.listdir(script_dir) if f.endswith('.db')]
    
    if db_files:
        print(f"\nEncontrados {len(db_files)} arquivo(s) .db:")
        for db_file in sorted(db_files):
            db_path = os.path.join(script_dir, db_file)
            size = os.path.getsize(db_path)
            size_mb = size / (1024 * 1024)
            is_current = (Config.DB_TYPE == 'sqlite' and 
                         os.path.abspath(Config.SQLITE_DB_PATH) == db_path)
            marker = "👉 [EM USO]" if is_current else ""
            print(f"   {marker} {db_file} ({size:,} bytes / {size_mb:.2f} MB)")
    else:
        print("\n   Nenhum arquivo .db encontrado no diretório atual.")
    
    # Verificar variáveis de ambiente
    print(f"\n" + "=" * 60)
    print("🔧 VARIÁVEIS DE AMBIENTE")
    print("=" * 60)
    
    env_vars = {
        'DB_TYPE': os.getenv('DB_TYPE'),
        'SQLITE_DB_PATH': os.getenv('SQLITE_DB_PATH'),
        'DB_SERVER': os.getenv('DB_SERVER'),
        'DB_NAME': os.getenv('DB_NAME'),
    }
    
    has_env = any(env_vars.values())
    if has_env:
        print("\nVariáveis de ambiente configuradas:")
        for key, value in env_vars.items():
            if value:
                print(f"   {key} = {value}")
    else:
        print("\n   Nenhuma variável de ambiente configurada.")
        print("   Usando valores padrão do Config.")
    
    print("\n" + "=" * 60)
    print("💡 COMO ALTERAR O BANCO DE DADOS")
    print("=" * 60)
    print("\nOpções:")
    print("1. Variável de ambiente:")
    print("   export DB_TYPE=sqlite")
    print("   export SQLITE_DB_PATH=caminho/para/banco.db")
    print("\n2. Linha de comando (ao executar):")
    print("   python3 run_penas_client.py --db caminho/para/banco.db")
    print("\n3. Diálogo de seleção:")
    print("   O programa mostrará um diálogo se o banco não for encontrado.")
    print()


if __name__ == "__main__":
    main()




