from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import get_current_user

router = APIRouter()

@router.get("/")
def listar_consultorios(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return {"msg": "Listagem de consultórios"}

@router.post("/")
def criar_consultorio(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return {"msg": "Consultório criado"}
