from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
from sqlalchemy import Column, Integer, String
from database import Base


class Ilha(Base):
    __tablename__ = "ilhas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, unique=True, nullable=False)

    distritos = relationship("Distrito", back_populates="ilha")


class Distrito(Base):
    __tablename__ = "distritos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    ilha_id = Column(Integer, ForeignKey("ilhas.id"))

    ilha = relationship("Ilha", back_populates="distritos")
    localidades = relationship("Localidade", back_populates="distrito")


class Localidade(Base):
    __tablename__ = "localidades"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    distrito_id = Column(Integer, ForeignKey("distritos.id"))

    distrito = relationship("Distrito", back_populates="localidades")
    alertas = relationship("Alerta", back_populates="localidade")


class Alerta(Base):
    __tablename__ = "alertas"

    id = Column(Integer, primary_key=True, index=True)
    localidade_id = Column(Integer, ForeignKey("localidades.id"))
    status = Column(String, default="Sem energia")  # "Sem energia" ou "Com energia"
    data_criacao = Column(DateTime, default=datetime.utcnow)

    localidade = relationship("Localidade", back_populates="alertas")

# MODELO DE ADMINISTRADOR

class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    nome_completo = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    funcao = Column(String, nullable=False)
    bi = Column(String, unique=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)