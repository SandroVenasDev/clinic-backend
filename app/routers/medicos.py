from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import User
from app.schemas import UserOut
from app.deps import get_current_user

router = APIRouter()

@router.get("/", response_model=List[UserOut])
def listar_medicos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Lista os médicos disponíveis.
    
    Nota: Na arquitetura atual, 'Médicos' são entidades da tabela 'Users'.
    Este endpoint retorna todos os usuários para serem selecionados em formulários
    de atendimento.
    """
    # Se futuramente houver distinção de roles, filtrar aqui:
    # return db.query(User).filter(User.role == 'medico').all()
    
    return db.query(User).all()