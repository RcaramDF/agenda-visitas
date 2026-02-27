from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class Admin(Base):
    __tablename__ = "admin"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Formulario(Base):
    __tablename__ = "formularios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(200), nullable=False)
    descricao = Column(Text, nullable=True)
    versao = Column(String(50), nullable=False, default="1.0")
    status = Column(Boolean, default=True)
    data_criacao = Column(DateTime, default=datetime.utcnow)

    campos = relationship("Campo", back_populates="formulario", cascade="all, delete-orphan")
    respostas = relationship("Resposta", back_populates="formulario", cascade="all, delete-orphan")


class Campo(Base):
    __tablename__ = "campos"

    id = Column(Integer, primary_key=True, index=True)
    formulario_id = Column(Integer, ForeignKey("formularios.id", ondelete="CASCADE"), nullable=False)
    label = Column(String(200), nullable=False)
    tipo = Column(String(50), nullable=False)
    obrigatorio = Column(Boolean, default=False)
    ordem = Column(Integer, default=0)
    opcoes_json = Column(Text, nullable=True)

    formulario = relationship("Formulario", back_populates="campos")


class Resposta(Base):
    __tablename__ = "respostas"

    id = Column(Integer, primary_key=True, index=True)
    formulario_id = Column(Integer, ForeignKey("formularios.id", ondelete="CASCADE"), nullable=False)
    solicitante = Column(String(200), nullable=False)
    protocolo = Column(String(50), unique=True, nullable=False, index=True)
    data_resposta = Column(DateTime, default=datetime.utcnow)

    formulario = relationship("Formulario", back_populates="respostas")
    detalhes = relationship("RespostaDetalhe", back_populates="resposta", cascade="all, delete-orphan")


class RespostaDetalhe(Base):
    __tablename__ = "respostas_detalhes"

    id = Column(Integer, primary_key=True, index=True)
    resposta_id = Column(Integer, ForeignKey("respostas.id", ondelete="CASCADE"), nullable=False)
    campo_id = Column(Integer, ForeignKey("campos.id", ondelete="SET NULL"), nullable=True)
    valor = Column(Text, nullable=True)

    resposta = relationship("Resposta", back_populates="detalhes")
    campo = relationship("Campo")
