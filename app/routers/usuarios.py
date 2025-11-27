from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserOut, UserUpdate 
from app.crud import CRUDBase
from app.deps import get_current_user, get_admin_user
from app.auth import get_password_hash 

router = APIRouter(tags=["Usuários"]) 
crud_user = CRUDBase[User, UserCreate, UserUpdate](User)

@router.get("/", response_model=List[UserOut], dependencies=[Depends(get_admin_user)])
def listar(db: Session = Depends(get_db)):
    return crud_user.get_multi(db)

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserOut, dependencies=[Depends(get_admin_user)])
def criar(data: UserCreate, db: Session = Depends(get_db)):
    
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este e-mail já está cadastrado."
        )

    # CRUCIAL: Gerar o hash da senha
    hashed_password = get_password_hash(data.password)
    
    user_data = data.model_dump(exclude={"password"})
    
    # TRATAMENTO DO CAMPO TYPE
    user_type = user_data.get('type')
    if user_type == 'Padrão':
        user_data['type'] = 'normal'
    
    db_user = User(
        **user_data, 
        password=hashed_password # Salvar a senha com hash
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user