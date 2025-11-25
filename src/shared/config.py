import os


class Config:

    WINDOW_TITLE = "Delta-Go"
    APP_VERSION = "6.1"
    SERVER_HOST = os.getenv("SERVER_HOST", "localhost")
    SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
    
    DB_TYPE = os.getenv("DB_TYPE", "sqlite")
    
    DB_SERVER = os.getenv("DB_SERVER", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "1433"))
    DB_NAME = os.getenv("DB_NAME", "PENAS_ALTERNATIVAS")
    DB_USER = os.getenv("DB_USER", "SA")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./access.db")
    SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "penas_alternativas.db")

    FACE_RECOGNITION_THRESHOLD = float(os.getenv("FACE_THRESHOLD", "12.0"))
    FACE_RECOGNITION_MODEL = os.getenv("FACE_MODEL", "Facenet")
    
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))
    WINDOW_TITLE = "Sistema de Acesso por Reconhecimento Facial"

    VERIFICATION_COOLDOWN = 3
    AUTO_VERIFICATION = True

    @classmethod
    def get_server_url(cls):
        host = os.getenv("SERVER_HOST", cls.SERVER_HOST)
        port = os.getenv("SERVER_PORT", str(cls.SERVER_PORT))
        return f"http://{host}:{port}/api/v1"

    @classmethod
    def get_camera_index(cls):
        return int(os.getenv("CAMERA_INDEX", cls.CAMERA_INDEX))