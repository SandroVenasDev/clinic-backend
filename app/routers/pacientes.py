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
    
    # 1. Trata e salva o Address APENAS SE ELE EXISTIR
    if data.address:
        address_data = data.address.model_dump()
        db_address = Address(**address_data)
        db.add(db_address)
        db.flush() 
        address_id = db_address.id

    # 2. Prepara os dados do Patient 
    patient_data = data.model_dump(exclude={"address", "responsible"})
    
    # 3. Cria a instância do Patient no SQLAlchemy
    db_patient = Patient(
        **patient_data, 
        address_id=address_id
    )
    
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

# 🚨 ROTA DE ATUALIZAÇÃO (PUT)
@router.put("/{patient_id}", response_model=PatientOut)
def atualizar(patient_id: int, data: PatientUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # 1. Busca o paciente
    db_patient = crud_patient.get(db, patient_id)
    if not db_patient:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")

    # 2. Atualiza o Endereço (se fornecido)
    if data.address is not None:
        address_data = data.address.model_dump(exclude_unset=True)
        if db_patient.address_id:
            # Atualiza endereço existente
            db_address = db_patient.address
            for key, value in address_data.items():
                setattr(db_address, key, value)
        else:
            # Cria novo endereço se não existia
            db_address = Address(**address_data)
            db.add(db_address)
            db.flush()
            db_patient.address_id = db_address.id

    # 3. Atualiza os dados do Paciente
    patient_update_data = data.model_dump(exclude={"address", "responsible"}, exclude_unset=True)
    
    for key, value in patient_update_data.items():
        setattr(db_patient, key, value)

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