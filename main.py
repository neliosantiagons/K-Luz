# main.py
from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import models, schemas
from database import SessionLocal, engine

# -------------------------------------------------
# Configurações principais
# -------------------------------------------------
app = FastAPI(title="Kê Luz API", description="API de monitoramento de energia em STP")

# Cria as tabelas no banco de dados
models.Base.metadata.create_all(bind=engine)

# Sessões (necessário para login)
app.add_middleware(SessionMiddleware, secret_key="MINHA_CHAVE_SECRETA_MUDE_AQUI")

# Configura diretórios
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Configura senha e hash
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
CHAVE_DE_REGISTRO = "STP@2025"  # ← chave que o admin deve saber para registrar

# -------------------------------------------------
# Dependência de sessão do banco
# -------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------------------------------------
# Funções auxiliares
# -------------------------------------------------
def autenticar_admin(username: str, password: str, db: Session):
    admin = db.query(models.Admin).filter(models.Admin.username == username).first()
    if admin and pwd_context.verify(password, admin.password_hash):
        return admin
    return None

def usuario_logado(request: Request):
    return request.session.get("usuario")

def login_requerido(request: Request):
    if not usuario_logado(request):
        return False
    return True

# -------------------------------------------------
# ROTA INICIAL (pública)
# -------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    alertas = db.query(models.Alerta).all()
    localidades = db.query(models.Localidade).all()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "alertas": alertas,
        "localidades": localidades
    })

# -------------------------------------------------
# -------------------------------------------------
# ROTAS DE LOGIN / REGISTRO / LOGOUT
# -------------------------------------------------
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    admin = autenticar_admin(username, password, db)
    if not admin:
        return HTMLResponse("<script>alert('Usuário ou senha incorretos!');window.location='/login';</script>")
    request.session["usuario"] = admin.username
    return RedirectResponse(url="/admin", status_code=303)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)

# ----------- NOVA PÁGINA DE REGISTRO COMPLETA -----------
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
def register(
    request: Request,
    nome_completo: str = Form(...),
    email: str = Form(...),
    funcao: str = Form(...),
    bi: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    confirmar_senha: str = Form(...),
    chave: str = Form(...),
    db: Session = Depends(get_db)
):
    # Verifica chave secreta
    if chave != CHAVE_DE_REGISTRO:
        return HTMLResponse("<script>alert('❌ Chave incorreta! Registro negado.');window.location='/register';</script>")

    # Verifica se as senhas coincidem
    if password != confirmar_senha:
        return HTMLResponse("<script>alert('⚠️ As senhas não coincidem!');window.location='/register';</script>")

    # Verifica duplicidade
    if db.query(models.Admin).filter(
        (models.Admin.username == username) | (models.Admin.email == email) | (models.Admin.bi == bi)
    ).first():
        return HTMLResponse("<script>alert('⚠️ Já existe um administrador com esses dados!');window.location='/register';</script>")

    # Cria novo administrador
    novo_admin = models.Admin(
        nome_completo=nome_completo,
        email=email,
        funcao=funcao,
        bi=bi,
        username=username,
        password_hash=pwd_context.hash(password)
    )

    db.add(novo_admin)
    db.commit()

    return HTMLResponse("<script>alert('✅ Administrador cadastrado com sucesso!');window.location='/login';</script>")
# -------------------------------------------------
# ROTAS API (JSON)
# -------------------------------------------------
@app.get("/api")
def raiz():
    return {"mensagem": "API Kê Luz funcionando com sucesso 🚀"}

# ---------------- ROTAS ILHAS ----------------
@app.post("/ilhas/", response_model=schemas.Ilha)
def criar_ilha(ilha: schemas.IlhaCreate, db: Session = Depends(get_db)):
    nova_ilha = models.Ilha(nome=ilha.nome)
    db.add(nova_ilha)
    db.commit()
    db.refresh(nova_ilha)
    return nova_ilha

@app.get("/ilhas/", response_model=list[schemas.Ilha])
def listar_ilhas(db: Session = Depends(get_db)):
    return db.query(models.Ilha).all()

# ---------------- ROTAS DISTRITOS ----------------
@app.post("/distritos/", response_model=schemas.Distrito)
def criar_distrito(distrito: schemas.DistritoCreate, db: Session = Depends(get_db)):
    ilha = db.query(models.Ilha).filter(models.Ilha.id == distrito.ilha_id).first()
    if not ilha:
        raise HTTPException(status_code=404, detail="Ilha não encontrada")
    novo_distrito = models.Distrito(nome=distrito.nome, ilha_id=distrito.ilha_id)
    db.add(novo_distrito)
    db.commit()
    db.refresh(novo_distrito)
    return novo_distrito

@app.get("/distritos/", response_model=list[schemas.Distrito])
def listar_distritos(db: Session = Depends(get_db)):
    return db.query(models.Distrito).all()

# ---------------- ROTAS LOCALIDADES ----------------
@app.post("/localidades/", response_model=schemas.Localidade)
def criar_localidade(localidade: schemas.LocalidadeCreate, db: Session = Depends(get_db)):
    distrito = db.query(models.Distrito).filter(models.Distrito.id == localidade.distrito_id).first()
    if not distrito:
        raise HTTPException(status_code=404, detail="Distrito não encontrado")
    nova_localidade = models.Localidade(nome=localidade.nome, distrito_id=localidade.distrito_id)
    db.add(nova_localidade)
    db.commit()
    db.refresh(nova_localidade)
    return nova_localidade

@app.get("/localidades/", response_model=list[schemas.Localidade])
def listar_localidades(db: Session = Depends(get_db)):
    return db.query(models.Localidade).all()

# -------------------------------------------------
# PAINEL ADMINISTRATIVO (HTML) — protegido por login
# -------------------------------------------------
@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request, db: Session = Depends(get_db)):
    if not login_requerido(request):
        return RedirectResponse(url="/login", status_code=303)
    ilhas = db.query(models.Ilha).all()
    distritos = db.query(models.Distrito).all()
    localidades = db.query(models.Localidade).all()
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "usuario": usuario_logado(request),
        "ilhas": ilhas,
        "distritos": distritos,
        "localidades": localidades
    })

# ---------------- FORMULÁRIOS DO ADMIN ----------------
@app.post("/admin/add_ilha")
def add_ilha(request: Request, nome: str = Form(...), db: Session = Depends(get_db)):
    if not login_requerido(request):
        return RedirectResponse(url="/login", status_code=303)
    nova_ilha = models.Ilha(nome=nome)
    db.add(nova_ilha)
    db.commit()
    return HTMLResponse("<script>alert('Ilha adicionada com sucesso!');window.location='/admin';</script>")

@app.post("/admin/add_distrito")
def add_distrito(request: Request, nome: str = Form(...), ilha_id: int = Form(...), db: Session = Depends(get_db)):
    if not login_requerido(request):
        return RedirectResponse(url="/login", status_code=303)
    novo_distrito = models.Distrito(nome=nome, ilha_id=ilha_id)
    db.add(novo_distrito)
    db.commit()
    return HTMLResponse("<script>alert('Distrito adicionado com sucesso!');window.location='/admin';</script>")

@app.post("/admin/add_localidade")
def add_localidade(request: Request, nome: str = Form(...), distrito_id: int = Form(...), db: Session = Depends(get_db)):
    if not login_requerido(request):
        return RedirectResponse(url="/login", status_code=303)
    nova_localidade = models.Localidade(nome=nome, distrito_id=distrito_id)
    db.add(nova_localidade)
    db.commit()
    return HTMLResponse("<script>alert('Localidade adicionada com sucesso!');window.location='/admin';</script>")

# ---------------- ROTAS ALERTAS ----------------
@app.post("/alertas/", response_model=schemas.Alerta)
def criar_alerta(alerta: schemas.AlertaCreate, db: Session = Depends(get_db)):
    localidade = db.query(models.Localidade).filter(models.Localidade.id == alerta.localidade_id).first()
    if not localidade:
        raise HTTPException(status_code=404, detail="Localidade não encontrada")
    novo_alerta = models.Alerta(localidade_id=alerta.localidade_id, status=alerta.status)
    db.add(novo_alerta)
    db.commit()
    db.refresh(novo_alerta)
    return novo_alerta

@app.get("/alertas/", response_model=list[schemas.Alerta])
def listar_alertas(db: Session = Depends(get_db)):
    return db.query(models.Alerta).all()

# ---------------- PAINEL DE ALERTAS ----------------
@app.get("/alertas_page", response_class=HTMLResponse)
def alerta_page(request: Request, db: Session = Depends(get_db)):
    alertas = db.query(models.Alerta).all()
    localidades = db.query(models.Localidade).all()
    return templates.TemplateResponse("alertas.html", {
        "request": request,
        "alertas": alertas,
        "localidades": localidades
    })

@app.post("/alertas_page/add")
def add_alerta(localidade_id: int = Form(...), status: str = Form(...), db: Session = Depends(get_db)):
    novo = models.Alerta(localidade_id=localidade_id, status=status)
    db.add(novo)
    db.commit()
    return HTMLResponse("<script>alert('Alerta cadastrado com sucesso!');window.location='/alertas_page';</script>")