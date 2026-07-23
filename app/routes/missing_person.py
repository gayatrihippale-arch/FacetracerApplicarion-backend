import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.missing_person import MissingPerson
from app.services.face_service import process_and_extract_encoding, search_face_in_database

router = APIRouter(prefix="/missing-person", tags=["Missing Person"])

@router.post("/add", status_code=status.HTTP_201_CREATED)
async def add_missing_person(
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    last_seen_location: str = Form(...),
    contact_number: str = Form(...),
    description: Optional[str] = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    contents = await image.read()
    encoding = process_and_extract_encoding(contents)
    
    encoding_json = json.dumps(encoding.tolist()) if encoding is not None else None

    person = MissingPerson(
        name=name,
        age=age,
        gender=gender,
        last_seen_location=last_seen_location,
        contact_number=contact_number,
        description=description,
        face_encoding=encoding_json,
        image_url=f"/uploads/{image.filename}"
    )
    db.add(person)
    db.commit()
    db.refresh(person)
    
    return {"message": "Missing person case registered successfully", "case_id": person.id}

@router.get("/list")
def list_missing_persons(db: Session = Depends(get_db)):
    records = db.query(MissingPerson).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "age": r.age,
            "gender": r.gender,
            "last_seen_location": r.last_seen_location,
            "contact_number": r.contact_number,
            "description": r.description,
            "registered_at": r.registered_at.isoformat() if r.registered_at else None
        }
        for r in records
    ]

@router.post("/search")
async def search_missing_person(
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    contents = await image.read()
    query_encoding = process_and_extract_encoding(contents)
    
    if query_encoding is None:
        raise HTTPException(status_code=400, detail="No face detected in the scanned image.")

    all_persons = db.query(MissingPerson).all()
    matches = search_face_in_database(query_encoding, all_persons)
    
    return {"status": "success", "matches": matches}