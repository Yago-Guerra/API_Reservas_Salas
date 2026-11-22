from pydantic import BaseModel, ConfigDict, Field


class SalaCreate(BaseModel):          # dados para CRIAR
    nome: str = Field(min_length=1, max_length=100)
    capacidade: int = Field(gt=0)     
    localizacao: str = Field(min_length=1, max_length=100)


class SalaUpdate(BaseModel):          # dados para ATUALIZAR 
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    capacidade: int | None = Field(default=None, gt=0)
    localizacao: str | None = Field(default=None, min_length=1, max_length=100)


class SalaResponse(BaseModel):        # o que a API DEVOLVE
    model_config = ConfigDict(from_attributes=True)  # permite ler objetos do SQLAlchemy

    id: int
    nome: str
    capacidade: int
    localizacao: str