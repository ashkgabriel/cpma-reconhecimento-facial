# Como Gerar Executável - CPMA Facial Recognition Client

Este guia explica como gerar um executável standalone da aplicação usando PyInstaller.

## 📋 Pré-requisitos

1. **Instalar PyInstaller:**
```bash
pip install pyinstaller
```

2. **Instalar todas as dependências:**
```bash
pip install -r requirements/requirements_client.txt
```

## 🚀 Método 1: Scripts Automatizados (Mais Fácil)

### macOS/Linux:
```bash
./build.sh
```

### Windows:
```batch
build.bat
```

Os scripts irão:
- Instalar PyInstaller automaticamente se necessário
- Limpar builds anteriores
- Gerar o executável com todas as configurações necessárias

## 🚀 Método 2: Script Python

```bash
python3 build_executable.py
```

O script irá:
- Gerar o executável automaticamente
- Incluir todas as dependências necessárias
- Criar um arquivo único (onefile)

## 🛠️ Método 3: Usando o arquivo .spec

```bash
pyinstaller build.spec
```

## 📦 Método 4: Comando Direto do PyInstaller

### Windows:
```bash
pyinstaller --name=CPMA_Facial_Recognition ^
    --onefile ^
    --windowed ^
    --add-data "src;src" ^
    --hidden-import=customtkinter ^
    --hidden-import=cv2 ^
    --hidden-import=deepface ^
    run_penas_client.py
```

### macOS/Linux:
```bash
pyinstaller --name=CPMA_Facial_Recognition \
    --onefile \
    --windowed \
    --add-data "src:src" \
    --hidden-import=customtkinter \
    --hidden-import=cv2 \
    --hidden-import=deepface \
    run_penas_client.py
```

## 📂 Localização do Executável

Após o build, o executável estará em:
```
dist/CPMA_Facial_Recognition
```

- **Windows**: `dist/CPMA_Facial_Recognition.exe`
- **macOS**: `dist/CPMA_Facial_Recognition` (pode precisar de permissões)
- **Linux**: `dist/CPMA_Facial_Recognition`

## ⚙️ Opções Avançadas

### Adicionar Ícone

1. Crie ou obtenha um arquivo de ícone:
   - Windows: `.ico`
   - macOS: `.icns`
   - Linux: `.png` ou `.ico`

2. Adicione ao comando:
```bash
--icon=icon.ico
```

Ou edite `build.spec` e adicione:
```python
icon='icon.ico',  # ou icon.icns para macOS
```

### Incluir Banco de Dados

Se quiser incluir o banco de dados no executável:
```bash
--add-data "penas_alternativas.db:."
```

**Nota:** O banco de dados será incluído, mas será somente leitura. Para permitir escrita, você precisará copiar o banco para um diretório temporário ou de dados do usuário.

### Modo Console (para debug)

Se precisar ver mensagens de erro, remova `--windowed`:
```bash
pyinstaller --onefile run_penas_client.py
```

## 🐛 Solução de Problemas

### Erro: "ModuleNotFoundError: No module named 'jaraco.text'"

Este é um erro comum. Use o script de rebuild corrigido:

```bash
./build_fix.sh
```

Ou adicione manualmente as dependências:
```bash
pip install jaraco.text jaraco.functools jaraco.context more-itertools packaging
pyinstaller build.spec
```

### Erro: "ModuleNotFoundError" (outros módulos)

Adicione o módulo faltante como hidden import no build.spec ou nos scripts:
```bash
--hidden-import=nome_do_modulo
```

### Executável muito grande

O executável pode ficar grande (~500MB-1GB) devido ao TensorFlow e DeepFace. Isso é normal.

Para reduzir (pode quebrar funcionalidades):
```bash
--exclude-module=tensorflow
--exclude-module=keras
```

### Erro ao executar no macOS

No macOS, você pode precisar:
1. Dar permissão de execução:
```bash
chmod +x dist/CPMA_Facial_Recognition
```

2. Se aparecer aviso de segurança, vá em:
   - System Preferences → Security & Privacy
   - Clique em "Open Anyway"

### Erro: "Failed to execute script"

Execute sem `--windowed` para ver o erro:
```bash
pyinstaller --onefile run_penas_client.py
```

## 📝 Notas Importantes

1. **Primeira execução**: O executável pode demorar alguns segundos para iniciar na primeira vez
2. **Banco de dados**: 
   - O banco `penas_alternativas.db` deve estar no **mesmo diretório** do executável
   - Ou especifique o caminho completo: `./CPMA_Facial_Recognition --db /caminho/completo/penas_alternativas.db`
   - O executável procura automaticamente no diretório onde está localizado
3. **Câmera**: Certifique-se de que a câmera está acessível e as permissões estão configuradas
4. **Dependências**: Todas as dependências são incluídas no executável, não é necessário instalar nada no sistema destino

## 📦 Distribuição do Executável

Para distribuir a aplicação:

1. **Copie o executável** de `dist/CPMA_Facial_Recognition`
2. **Copie o banco de dados** `penas_alternativas.db` para o mesmo diretório do executável
3. **Estrutura recomendada:**
   ```
   CPMA_App/
   ├── CPMA_Facial_Recognition    (ou .exe no Windows)
   └── penas_alternativas.db
   ```
4. **Execute** o executável (o banco será encontrado automaticamente)

## 🔄 Limpar Build Anterior

Para limpar arquivos de build anteriores:
```bash
rm -rf build dist __pycache__ *.spec
# ou no Windows:
rmdir /s /q build dist __pycache__
del *.spec
```

## 📦 Distribuição

Para distribuir a aplicação:
1. Copie o executável de `dist/`
2. Copie o banco de dados `penas_alternativas.db` (se necessário)
3. Crie um README com instruções de uso

**Tamanho esperado**: ~500MB - 1GB (devido ao TensorFlow/DeepFace)

