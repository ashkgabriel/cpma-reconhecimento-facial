#!/usr/bin/env python3
"""
CLIENTE CATRACA MOBILE - Delta-Go
Versão otimizada para dispositivos móveis
"""

import os
import sys
import time

# Adicionar diretório atual ao path para imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)


def check_dependencies():
    """Verifica se todas as dependências estão instaladas"""
    required_packages = {
        'customtkinter': 'customtkinter',
        'cv2': 'opencv-python',
        'PIL': 'Pillow',
        'requests': 'requests',
        'numpy': 'numpy'
    }

    missing_packages = []
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            missing_packages.append(package_name)
            print(f"❌ {package_name}")

    return missing_packages


def setup_environment():
    """Configura variáveis de ambiente para mobile"""
    os.environ['PYTHONOPTIMIZE'] = '1'  # Otimizações
    os.environ['OPENCV_VIDEOIO_PRIORITY_MSMF'] = '0'  # Melhor compatibilidade câmera


def print_banner():
    """Exibe banner de inicialização"""
    banner = """
    ╔═══════════════════════════════════════════╗
    ║           DELTA-GO CATRACA MOBILE         ║
    ║                 Versão 2.0                ║
    ║         Otimizado para Dispositivos       ║
    ╚═══════════════════════════════════════════╝
    """
    print(banner)


def main():
    """Função principal de inicialização"""

    # Configurar ambiente
    setup_environment()

    # Exibir banner
    print_banner()

    # Verificar dependências
    print("🔍 Verificando dependências...")
    missing = check_dependencies()

    if missing:
        print(f"\n❌ Dependências faltando: {', '.join(missing)}")
        print("💡 Instale com: pip install " + " ".join(missing))
        sys.exit(1)

    print("\n✅ Todas as dependências encontradas!")

    # Verificar se o módulo do cliente existe
    try:
        from src.catraca.catraca_client_mobile import CatracaMobileClient
        print("✅ Módulo do cliente carregado")
    except ImportError as e:
        print(f"❌ Erro ao carregar cliente: {e}")
        print("💡 Verifique se o arquivo catraca_client_mobile.py existe")
        sys.exit(1)

    # Verificar configurações
    try:
        from src.shared.config import Config
        print(f"🌐 Servidor: {Config.get_server_url()}")
    except ImportError:
        print("⚠️ Configuração padrão será usada")

    # Inicializar aplicação
    print("\n🚀 Iniciando aplicação mobile...")
    print("💡 Dimensões: 480x800 pixels")
    print("📱 Otimizado para proporção vertical")
    print("⏹️  Pressione Ctrl+C para sair\n")

    try:
        import customtkinter as ctk

        # Configurar tema
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # Criar e executar aplicação
        app = CatracaMobileClient()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)

        print("=" * 50)
        print("✅ Aplicação inicializada com sucesso!")
        print("=" * 50)

        app.mainloop()

    except KeyboardInterrupt:
        print("\n\n🛑 Aplicação interrompida pelo usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n💥 Erro fatal: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()