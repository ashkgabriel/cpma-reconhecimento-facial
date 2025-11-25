#!/usr/bin/env python3
"""
Script para gerar executável da aplicação CPMA Facial Recognition Client
Usa PyInstaller para criar um executável standalone
"""
import PyInstaller.__main__
import os
import sys

def build_executable():
    """Gera o executável usando PyInstaller"""
    
    # Caminhos
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_script = os.path.join(script_dir, 'run_penas_client.py')
    icon_path = None  # Você pode adicionar um ícone .ico (Windows) ou .icns (macOS) aqui
    
    # Opções do PyInstaller
    pyinstaller_args = [
        main_script,
        '--name=CPMA_Facial_Recognition',  # Nome do executável
        '--onefile',  # Criar um único arquivo executável
        '--windowed',  # Não mostrar console (GUI app)
        '--clean',  # Limpar cache antes de construir
        '--noconfirm',  # Sobrescrever output sem perguntar
        
        # Incluir dados adicionais
        '--add-data', f'{script_dir}/src:src',  # Incluir pasta src
        '--hidden-import', 'customtkinter',
        '--hidden-import', 'cv2',
        '--hidden-import', 'PIL',
        '--hidden-import', 'numpy',
        '--hidden-import', 'deepface',
        '--hidden-import', 'tensorflow',
        '--hidden-import', 'scipy',
        '--hidden-import', 'sqlite3',
        '--hidden-import', 'tkinter',
        '--hidden-import', 'tkinter.ttk',
        '--hidden-import', 'pkg_resources',
        '--hidden-import', 'jaraco.text',
        '--hidden-import', 'jaraco.functools',
        '--hidden-import', 'jaraco.context',
        
        # Coletar todos os submódulos
        '--collect-all', 'customtkinter',
        '--collect-all', 'cv2',
        '--collect-all', 'PIL',
        '--collect-all', 'numpy',
        '--collect-all', 'deepface',
        
        # Excluir módulos desnecessários para reduzir tamanho
        '--exclude-module', 'matplotlib',
        '--exclude-module', 'IPython',
        '--exclude-module', 'jupyter',
    ]
    
    # Adicionar ícone se existir
    if icon_path and os.path.exists(icon_path):
        pyinstaller_args.extend(['--icon', icon_path])
    
    print("🔨 Iniciando build do executável...")
    print(f"📁 Script principal: {main_script}")
    print(f"📦 Nome do executável: CPMA_Facial_Recognition")
    print("\n⏳ Isso pode levar alguns minutos...\n")
    
    try:
        PyInstaller.__main__.run(pyinstaller_args)
        print("\n✅ Executável gerado com sucesso!")
        print(f"📂 Localização: {os.path.join(script_dir, 'dist', 'CPMA_Facial_Recognition')}")
        if sys.platform == 'win32':
            print("   Arquivo: CPMA_Facial_Recognition.exe")
        elif sys.platform == 'darwin':
            print("   Arquivo: CPMA_Facial_Recognition (macOS)")
        else:
            print("   Arquivo: CPMA_Facial_Recognition (Linux)")
    except Exception as e:
        print(f"\n❌ Erro ao gerar executável: {e}")
        sys.exit(1)


if __name__ == "__main__":
    build_executable()

