import os
import json
import sys


class Config:
    """Configurações compartilhadas entre cliente e servidor"""

    WINDOW_TITLE = "Delta-Go"
    APP_VERSION = "6.1"
    # Servidor
    SERVER_HOST = os.getenv("SERVER_HOST", "localhost")
    SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
    
    # Banco de dados
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./access.db")
    
    # Tipo de banco de dados: 'sqlite' ou 'sqlserver'
    DB_TYPE = os.getenv("DB_TYPE", "sqlite")
    
    # Configurações SQL Server (usado apenas se DB_TYPE == 'sqlserver')
    DB_SERVER = os.getenv("DB_SERVER", "localhost")
    DB_NAME = os.getenv("DB_NAME", "penas_alternativas")
    DB_USER = os.getenv("DB_USER", "")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_PORT = int(os.getenv("DB_PORT", "1433"))
    
    # Caminho do banco SQLite (usado apenas se DB_TYPE == 'sqlite')
    SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "penas_alternativas.db")

    # Reconhecimento facial
    # Para Facenet com distância euclidiana:
    # 0-10: Mesma pessoa | 10-15: Zona limítrofe | 15+: Pessoas diferentes
    # Threshold ajustado com base em teste real: 50cm = 10.31
    FACE_RECOGNITION_THRESHOLD = float(os.getenv("FACE_THRESHOLD", "12.0"))
    FACE_RECOGNITION_MODEL = os.getenv("FACE_MODEL", "Facenet")
    
    # Cliente
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", "0"))
    WINDOW_TITLE = "Sistema de Acesso por Reconhecimento Facial"

    VERIFICATION_COOLDOWN = 3  # segundos
    AUTO_VERIFICATION = True

    @classmethod
    def _load_app_config(cls):
        """Carrega configurações do arquivo app_config.json"""
        if getattr(sys, 'frozen', False):
            executable_path = os.path.abspath(sys.executable)
            config_dir = os.path.dirname(executable_path)
        else:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            config_dir = os.path.dirname(os.path.dirname(script_dir))
        
        config_path = os.path.join(config_dir, 'app_config.json')
        
        if not os.path.exists(config_path):
            return {}
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    
    @classmethod
    def get_auto_verification(cls):
        """Retorna se a verificação automática está ativada"""
        app_config = cls._load_app_config()
        return app_config.get('auto_verification', cls.AUTO_VERIFICATION)
    
    @classmethod
    def get_verification_cooldown(cls):
        """Retorna o cooldown de verificação"""
        app_config = cls._load_app_config()
        return app_config.get('verification_cooldown', cls.VERIFICATION_COOLDOWN)
    
    @classmethod
    def get_app_config(cls):
        """Retorna a configuração completa do app"""
        return cls._load_app_config()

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