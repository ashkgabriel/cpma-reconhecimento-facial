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

def get_face_embedding(image: np.ndarray) -> list:
    """Extrai embedding facial da imagem"""
    try:
        result = DeepFace.represent(
            image, 
            model_name=Config.FACE_RECOGNITION_MODEL,
            enforce_detection=True
        )
        return result[0]['embedding']
    except Exception as e:
        logger.error(f"Erro na extração de embedding: {e}")
        raise

def serialize_embedding(embedding: list) -> bytes:
    """Serializa embedding para armazenamento no banco"""
    return json.dumps(embedding).encode()

def deserialize_embedding(embedding_bytes: bytes) -> list:
    """Desserializa embedding do banco de dados"""
    return json.loads(embedding_bytes.decode())

def calculate_similarity(embedding1: list, embedding2: list) -> float:
    """Calcula similaridade entre dois embeddings"""
    return euclidean(embedding1, embedding2)