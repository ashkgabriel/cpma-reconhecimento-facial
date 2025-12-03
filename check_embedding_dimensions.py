#!/usr/bin/env python3
"""
Script para verificar as dimensões dos embeddings faciais no banco de dados.
Avalia se os embeddings estão em 66 ou 128 dimensões (ou outras).
"""
import sys
import os
import json
import sqlite3
from collections import Counter

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.shared.config import Config

def check_sqlite_dimensions(db_path):
    """Verifica dimensões dos embeddings em banco SQLite"""
    if not os.path.exists(db_path):
        print(f"❌ Banco de dados não encontrado: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Query para buscar todos os embeddings
        query = """
            SELECT df.id_dados_faciais, u.id_usuario, u.nome, u.codigo,
                   df.descritores_faciais, df.ativo
            FROM DadosFaciais df
            JOIN Usuario u ON df.fk_usuario_id_usuario = u.id_usuario
            WHERE df.descritores_faciais IS NOT NULL
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        if not rows:
            print("⚠️  Nenhum embedding encontrado no banco de dados.")
            return
        
        dimensions = []
        dimension_details = []
        
        print(f"\n📊 Analisando {len(rows)} registro(s) de embeddings...\n")
        
        for row in rows:
            df_id, user_id, nome, codigo, descritores, ativo = row
            
            try:
                # Parse do JSON
                if isinstance(descritores, str):
                    embedding = json.loads(descritores)
                else:
                    embedding = descritores
                
                if isinstance(embedding, list):
                    dim = len(embedding)
                    dimensions.append(dim)
                    dimension_details.append({
                        'id_dados_faciais': df_id,
                        'id_usuario': user_id,
                        'nome': nome or 'N/A',
                        'codigo': codigo or 'N/A',
                        'dimensao': dim,
                        'ativo': ativo
                    })
                else:
                    print(f"⚠️  Embedding inválido para usuário {user_id} (ID: {df_id})")
                    
            except (json.JSONDecodeError, TypeError) as e:
                print(f"⚠️  Erro ao processar embedding do usuário {user_id} (ID: {df_id}): {e}")
                continue
        
        if not dimensions:
            print("❌ Nenhum embedding válido encontrado.")
            return
        
        # Estatísticas
        dimension_counter = Counter(dimensions)
        
        print("=" * 60)
        print("📈 ESTATÍSTICAS DE DIMENSÕES")
        print("=" * 60)
        print(f"\nTotal de embeddings analisados: {len(dimensions)}")
        print(f"\nDistribuição de dimensões:")
        print("-" * 60)
        
        for dim in sorted(dimension_counter.keys()):
            count = dimension_counter[dim]
            percentage = (count / len(dimensions)) * 100
            bar = "█" * int(percentage / 2)
            print(f"  {dim:3d} dimensões: {count:3d} ({percentage:5.1f}%) {bar}")
        
        print("\n" + "=" * 60)
        print("📋 DETALHES POR USUÁRIO")
        print("=" * 60)
        
        # Agrupar por dimensão
        by_dimension = {}
        for detail in dimension_details:
            dim = detail['dimensao']
            if dim not in by_dimension:
                by_dimension[dim] = []
            by_dimension[dim].append(detail)
        
        for dim in sorted(by_dimension.keys()):
            print(f"\n🔹 {dim} dimensões ({len(by_dimension[dim])} registro(s)):")
            print("-" * 60)
            for detail in by_dimension[dim]:
                status = "✅ Ativo" if detail['ativo'] else "❌ Inativo"
                print(f"  ID: {detail['id_dados_faciais']:3d} | "
                      f"Usuário: {detail['id_usuario']:3d} | "
                      f"Código: {detail['codigo']:10s} | "
                      f"Nome: {detail['nome']:30s} | "
                      f"{status}")
        
        # Verificação específica para 66 e 128
        print("\n" + "=" * 60)
        print("🎯 VERIFICAÇÃO ESPECÍFICA (66 vs 128)")
        print("=" * 60)
        
        count_66 = dimension_counter.get(66, 0)
        count_128 = dimension_counter.get(128, 0)
        count_other = sum(v for k, v in dimension_counter.items() if k not in [66, 128])
        
        print(f"\n  📊 Embeddings com 66 dimensões:  {count_66:3d}")
        print(f"  📊 Embeddings com 128 dimensões: {count_128:3d}")
        print(f"  📊 Embeddings com outras dimensões: {count_other:3d}")
        
        if count_66 > 0 and count_128 > 0:
            print(f"\n  ⚠️  ATENÇÃO: Banco de dados contém embeddings com dimensões mistas!")
            print(f"     Isso pode causar problemas na comparação de faces.")
        elif count_66 > 0:
            print(f"\n  ✅ Todos os embeddings estão em 66 dimensões.")
        elif count_128 > 0:
            print(f"\n  ✅ Todos os embeddings estão em 128 dimensões.")
        else:
            print(f"\n  ℹ️  Nenhum embedding com 66 ou 128 dimensões encontrado.")
            print(f"     Dimensões encontradas: {sorted(dimension_counter.keys())}")
        
    except Exception as e:
        print(f"❌ Erro ao analisar banco de dados: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()


def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Verifica dimensões dos embeddings faciais no banco de dados'
    )
    
    # Detectar caminho do banco
    if getattr(sys, 'frozen', False):
        executable_dir = os.path.dirname(os.path.abspath(sys.executable))
        default_db = os.path.join(executable_dir, 'penas_alternativas.db')
    else:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        default_db = os.path.join(script_dir, 'penas_alternativas.db')
    
    # Verificar se existe
    if not os.path.exists(default_db):
        # Tentar outros locais
        possible_paths = [
            os.path.join(os.getcwd(), 'penas_alternativas.db'),
            'penas_alternativas.db',
        ]
        for path in possible_paths:
            if os.path.exists(path):
                default_db = path
                break
    
    parser.add_argument(
        '--db',
        default=default_db,
        help=f'Caminho para o banco de dados (padrão: {default_db})'
    )
    
    args = parser.parse_args()
    
    # Resolver caminho absoluto
    if not os.path.isabs(args.db):
        db_path = os.path.abspath(args.db)
    else:
        db_path = args.db
    
    print("🔍 Verificador de Dimensões de Embeddings Faciais")
    print("=" * 60)
    print(f"📁 Banco de dados: {db_path}")
    print("=" * 60)
    
    # Verificar tipo de banco
    if Config.DB_TYPE == 'sqlserver':
        print("⚠️  Verificação para SQL Server ainda não implementada.")
        print("   Use --db com um arquivo SQLite para verificar.")
        return
    
    check_sqlite_dimensions(db_path)


if __name__ == "__main__":
    main()




