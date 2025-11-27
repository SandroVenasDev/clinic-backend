from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Procedure
from app.schemas import ProcedureCreate, ProcedureOut
from app.crud import CRUDBase
from app.deps import get_current_user, get_admin_user 

router = APIRouter(tags=["Procedimentos"])
crud_procedure = CRUDBase[Procedure, ProcedureCreate, ProcedureCreate](Procedure)

# LISTAR PROCEDIMENTOS (Acesso para todos os usuários logados)
@router.get("/", response_model=List[ProcedureOut], dependencies=[Depends(get_current_user)])
def listar(db: Session = Depends(get_db)):
    return crud_procedure.get_multi(db)

# CRIAR PROCEDIMENTO (Acesso apenas para Administradores)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ProcedureOut, dependencies=[Depends(get_admin_user)])
def criar(data: ProcedureCreate, db: Session = Depends(get_db)):
    return crud_procedure.create(db, data)

# OBTER PROCEDIMENTO (Acesso para todos os usuários logados)
@router.get("/{id}", response_model=ProcedureOut, dependencies=[Depends(get_current_user)])
def obter(id: int, db: Session = Depends(get_db)):
    p = crud_procedure.get(db, id)
    if not p:
        raise HTTPException(status_code=404, detail="Procedimento não encontrado")
    return p

# ATUALIZAR PROCEDIMENTO (Acesso apenas para Administradores)
@router.put("/{id}", response_model=ProcedureOut, dependencies=[Depends(get_admin_user)])
def atualizar(id: int, data: ProcedureCreate, db: Session = Depends(get_db)):
    p = crud_procedure.get(db, id)
    if not p:
        raise HTTPException(status_code=404, detail="Procedimento não encontrado")
    return crud_procedure.update(db, p, data)

# REMOVER PROCEDIMENTO (Acesso apenas para Administradores)
@router.delete("/{id}", dependencies=[Depends(get_admin_user)])
def remover(id: int, db: Session = Depends(get_db)):
    p = crud_procedure.get(db, id)
    if not p:
        raise HTTPException(status_code=404, detail="Procedimento não encontrado")
    crud_procedure.remove(db, id)
    return {"msg": "Removido com sucesso"}