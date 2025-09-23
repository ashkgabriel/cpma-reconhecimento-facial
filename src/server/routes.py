from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
import logging

from .models import FacialRecord, SessionLocal
from .utils import (
    preprocess_image, 
    get_face_embedding, 
    serialize_embedding,
    deserialize_embedding,
    calculate_similarity
)
from src.shared.config import Config

router = APIRouter()
logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register")
async def register_user(
    name: str = Form(...),
    person_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Registra um novo usuário no sistema"""
    logger.info(f"Tentativa de registro: {name} (ID: {person_id})")
    
    # Verificar se usuário já existe
    if db.query(FacialRecord).filter(FacialRecord.person_id == person_id).first():
        raise HTTPException(status_code=400, detail="Usuário já cadastrado.")
    
    # Processar imagem
    try:
        image_data = await file.read()
        img = preprocess_image(image_data)
        embedding = get_face_embedding(img)
        embedding_bytes = serialize_embedding(embedding)
    except Exception as e:
        logger.error(f"Erro no processamento da imagem: {e}")
        raise HTTPException(status_code=400, detail=f"Erro ao processar imagem: {str(e)}")
    
    # Salvar no banco
    try:
        new_user = FacialRecord(
            name=name, 
            person_id=person_id, 
            embedding=embedding_bytes
        )
        db.add(new_user)
        db.commit()
        logger.info(f"Usuário {name} registrado com sucesso")
        
        return {
            "status": "success", 
            "message": f"Usuário {name} cadastrado com sucesso"
        }
    except Exception as e:
        db.rollback()
        logger.error(f"Erro ao salvar no banco: {e}")
        raise HTTPException(status_code=500, detail="Erro interno do servidor")

@router.post("/verify")
async def verify_face(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Verifica se uma face corresponde a algum usuário registrado"""
    logger.info("Iniciando verificação facial")
    
    # Obter todos os usuários
    all_users = db.query(FacialRecord).all()
    if not all_users:
        raise HTTPException(status_code=404, detail="Nenhum usuário cadastrado")
    
    # Processar imagem de entrada
    try:
        image_data = await file.read()
        img = preprocess_image(image_data)
        target_embedding = get_face_embedding(img)
    except Exception as e:
        logger.error(f"Erro no processamento da imagem: {e}")
        raise HTTPException(status_code=400, detail=f"Erro ao analisar imagem: {str(e)}")
    
    # Buscar melhor correspondência
    best_match = None
    best_distance = float("inf")
    
    for user in all_users:
        stored_embedding = deserialize_embedding(user.embedding)
        distance = calculate_similarity(target_embedding, stored_embedding)
        
        if distance < best_distance:
            best_distance = distance
            best_match = user
    
    # Verificar se está dentro do threshold
    if best_match and best_distance < Config.FACE_RECOGNITION_THRESHOLD:
        logger.info(f"Acesso liberado para: {best_match.name}")
        return {
            "access": True,
            "user": {
                "name": best_match.name,
                "person_id": best_match.person_id
            },
            "distance": best_distance
        }
    
    logger.info("Acesso negado - rosto não reconhecido")
    return {
        "access": False,
        "reason": "Rosto não reconhecido",
        "distance": best_distance if best_distance != float("inf") else -1
    }

@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    """Lista todos os usuários registrados"""
    users = db.query(FacialRecord).all()
    return [
        {
            "id": user.id,
            "name": user.name,
            "person_id": user.person_id
        } for user in users
    ]

@router.delete("/users/{person_id}")
def delete_user(person_id: str, db: Session = Depends(get_db)):
    """Remove um usuário do sistema"""
    user = db.query(FacialRecord).filter(FacialRecord.person_id == person_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    db.delete(user)
    db.commit()
    logger.info(f"Usuário {user.name} (ID: {person_id}) removido")
    
    return {
        "status": "success", 
        "message": f"Usuário {user.name} removido com sucesso"
    }

@router.get("/health")
def health_check():
    """Endpoint de health check"""
    return {"status": "healthy", "service": "facial-recognition-api"}