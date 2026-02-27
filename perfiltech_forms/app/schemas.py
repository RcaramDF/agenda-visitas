from pydantic import BaseModel, Field


class CampoCreate(BaseModel):
    label: str = Field(min_length=1, max_length=200)
    tipo: str
    obrigatorio: bool = False
    ordem: int = 0
    opcoes_json: str | None = None


class FormularioCreate(BaseModel):
    nome: str = Field(min_length=1, max_length=200)
    descricao: str | None = None
    versao: str = "1.0"
    status: bool = True
