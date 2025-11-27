from sqlalchemy import Column, Integer, String, Date, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.database import Base 
from datetime import datetime

# ============================================================
# ADDRESS MODEL
# ============================================================

class Address(Base):
    __tablename__ = "addresses"
    id = Column(Integer, primary_key=True, index=True)
    state = Column(String)
    city = Column(String)
    district = Column(String)
    cep = Column(String)
    street = Column(String)
    number = Column(String)

    patient = relationship("Patient", back_populates="address", uselist=False)

# ============================================================
# PATIENT MODEL
# ============================================================

class Patient(Base):
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    cpf = Column(String, unique=True, index=True)
    name = Column(String)
    email = Column(String, unique=True)
    phone = Column(String)
    birth_date = Column(Date)
    
    # CORREÇÃO: Permite registro sem endereço
    address_id = Column(Integer, ForeignKey("addresses.id"), nullable=True) 
    
    address = relationship("Address", back_populates="patient")
    attendances = relationship("Attendance", back_populates="patient")

# ============================================================
# USER MODEL
# ============================================================

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    password = Column(String)
    type = Column(String, default="normal")
    is_active = Column(Boolean, default=True)

# ============================================================
# PROCEDURE MODEL
# ============================================================

class Procedure(Base):
    __tablename__ = "procedures"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String, nullable=True)
    price_plan = Column(Float)
    price_private = Column(Float)
    
    attendances = relationship("Attendance", secondary="attendance_procedures", back_populates="procedures")

# ============================================================
# DOCTOR MODEL
# ============================================================
class Doctor(Base):
    __tablename__ = "doctors"
    
    id = Column(Integer, primary_key=True, index=True)
    crm = Column(String, unique=True, index=True)
    name = Column(String)
    specialty = Column(String)

# ============================================================
# OFFICE MODEL
# ============================================================
class Office(Base):
    __tablename__ = "offices"
    
    id = Column(Integer, primary_key=True, index=True)
    number = Column(String, unique=True)
    floor = Column(Integer)
    description = Column(String, nullable=True)


# ============================================================
# ATTENDANCE (CONSULTA) MODEL
# ============================================================

class Attendance(Base):
    __tablename__ = "attendances"
    
    id = Column(Integer, primary_key=True, index=True)
    datetime = Column(DateTime)
    type = Column(String) 
    plan_number = Column(String, nullable=True)
    total_value = Column(Float, default=0.0) 

    patient_id = Column(Integer, ForeignKey("patients.id"))
    user_id = Column(Integer, ForeignKey("users.id")) 

    patient = relationship("Patient", back_populates="attendances")
    user = relationship("User") 
    procedures = relationship("Procedure", secondary="attendance_procedures", back_populates="attendances")


# ============================================================
# ATTENDANCE PROCEDURE ASSOCIATION (Many-to-Many)
# ============================================================

class AttendanceProcedure(Base):
    __tablename__ = "attendance_procedures"
    
    attendance_id = Column(Integer, ForeignKey("attendances.id"), primary_key=True)
    procedure_id = Column(Integer, ForeignKey("procedures.id"), primary_key=True)