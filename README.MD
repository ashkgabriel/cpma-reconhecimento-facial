# 🔒 Sistema de Reconhecimento Facial - Delta Go

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104%2B-green)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.2%2B-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

Sistema moderno de controle de acesso via reconhecimento facial com interface elegante e API RESTful. Desenvolvido para proporcionar uma experiência intuitiva e segura na identificação de usuários.

---

## ✨ Funcionalidades Principais

### 🎯 **Reconhecimento Facial em Tempo Real**
- Captura e análise facial com feedback visual imediato
- Interface oval moderna com bordas coloridas indicativas de status
- Processamento otimizado para alta performance

### 👤 **Gestão de Usuários**
- Registro facial simples e intuitivo
- Banco de dados seguro com embeddings faciais
- Listagem e remoção de usuários cadastrados

### 🎨 **Interface Moderna**
- Design dark mode profissional
- Visualização oval elegante da webcam
- Feedback visual com cores de status:
  - 🟡 **Amarelo**: Processando
  - 🟢 **Verde**: Acesso liberado
  - 🔴 **Vermelho**: Acesso negado
  - ⚪ **Cinza**: Aguardando

### 🔧 **API RESTful**
- Endpoints documentados para integração
- Validação robusta de dados
- Tratamento completo de erros

---

## 🚀 Quick Start

### Pré-requisitos
- Python 3.8 ou superior
- Webcam funcionando
- 2GB de RAM livres

### Instalação Rápida (3 minutos)

```bash
# 1. Clone o repositório
git clone https://github.com/douglaswenzel/DeltaGo-Reconhecimento-Facial
recognition.git
cd delta-go-facial-recognition

# 2. Instale as dependências
pip install -r requirements/requirements.txt

# 3. Execute o sistema (dois terminais)

# Terminal 1 - Servidor
python run_server.py

# Terminal 2 - Cliente
python run_client.py
```

---

## 📁 Estrutura do Projeto

```
delta-go-facial-recognition/
├── 📂 src/                          # Código fonte
│   ├── 📂 client/                   # Cliente GUI
│   │   ├── gui.py                   # Interface principal
│   │   ├── facial_client.py         # Lógica do cliente
│   │   └── 📂 widgets/              # Componentes customizados
│   │       └── oval_video_frame.py  # Visualizador oval
│   ├── 📂 server/                   # Servidor API
│   │   ├── main.py                  # Aplicação FastAPI
│   │   ├── routes.py                # Endpoints da API
│   │   ├── models.py                # Modelos de dados
│   │   └── utils.py                 # Utilitários
│   └── 📂 shared/                   # Configurações compartilhadas
│       └── config.py                # Configurações
├── 📂 scripts/                      # Scripts de automação
├── 📂 requirements/                 # Dependências
└── 🚀 run_server.py                 # Iniciar servidor
└── 🚀 run_client.py                 # Iniciar cliente
```

---

## 🎮 Como Usar

### 1. **Iniciar o Sistema**
```bash
# Terminal 1 - Servidor API
python run_server.py

# Terminal 2 - Interface Gráfica
python run_client.py
```

### 2. **Registrar um Novo Usuário**
1. Clique em **"Registrar Novo Usuário"**
2. Preencha nome e ID único
3. Posicione-se frente à câmera
4. Clique em **"Registrar Rosto"**

### 3. **Verificar Acesso**
1. Clique em **"Verificar Acesso"**
2. Posicione-se frente à câmera
3. Aguarde a análise facial
4. Receba o resultado instantaneamente

---

## 🔌 API Endpoints

### `POST /api/v1/register`
Registra um novo usuário no sistema.

**Body:**
```json
{
  "name": "João Silva",
  "person_id": "12345",
  "file": "imagem.jpg"
}
```

### `POST /api/v1/verify`
Verifica se uma face corresponde a usuários cadastrados.

**Response:**
```json
{
  "access": true,
  "user": {
    "name": "João Silva",
    "person_id": "12345"
  },
  "distance": 8.5
}
```

### `GET /api/v1/users`
Lista todos os usuários cadastrados.

### `DELETE /api/v1/users/{person_id}`
Remove um usuário do sistema.

---

## ⚙️ Configurações

### Variáveis de Ambiente
Crie um arquivo `.env` na raiz do projeto:

```env
# Servidor
SERVER_HOST=localhost
SERVER_PORT=8000

# Banco de Dados
DATABASE_URL=sqlite:///./access.db

# Reconhecimento Facial
FACE_THRESHOLD=10.0
FACE_MODEL=Facenet

# Cliente
CAMERA_INDEX=0
```

### Ajuste de Sensibilidade
Modifique `FACE_THRESHOLD` no arquivo `.env`:
- **Valores baixos** (5-8): Maior segurança, mais falsos negativos
- **Valores altos** (12-15): Menor segurança, mais falsos positivos

---

## 🛠️ Desenvolvimento

### Estrutura de Desenvolvimento
```bash
# 1. Ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 2. Instalação de desenvolvimento
pip install -r requirements/requirements.txt
pip install -r requirements/requirements_dev.txt

# 3. Executar testes
python -m pytest tests/
```

### Adicionando Novos Modelos
O sistema suporta múltiplos modelos do DeepFace. Para alterar:

```python
# No arquivo .env
FACE_MODEL=VGG-Face  # Opções: Facenet, OpenFace, DeepID, etc.
```

---

### Medidas Implementadas
- [x] Validação de entrada robusta
- [x] Armazenamento seguro de embeddings
- [x] Limite de taxa de requisições (opcional)
- [x] Logs de auditoria de acesso

### Recomendações para Produção
1. **Use HTTPS** para comunicação cliente-servidor
2. **Implemente autenticação** JWT para a API
3. **Configure CORS** adequadamente
4. **Use variáveis de ambiente** para dados sensíveis

---

### Logs e Debug
```bash
# Modo verbose
python run_server.py --log-level debug

# Verificar câmeras disponíveis
python -c "import cv2; print([i for i in range(5) if cv2.VideoCapture(i).isOpened()])"
```

---

## 📄 Licença

Distribuído sob licença MIT. Veja `LICENSE` para mais informações.

---

## 👥 Autores

- **Douglas Wenzel** - *Desenvolvimento Full Stack* - [GitHub](https://github.com/seu-usuario)
Claro! Aqui está uma versão aprimorada e mais formal da seção de agradecimentos, mantendo a clareza e respeitando as contribuições individuais e institucionais:

---

## 🙏 Agradecimentos

Gostaria de expressar minha sincera gratidão a todos que contribuíram para o desenvolvimento deste projeto:

* **Profª. Dra. Angelina Melaré** – Mentora do projeto de Iniciação Científica e coordenadora da linha de pesquisa em **Cidades Inteligentes**. Seu conhecimento, orientação e incentivo foram fundamentais para o avanço e qualidade deste trabalho.
  🔗 [LinkedIn](https://br.linkedin.com/in/angelina-melare)

* **Profº Dr. Dilermando Piva Junior** – Professor orientador, por todo o apoio técnico, pedagógico e motivacional ao longo do desenvolvimento da pesquisa.
  🔗 [LinkedIn](https://br.linkedin.com/in/dilermando-piva-jr-4373a765)

* **Faculdade de Tecnologia de Votorantim (FATEC-Votorantim)** – Por oferecer estrutura, suporte acadêmico e a oportunidade de realizar pesquisas aplicadas em áreas inovadoras como cidades inteligentes.
  🔗 [fatecvotorantim.cps.sp.gov.br](https://fatecvotorantim.cps.sp.gov.br)

---

*📅 Última atualização: Setembro 2025 | 🏷️ Versão: 6.1.0 | 🔄 Status: Estável*
