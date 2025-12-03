#!/bin/bash
# Script simples para gerar executável no macOS/Linux

echo "🔨 Gerando executável CPMA Facial Recognition..."

# Instalar PyInstaller se não estiver instalado
if ! command -v pyinstaller &> /dev/null; then
    echo "📦 Instalando PyInstaller..."
    pip install pyinstaller
fi

# Limpar builds anteriores
echo "🧹 Limpando builds anteriores..."
rm -rf build dist __pycache__

# Gerar executável
echo "⚙️  Executando PyInstaller..."
pyinstaller --name=CPMA_Facial_Recognition \
    --onefile \
    --windowed \
    --add-data "src:src" \
    --hidden-import=customtkinter \
    --hidden-import=cv2 \
    --hidden-import=PIL \
    --hidden-import=numpy \
    --hidden-import=deepface \
    --hidden-import=tensorflow \
    --hidden-import=scipy \
    --hidden-import=sqlite3 \
    --hidden-import=tkinter \
    --hidden-import=tkinter.ttk \
    --hidden-import=pkg_resources \
    --hidden-import=jaraco.text \
    --hidden-import=jaraco.functools \
    --hidden-import=jaraco.context \
    --collect-all=customtkinter \
    --collect-all=cv2 \
    --collect-all=PIL \
    --collect-all=deepface \
    --exclude-module=matplotlib \
    --exclude-module=IPython \
    --exclude-module=jupyter \
    run_penas_client.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Executável gerado com sucesso!"
    echo "📂 Localização: dist/CPMA_Facial_Recognition"
    echo ""
    echo "💡 Para executar:"
    echo "   ./dist/CPMA_Facial_Recognition"
    echo ""
    echo "💡 Para distribuir, copie também:"
    echo "   - penas_alternativas.db (se necessário)"
else
    echo ""
    echo "❌ Erro ao gerar executável"
    exit 1
fi

