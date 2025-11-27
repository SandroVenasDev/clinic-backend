from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Patient, Address
from app.schemas import PatientCreate, PatientUpdate, PatientOut 
from app.crud import CRUDBase
from app.deps import get_current_user

router = APIRouter(tags=["Pacientes"]) 
crud_patient = CRUDBase[Patient, PatientCreate, PatientUpdate](Patient)

@router.get("/", response_model=List[PatientOut])
def listar(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return crud_patient.get_multi(db)

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PatientOut)
def criar(data: PatientCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    
    address_id = None
    
    if data.address:
        address_data = data.address.model_dump()
        db_address = Address(**address_data)
        db.add(db_address)
        db.flush() 
        address_id = db_address.id

    patient_data = data.model_dump(exclude={"address", "responsible"})
    
    db_patient = Patient(
        **patient_data, 
        address_id=address_id
    )
    
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

@router.get("/{id}", response_model=PatientOut)
def obter(id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    p = crud_patient.get(db, id)
    if not p: raise HTTPException(status_code=404)
    return p

@router.delete("/{id}")
def remover(id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    crud_patient.remove(db, id)
    return {"msg": "Removido"}