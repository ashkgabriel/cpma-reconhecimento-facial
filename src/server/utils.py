import cv2
import numpy as np
import json
import logging
from deepface import DeepFace
from scipy.spatial.distance import euclidean

from src.shared.config import Config

logger = logging.getLogger(__name__)

def preprocess_image(image_data: bytes) -> np.ndarray:
    """Processa dados de imagem bytes para array numpy"""
    try:
        img_np = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(img_np, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Não foi possível decodificar a imagem")
        return img
    except Exception as e:
        logger.error(f"Erro no pré-processamento da imagem: {e}")
        raise

def get_face_embedding(image: np.ndarray, target_dimension: int = None, enforce_detection: bool = True) -> list:
    """Extrai embedding facial da imagem"""
    try:
        result = DeepFace.represent(
            image, 
            model_name=Config.FACE_RECOGNITION_MODEL,
            enforce_detection=enforce_detection
        )
        embedding = result[0]['embedding']
        
        if target_dimension is not None and len(embedding) > target_dimension:
            logger.info(f"Reduzindo embedding de {len(embedding)} para {target_dimension} dimensões")
            embedding = embedding[:target_dimension]
        elif target_dimension is not None and len(embedding) < target_dimension:
            logger.warning(f"Embedding tem {len(embedding)} dimensões, mas target é {target_dimension}. Não é possível aumentar.")
        
        return embedding
    except Exception as e:
        logger.error(f"Erro na extração de embedding: {e}")
        raise

def serialize_embedding(embedding: list) -> bytes:
    """Serializa embedding para armazenamento no banco"""
    return json.dumps(embedding).encode()

def deserialize_embedding(embedding_bytes: bytes) -> list:
    """Desserializa embedding do banco de dados"""
    return json.loads(embedding_bytes.decode())

def calculate_similarity(embedding1: list, embedding2: list, auto_adjust: bool = True) -> float:
    """
    Calcula distância euclidiana entre dois embeddings.
    
    Para Facenet, valores de referência:
    - 0 - 10: Mesma pessoa (alta confiança)
    - 10 - 15: Zona limítrofe (pode ser a mesma pessoa)
    - 15+: Pessoas diferentes
    
    Teste real: 50cm de distância = 10.31
    """
    emb1 = np.array(embedding1, dtype=np.float64)
    emb2 = np.array(embedding2, dtype=np.float64)
    
    if emb1.shape != emb2.shape:
        if auto_adjust:
            min_dim = min(len(emb1), len(emb2))
            logger.info(f"Ajustando dimensões: {len(emb1)} e {len(emb2)} → {min_dim}")
            emb1 = emb1[:min_dim]
            emb2 = emb2[:min_dim]
        else:
            raise ValueError(f"Dimensões incompatíveis: {emb1.shape} vs {emb2.shape}")
    
    return euclidean(emb1, emb2)