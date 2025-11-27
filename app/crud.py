from sqlalchemy.orm import Session
from typing import Type, TypeVar, Generic, List, Optional
from pydantic import BaseModel

# Importa modelos e schemas necessários
from app.models import User, Patient
# Importação correta:
from app.schemas import UserCreate, UserUpdate, PatientCreate, PatientUpdate 
from app.auth import get_password_hash 

# Definições de TypeVars
ModelType = TypeVar("ModelType", bound=object)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):

    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(self, db: Session, id: int) -> Optional[ModelType]:
        return db.query(self.model).filter(self.model.id == id).first()

    def get_multi(self, db: Session, skip: int = 0, limit: int = 10) -> List[ModelType]:
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, obj_in: CreateSchemaType) -> ModelType:
        # Usa model_dump() para Pydantic V2
        obj_data = obj_in.model_dump() 
        db_obj = self.model(**obj_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, db_obj: ModelType, obj_in: UpdateSchemaType) -> ModelType:
        # Usa model_dump(exclude_unset=True) para Pydantic V2
        obj_data = obj_in.model_dump(exclude_unset=True) 
        
        for field in obj_data:
            setattr(db_obj, field, obj_data[field])
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, id: int) -> Optional[ModelType]:
        obj = db.query(self.model).filter(self.model.id == id).first()
        if obj:
            db.delete(obj)
            db.commit()
        return obj


# -------------------------- #
# CRUD específico para User
# -------------------------- #

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]): 

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def create(self, db: Session, obj_in: UserCreate) -> User:
        hashed_password = get_password_hash(obj_in.password)
        
        # Cria o objeto User (semelhante a CRUDBase, mas com hash)
        user_data = obj_in.model_dump(exclude={"password"}) 

        db_obj = User(
            **user_data,
            hashed_password=hashed_password,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, db_obj: User, obj_in: UserUpdate) -> User:
        # Usa model_dump(exclude_unset=True) para Pydantic V2
        obj_data = obj_in.model_dump(exclude_unset=True)
        
        if obj_data.get("password"):
            obj_data["hashed_password"] = get_password_hash(obj_data["password"])
            del obj_data["password"] 
            
        # Usa o método update genérico (ModelType é User)
        # Atenção: Passamos o dicionário atualizado para UserUpdate para garantir
        # a compatibilidade com a assinatura do super().update()
        return super().update(db, db_obj, UserUpdate(**obj_data))


crud_user = CRUDUser(User)