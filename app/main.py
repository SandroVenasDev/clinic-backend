from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse 

# Importações internas
from app.database import engine, Base, get_db
from app.auth import create_access_token, authenticate_user, create_admin_if_not_exists
from app.routers import pacientes, medicos, consultorios, consultas, usuarios, procedures


# ==========================================================
# INICIALIZAÇÃO E SETUP DO BANCO DE DADOS
# ==========================================================
Base.metadata.create_all(bind=engine)

try:
    db = next(get_db())
    create_admin_if_not_exists(db)
    db.close()
except Exception as e:
    print(f"Erro na inicialização do DB/Admin: {e}")


# ==========================================================
# CONFIGURAÇÃO DO FASTAPI
# ==========================================================
app = FastAPI(
    title="Sistema de Gestão de Clínicas",
    description="Backend com autenticação JWT e rotas modulares.",
    version="1.0.0"
)

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================================
# ROTAS PRINCIPAIS (FRONTEND E AUTENTICAÇÃO)
# ==========================================================

# ROTA RAIZ: Serve o frontend.html
@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse("frontend.html") 


@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Endpoint público de login, retorna o token JWT."""
    user = authenticate_user(db, form_data.username, form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos"
        )

    access_token = create_access_token({"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


# ==========================================================
# INCLUSÃO DE ROTAS MODULARES (COM PREFIXOS)
# ==========================================================

app.include_router(usuarios.router, prefix="/users", tags=["Usuários"]) 
app.include_router(pacientes.router, prefix="/patients", tags=["Pacientes"]) 
app.include_router(medicos.router, prefix="/doctors", tags=["Médicos"])
app.include_router(consultorios.router, prefix="/offices", tags=["Consultórios"])
app.include_router(consultas.router, prefix="/attendances", tags=["Atendimentos"])
app.include_router(procedures.router, prefix="/procedures", tags=["Procedimentos"])