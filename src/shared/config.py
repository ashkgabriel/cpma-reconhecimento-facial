import os

class Config:
    """Configurações compartilhadas entre cliente e servidor"""

    WINDOW_TITLE = "Delta-Go"
    APP_VERSION = "6.1"
    # Servidor
    SERVER_HOST = os.getenv("SERVER_HOST", "localhost")
    SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
    
    # Banco de dados
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./access.db")

    FACE_RECOGNITION_THRESHOLD = 0.6
    FACE_RECOGNITION_MODEL = "Facenet"


    # Reconhecimento facial
    FACE_RECOGNITION_THRESHOLD = float(os.getenv("FACE_THRESHOLD", "10.0"))
    FACE_RECOGNITION_MODEL = os.getenv("FACE_MODEL", "Facenet")
    
    # Cliente
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "1"))
    WINDOW_TITLE = "Sistema de Acesso por Reconhecimento Facial"

    VERIFICATION_COOLDOWN = 3  # segundos
    AUTO_VERIFICATION = True

    @classmethod
    def get_server_url(cls):
        """Retorna a URL base do servidor"""
        # Permite override por variável de ambiente
        host = os.getenv("SERVER_HOST", cls.SERVER_HOST)
        port = os.getenv("SERVER_PORT", str(cls.SERVER_PORT))
        return f"http://{host}:{port}/api/v1"

    @classmethod
    def get_camera_index(cls):
        return int(os.getenv("CAMERA_INDEX", cls.CAMERA_INDEX))