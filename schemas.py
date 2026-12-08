from datetime import datetime, timedelta, timezone

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

FUSO_HORARIO = timezone(timedelta(hours=-3))
DURACAO_MAXIMA_HORAS = 8
ANTECEDENCIA_MAXIMA_DIAS = 90


def para_horario_local(valor: datetime) -> datetime:
    if valor.tzinfo is not None:
        valor = valor.astimezone(FUSO_HORARIO).replace(tzinfo=None)
    return valor


class SalaCreate(BaseModel):          # dados para CRIAR
    model_config = ConfigDict(str_strip_whitespace=True)
    nome: str = Field(min_length=1, max_length=100)
    capacidade: int = Field(gt=0)     
    localizacao: str = Field(min_length=1, max_length=100)


class SalaUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    nome: str | None = Field(default=None, min_length=1, max_length=100)
    capacidade: int | None = Field(default=None, gt=0)
    localizacao: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator("nome", "capacidade", "localizacao")
    @classmethod
    def validar_campo(cls, valor):
        if valor is None:
            raise ValueError("O campo não pode ser nulo.")
        return valor


class SalaResponse(BaseModel):        # o que a API DEVOLVE
    model_config = ConfigDict(from_attributes=True)  # permite ler objetos do SQLAlchemy

    id: int
    nome: str
    capacidade: int
    localizacao: str


class UsuarioCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=12, max_length=256)


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str

class LoginRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ReservaCreate(BaseModel):
    sala_id: int = Field(gt=0)
    inicio: datetime
    fim: datetime

    @field_validator("inicio")
    @classmethod
    def validar_inicio(cls, valor: datetime) -> datetime:
        valor = para_horario_local(valor)
        agora = datetime.now(FUSO_HORARIO).replace(tzinfo=None)
        if valor < agora:
            raise ValueError("A reserva não pode começar no passado.")
        if valor > agora + timedelta(days=ANTECEDENCIA_MAXIMA_DIAS):
            raise ValueError(f"A reserva pode ser feita com no máximo {ANTECEDENCIA_MAXIMA_DIAS} dias de antecedência.")
        return valor

    @field_validator("fim")
    @classmethod
    def validar_fim(cls, valor: datetime, info: ValidationInfo) -> datetime:
        valor = para_horario_local(valor)
        inicio = info.data.get("inicio")
        if inicio is None:
            return valor
        if valor <= inicio:
            raise ValueError("O fim da reserva deve ser depois do início.")
        if valor - inicio > timedelta(hours=DURACAO_MAXIMA_HORAS):
            raise ValueError(f"A reserva pode durar no máximo {DURACAO_MAXIMA_HORAS} horas.")
        return valor


class ReservaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sala_id: int
    usuario_id: int
    inicio: datetime
    fim: datetime