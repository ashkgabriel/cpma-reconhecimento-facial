#!/bin/bash
# Script para rebuild com correções de dependências

echo "🔨 Rebuild do executável com correções..."

# Limpar builds anteriores (mas manter build.spec)
echo "🧹 Limpando builds anteriores..."
rm -rf build dist __pycache__

# Instalar dependências faltantes se necessário
echo "📦 Verificando dependências..."
pip install jaraco.text jaraco.functools jaraco.context more-itertools packaging setuptools

# Gerar executável usando o arquivo .spec corrigido
echo "⚙️  Executando PyInstaller com build.spec..."
pyinstaller build.spec

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Executável gerado com sucesso!"
    echo "📂 Localização: dist/CPMA_Facial_Recognition"
    echo ""
    echo "💡 Para testar:"
    echo "   ./dist/CPMA_Facial_Recognition"
else
    echo ""
    echo "❌ Erro ao gerar executável"
    exit 1
fi

