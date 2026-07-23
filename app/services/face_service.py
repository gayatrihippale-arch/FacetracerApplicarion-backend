import json
import numpy as np
import cv2
from typing import List, Optional, Dict, Any

def process_and_extract_encoding(image_bytes: bytes) -> Optional[np.ndarray]:
    """
    Converts image bytes to OpenCV image array and extracts normalized vector features.
    (Integrate InsightFace / dlib / OpenCV DNN embeddings here for production models).
    """
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        return None
    
    # Feature extraction placeholder (Resize and extract mean pixel vector representation)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (64, 64))
    vector = resized.flatten().astype(np.float32)
    
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector = vector / norm
        
    return vector

def search_face_in_database(query_vector: np.ndarray, persons_db_list: list) -> List[Dict[str, Any]]:
    """
    Calculates Cosine Similarity score between query image vector and stored database vectors.
    """
    results = []
    
    for person in persons_db_list:
        if not person.face_encoding:
            continue
            
        try:
            db_vector = np.array(json.loads(person.face_encoding), dtype=np.float32)
            
            # Cosine similarity calculation
            similarity = np.dot(query_vector, db_vector)
            match_score = float(np.clip(similarity * 100, 0, 99.9))
            
            if match_score >= 40.0:  # Threshold limit for candidate matches
                results.append({
                    "id": person.id,
                    "name": person.name,
                    "age": person.age,
                    "gender": person.gender,
                    "last_seen_location": person.last_seen_location,
                    "contact_number": person.contact_number,
                    "match_score": round(match_score, 2),
                    "image_url": person.image_url
                })
        except Exception:
            continue

    # Sort results by highest match score first
    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results