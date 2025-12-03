@echo off
REM Script simples para gerar executável no Windows

echo 🔨 Gerando executável CPMA Facial Recognition...

REM Instalar PyInstaller se não estiver instalado
where pyinstaller >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo 📦 Instalando PyInstaller...
    pip install pyinstaller
)

REM Limpar builds anteriores
echo 🧹 Limpando builds anteriores...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__

REM Gerar executável
echo ⚙️  Executando PyInstaller...
pyinstaller --name=CPMA_Facial_Recognition ^
    --onefile ^
    --windowed ^
    --add-data "src;src" ^
    --hidden-import=customtkinter ^
    --hidden-import=cv2 ^
    --hidden-import=PIL ^
    --hidden-import=numpy ^
    --hidden-import=deepface ^
    --hidden-import=tensorflow ^
    --hidden-import=scipy ^
    --hidden-import=sqlite3 ^
    --hidden-import=tkinter ^
    --hidden-import=tkinter.ttk ^
    --hidden-import=pkg_resources ^
    --hidden-import=jaraco.text ^
    --hidden-import=jaraco.functools ^
    --hidden-import=jaraco.context ^
    --collect-all=customtkinter ^
    --collect-all=cv2 ^
    --collect-all=PIL ^
    --collect-all=deepface ^
    --exclude-module=matplotlib ^
    --exclude-module=IPython ^
    --exclude-module=jupyter ^
    run_penas_client.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ Executável gerado com sucesso!
    echo 📂 Localização: dist\CPMA_Facial_Recognition.exe
    echo.
    echo 💡 Para executar:
    echo    dist\CPMA_Facial_Recognition.exe
    echo.
    echo 💡 Para distribuir, copie também:
    echo    - penas_alternativas.db (se necessário)
) else (
    echo.
    echo ❌ Erro ao gerar executável
    exit /b 1
)

pause

