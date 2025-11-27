from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Attendance, Procedure
from app.schemas import AttendanceIn, AttendanceOut
from app.deps import get_current_user
from app.crud import CRUDBase

router = APIRouter()
crud = CRUDBase[Attendance, AttendanceIn, AttendanceIn](Attendance)

@router.get("/", response_model=List[AttendanceOut])
def listar(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return crud.get_multi(db)

@router.post("/", response_model=AttendanceOut)
def criar(data: AttendanceIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    procs = db.query(Procedure).filter(Procedure.id.in_(data.procedure_ids)).all()
    if len(procs) != len(data.procedure_ids):
        raise HTTPException(status_code=400, detail="Procedimentos inválidos")

    total = sum(p.price_plan if data.type == 'plan' else p.price_private for p in procs)

    db_obj = Attendance(
        datetime=data.datetime,
        patient_id=data.patient_id,
        type=data.type,
        plan_number=data.plan_number,
        user_id=user.id,
        total_value=total
    )
    db_obj.procedures = procs
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj