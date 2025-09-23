from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

from .models import Base, engine
from .routes import router
from src.shared.config import Config

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app() -> FastAPI:
    """Factory function para criar a aplicação FastAPI"""
    app = FastAPI(
        title="Sistema de Reconhecimento Facial",
        description="API para controle de acesso via reconhecimento facial",
        version="1.0.0"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Restrinja em produção
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Incluir rotas
    app.include_router(router, prefix="/api/v1")
    
    # Eventos de startup/shutdown
    @app.on_event("startup")
    async def startup_event():
        logger.info("Iniciando servidor de reconhecimento facial...")
        # Criar tabelas se não existirem
        Base.metadata.create_all(bind=engine)
        logger.info("Tabelas do banco de dados verificadas/criadas")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("Servidor sendo encerrado...")
    
    return app

def run_server():
    """Função para executar o servidor"""
    app = create_app()
    uvicorn.run(
        app,
        host=Config.SERVER_HOST,
        port=Config.SERVER_PORT,
        log_level="info"
    )

if __name__ == "__main__":
    run_server()