from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user

from app.models import User # CORREÇÃO: Removido 'UserType'

def get_logged_in_user(user: User = Depends(get_current_user)) -> User:
    return user

def get_admin_user(user: User = Depends(get_current_user)) -> User:
    if user.type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso não autorizado. Apenas administradores podem acessar este recurso."
        )
    return user

get_current_user = get_logged_in_user