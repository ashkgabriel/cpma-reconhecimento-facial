# CPMA - Cliente de Reconhecimento Facial com Visualização de Detalhes

Aplicação Python para reconhecimento facial integrada com o banco de dados `penas_alternativas.db`, exibindo informações detalhadas do usuário após reconhecimento bem-sucedido.

## 📋 Requisitos

- Python 3.8+
- Webcam funcionando
- Banco de dados `penas_alternativas.db` (SQLite)

## 📦 Instalação

```bash
# Instalar dependências
pip install customtkinter opencv-python deepface numpy pillow

# Ou usando requirements
pip install -r requirements/requirements_client.txt
```

## 🚀 Uso

### Execução Básica

```bash
python3 run_penas_client.py
```

O script procura automaticamente o banco `penas_alternativas.db` no diretório atual.

### Especificar Caminho do Banco

```bash
python3 run_penas_client.py --db /caminho/para/penas_alternativas.db
```

## 🎯 Funcionalidades

### 1. Reconhecimento Facial
- Captura de vídeo em tempo real com máscara oval
- Verificação facial contra banco de dados
- Indicadores visuais de status:
  - ⚪ Cinza: Aguardando
  - 🟡 Amarelo: Processando
  - 🟢 Verde: Acesso liberado
  - 🔴 Vermelho: Acesso negado

### 2. Visualização de Detalhes
Após reconhecimento bem-sucedido, exibe:
- **Informações Pessoais**: Nome, CPF, data de nascimento, código
- **Endereço**: Endereço completo, bairro, cidade, UF, nacionalidade
- **Registros de Trabalho**: Tabela com data, horas cumpridas, horas restantes, instituição
- **Botões de Ação**: Imprimir, Editar, Voltar

## 📁 Estrutura de Arquivos Essenciais

```
DeltaGo-Reconhecimento-Facial/
├── run_penas_client.py              # Script de execução
├── penas_alternativas.db            # Banco de dados
│
└── src/
    ├── client/
    │   ├── penas_facial_client.py   # Aplicação principal
    │   ├── detail_view.py           # Visualização de detalhes
    │   ├── db_utils.py              # Utilitários de BD
    │   └── widgets/
    │       └── oval_video_frame.py  # Widget de vídeo
    │
    ├── shared/
    │   └── config.py                # Configurações
    │
    └── server/
        └── utils.py                 # Funções de reconhecimento
```

## 🔧 Configuração

As configurações principais estão em `src/shared/config.py`:

- `CAMERA_INDEX`: Índice da câmera (padrão: 0)
- `FACE_RECOGNITION_MODEL`: Modelo de reconhecimento (padrão: "Facenet")
- `FACE_RECOGNITION_THRESHOLD`: Threshold de distância (padrão: 12.0)

## 📊 Banco de Dados

O aplicativo espera um banco SQLite com as seguintes tabelas:

- `Usuario`: Informações do usuário
- `DadosFaciais`: Embeddings faciais (JSON)
- `Pena`: Informações de penas
- `RegistroDeTrabalho`: Registros de trabalho
- `Instituicao`: Instituições

## 🐛 Solução de Problemas

### Erro: "Database not found"
- Verifique se o arquivo `penas_alternativas.db` existe
- Use o caminho absoluto com `--db`

### Erro: "Face could not be detected"
- Posicione-se melhor em frente à câmera
- Certifique-se de que há iluminação adequada
- Verifique se a câmera está funcionando

### Erro: "ModuleNotFoundError"
- Instale as dependências: `pip install -r requirements/requirements_client.txt`

## 📝 Notas

- O aplicativo suporta diferentes dimensões de embeddings (66d, 128d, etc.)
- Os registros de trabalho são calculados automaticamente com horas cumpridas e restantes
- A visualização de detalhes corresponde ao layout do Java FXML

