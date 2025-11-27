from pydantic import BaseModel, EmailStr, constr, computed_field, field_validator
from typing import Optional, List, ForwardRef
from datetime import date, datetime
import re 

# Define as referências circulares
ProcedureOut = ForwardRef('ProcedureOut')
UserOut = ForwardRef('UserOut')

# ============================================================
# ADDRESS
# ============================================================
class AddressIn(BaseModel):
    state: str
    city: str
    district: str
    cep: str
    street: str
    number: str


# ============================================================
# PATIENT
# ============================================================

class ResponsibleIn(BaseModel):
    cpf: constr(min_length=11, max_length=14) 
    name: str
    birth_date: date
    email: EmailStr
    phone: str
    
    @field_validator('cpf', mode='before')
    @classmethod
    def clean_cpf(cls, value):
        if isinstance(value, str):
            cleaned_value = re.sub(r'[^0-9]', '', value)
            return cleaned_value
        return value

    @field_validator('birth_date', mode='before')
    @classmethod
    def parse_birth_date(cls, value):
        if isinstance(value, str):
            try:
                return datetime.strptime(value, '%d/%m/%Y').date()
            except ValueError:
                try:
                    return date.fromisoformat(value)
                except ValueError:
                    raise ValueError(f"Formato de data inválido. Esperado DD/MM/AAAA ou YYYY-MM-DD, mas recebeu {value}")
        return value


class PatientBase(BaseModel):
    cpf: constr(min_length=11, max_length=14) 
    name: str
    email: EmailStr
    phone: str
    birth_date: date
    address: Optional[AddressIn] = None 

    @field_validator('cpf', mode='before')
    @classmethod
    def clean_cpf(cls, value):
        if isinstance(value, str):
            cleaned_value = re.sub(r'[^0-9]', '', value)
            return cleaned_value
        return value

    @field_validator('birth_date', mode='before')
    @classmethod
    def parse_birth_date(cls, value):
        if isinstance(value, str):
            try:
                return datetime.strptime(value, '%d/%m/%Y').date()
            except ValueError:
                try:
                    return date.fromisoformat(value)
                except ValueError:
                    raise ValueError(f"Formato de data inválido. Esperado DD/MM/AAAA ou YYYY-MM-DD, mas recebeu {value}")
        return value


class PatientCreate(PatientBase):
    responsible: Optional[ResponsibleIn] = None 

    class Config:
        extra = 'allow' 

class PatientOut(PatientBase):
    id: int
    address_id: Optional[int] = None 
    
    class Config:
        from_attributes = True

class PatientUpdate(BaseModel): 
    cpf: Optional[str] = None
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    birth_date: Optional[date] = None
    address: Optional[AddressIn] = None
    responsible: Optional[ResponsibleIn] = None


# ============================================================
# PROCEDURES
# ============================================================
class ProcedureBase(BaseModel):
    name: str
    description: str
    price_plan: float
    price_private: float

class ProcedureCreate(ProcedureBase):
    pass

class ProcedureOut(ProcedureBase):
    id: int
    price_plan: float = 0.0 
    price_private: float = 0.0

    class Config:
        from_attributes = True


# ============================================================\
# USERS 
# ============================================================
class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    type: str
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    type: Optional[str] = None
    

# ============================================================
# ATTENDANCE
# ============================================================
class AttendanceIn(BaseModel):
    datetime: datetime
    patient_id: int
    procedure_ids: List[int]
    type: str
    plan_number: Optional[str] = None


class AttendanceOut(BaseModel):
    id: int
    datetime: datetime
    patient_id: int
    type: str
    plan_number: Optional[str]
    user_id: int
    total_value: float
    
    @computed_field
    @property
    def procedure_ids(self) -> List[int]:
        return [p.id for p in self.procedures] if hasattr(self, 'procedures') and self.procedures else []

    class Config:
        from_attributes = True

AttendanceOut.model_rebuild()