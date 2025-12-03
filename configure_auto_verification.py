#!/usr/bin/env python3
"""
Script para configurar a verificação automática do sistema de reconhecimento facial.
Permite ativar ou desativar a verificação automática sem modificar a interface.
"""
import os
import json
import sys
import argparse


def get_config_path():
    """Obtém o caminho do arquivo de configuração"""
    if getattr(sys, 'frozen', False):
        executable_path = os.path.abspath(sys.executable)
        executable_dir = os.path.dirname(executable_path)
    else:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        executable_dir = script_dir
    
    return os.path.join(executable_dir, 'app_config.json')


def load_config():
    """Carrega a configuração atual"""
    config_path = get_config_path()
    
    default_config = {
        'auto_verification': True,
        'verification_cooldown': 3
    }
    
    if not os.path.exists(config_path):
        return default_config
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            return {**default_config, **config}
    except (json.JSONDecodeError, IOError) as e:
        print(f"⚠️  Erro ao ler configuração: {e}")
        print("   Usando configuração padrão...")
        return default_config


def save_config(config):
    """Salva a configuração"""
    config_path = get_config_path()
    
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return True
    except (IOError, OSError) as e:
        print(f"❌ Erro ao salvar configuração: {e}")
        return False


def show_current_config():
    """Mostra a configuração atual"""
    config = load_config()
    config_path = get_config_path()
    
    print("=" * 60)
    print("📋 CONFIGURAÇÃO ATUAL")
    print("=" * 60)
    print(f"Arquivo: {config_path}")
    print()
    print(f"✅ Verificação Automática: {'ATIVADA' if config['auto_verification'] else 'DESATIVADA'}")
    print(f"⏱️  Cooldown: {config['verification_cooldown']} segundos")
    print("=" * 60)
    print()


def set_auto_verification(enabled: bool, cooldown: int = None):
    """Define a verificação automática"""
    config = load_config()
    config['auto_verification'] = enabled
    
    if cooldown is not None:
        if cooldown < 1:
            print("⚠️  Cooldown deve ser pelo menos 1 segundo. Usando valor padrão (3).")
            cooldown = 3
        config['verification_cooldown'] = cooldown
    
    if save_config(config):
        status = "ATIVADA" if enabled else "DESATIVADA"
        print(f"✅ Verificação automática {status} com sucesso!")
        if cooldown is not None:
            print(f"✅ Cooldown configurado para {cooldown} segundos")
        return True
    else:
        print("❌ Erro ao salvar configuração")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Configurar verificação automática do sistema de reconhecimento facial',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python3 configure_auto_verification.py --enable
  python3 configure_auto_verification.py --disable
  python3 configure_auto_verification.py --enable --cooldown 5
  python3 configure_auto_verification.py --status
        """
    )
    
    parser.add_argument(
        '--enable',
        action='store_true',
        help='Ativar verificação automática'
    )
    
    parser.add_argument(
        '--disable',
        action='store_true',
        help='Desativar verificação automática'
    )
    
    parser.add_argument(
        '--cooldown',
        type=int,
        metavar='SEGUNDOS',
        help='Definir tempo de cooldown entre verificações (em segundos, mínimo 1)'
    )
    
    parser.add_argument(
        '--status',
        action='store_true',
        help='Mostrar configuração atual'
    )
    
    args = parser.parse_args()
    
    if args.status or (not args.enable and not args.disable):
        show_current_config()
        if not args.status:
            print("💡 Use --enable ou --disable para alterar a configuração")
            print("💡 Use --help para ver todas as opções")
        return
    
    if args.enable and args.disable:
        print("❌ Erro: Não é possível ativar e desativar ao mesmo tempo")
        print("💡 Use apenas --enable ou --disable")
        return
    
    if args.enable:
        set_auto_verification(True, args.cooldown)
    elif args.disable:
        set_auto_verification(False, args.cooldown)
    
    print()
    show_current_config()


if __name__ == "__main__":
    main()




