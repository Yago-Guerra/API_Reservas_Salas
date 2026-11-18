from fastapi import FastAPI
from sqlalchemy import select
from database import SessionLocal
from models import Sala

app = FastAPI()

@app.get("/")
def teste():
    return {"msg": "API Funcionando e rodando"}


@app.get("/salas")
def listar_salas():
    with SessionLocal() as sessao:
        salas = sessao.scalars(select(Sala)).all()
        return salas