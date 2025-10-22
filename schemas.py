#schemas.py
from pydantic import BaseModel
from datetime import datetime

# ---------- ILHA ----------
class IlhaBase(BaseModel):
    nome: str

class IlhaCreate(IlhaBase):
    pass

class Ilha(IlhaBase):
    id: int
    class Config:
        orm_mode = True


# ---------- DISTRITO ----------
class DistritoBase(BaseModel):
    nome: str
    ilha_id: int

class DistritoCreate(DistritoBase):
    pass

class Distrito(DistritoBase):
    id: int
    class Config:
        orm_mode = True


# ---------- LOCALIDADE ----------
class LocalidadeBase(BaseModel):
    nome: str
    distrito_id: int

class LocalidadeCreate(LocalidadeBase):
    pass

class Localidade(LocalidadeBase):
    id: int
    class Config:
        orm_mode = True


# ---------- ALERTA ----------
class AlertaBase(BaseModel):
    localidade_id: int
    status: str

class AlertaCreate(AlertaBase):
    pass

class Alerta(AlertaBase):
    id: int
    data_criacao: datetime
    class Config:
        orm_mode = True
