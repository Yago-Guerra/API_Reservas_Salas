from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Sala
from schemas import SalaCreate, SalaResponse, SalaUpdate

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

app = FastAPI()

@app.exception_handler(RequestValidationError)
async def tratar_erro_validacao(request, exc):
    erros = []

    for erro in exc.errors():
        erros.append({
            "field": str(erro["loc"][-1]),
            "message": erro["msg"].removeprefix("Value error, ")
        })

    return JSONResponse(
        status_code=422,
        content={
            "status": 422,
            "message": "Erro de validação",
            "errors": erros
        }
    )

@app.exception_handler(StarletteHTTPException)
async def tratar_erro_http(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": exc.status_code,
            "message": exc.detail
        },
        headers=exc.headers
    )


def get_db():
    with SessionLocal() as sessao:
        yield sessao


def buscar_sala_ou_404(sala_id: int, db: Session) -> Sala:
    sala = db.get(Sala, sala_id)
    if sala is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Sala não encontrada")
    return sala


@app.get("/")
def teste():
    return {"msg": "API Funcionando e rodando"}


@app.get("/salas", response_model=list[SalaResponse])
def listar_salas(db: Session = Depends(get_db)):
    return db.scalars(select(Sala)).all()


@app.get("/salas/{sala_id}", response_model=SalaResponse)
def obter_sala(sala_id: int, db: Session = Depends(get_db)):
    return buscar_sala_ou_404(sala_id, db)


@app.post("/salas", response_model=SalaResponse, status_code=status.HTTP_201_CREATED)
def criar_sala(dados: SalaCreate, db: Session = Depends(get_db)):
    sala = Sala(**dados.model_dump())
    db.add(sala)
    db.commit()
    db.refresh(sala)
    return sala


@app.put("/salas/{sala_id}", response_model=SalaResponse)
def atualizar_sala(sala_id: int, dados: SalaUpdate, db: Session = Depends(get_db)):
    sala = buscar_sala_ou_404(sala_id, db)
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(sala, campo, valor)
    db.commit()
    db.refresh(sala)
    return sala


@app.delete("/salas/{sala_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_sala(sala_id: int, db: Session = Depends(get_db)):
    sala = buscar_sala_ou_404(sala_id, db)
    db.delete(sala)
    db.commit()