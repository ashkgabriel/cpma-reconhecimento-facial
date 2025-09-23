import os

class Config:
    """Configurações compartilhadas entre cliente e servidor"""
    
    # Servidor
    SERVER_HOST = os.getenv("SERVER_HOST", "localhost")
    SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
    
    # Banco de dados
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./access.db")
    
    # Reconhecimento facial
    FACE_RECOGNITION_THRESHOLD = float(os.getenv("FACE_THRESHOLD", "10.0"))
    FACE_RECOGNITION_MODEL = os.getenv("FACE_MODEL", "Facenet")
    
    # Cliente
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "1"))
    WINDOW_TITLE = "Sistema de Acesso por Reconhecimento Facial"
    
    @classmethod
    def get_server_url(cls):
        return f"http://{cls.SERVER_HOST}:{cls.SERVER_PORT}/api/v1"