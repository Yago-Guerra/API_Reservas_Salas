from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from tokens import validar_token
from passwords import hash_password, verify_password
from tokens import criar_token
from database import SessionLocal
from models import Reserva, Sala, Usuario
from schemas import (
    SalaCreate,
    SalaResponse,
    SalaUpdate,
    UsuarioCreate,
    UsuarioResponse,
    LoginRequest,
    TokenResponse,
    ReservaCreate,
    ReservaResponse,
)


app = FastAPI()

security = HTTPBearer()


@app.exception_handler(RequestValidationError)
async def tratar_erro_validacao(request, exc):
    erros = [
        {
            "field": str(erro["loc"][-1]),
            "message": erro["msg"].removeprefix("Value error, "),
        }
        for erro in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={"status": 422, "message": "Erro de validação", "errors": erros},
    )


@app.exception_handler(StarletteHTTPException)
async def tratar_erro_http(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"status": exc.status_code, "message": exc.detail},
        headers=exc.headers,
    )


def get_db():
    with SessionLocal() as sessao:
        yield sessao

def obter_usuario_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    username = validar_token(credenciais.credentials)

    usuario = db.scalar(
        select(Usuario).where(Usuario.username == username)
    )

    if usuario is None or not usuario.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não autenticado ou inativo",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return usuario

def verificar_admin(
    usuario: Usuario = Depends(obter_usuario_atual),
):
    if not usuario.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso restrito a administradores",
        )

    return usuario


def buscar_sala_ou_404(sala_id: int, db: Session) -> Sala:
    sala = db.get(Sala, sala_id)
    if sala is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Sala não encontrada")
    return sala


@app.get("/")
def teste():
    return {"msg": "API Funcionando e rodando"}


@app.post("/usuarios", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def cadastrar_usuario(dados: UsuarioCreate, db: Session = Depends(get_db)):
    usuario = Usuario(
        username=dados.username,
        senha_hash=hash_password(dados.password),
        is_admin=False,
        is_active=True,
    )
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um usuário com esse nome.",
        ) from None
    db.refresh(usuario)
    return usuario

@app.post("/login", response_model=TokenResponse)
def fazer_login(
    dados: LoginRequest,
    db: Session = Depends(get_db),
):
    usuario = db.scalar(
        select(Usuario).where(Usuario.username == dados.username)
    )

    if usuario is None or not verify_password(
        dados.password, usuario.senha_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not usuario.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo",
        )

    token = criar_token(usuario.username)

    return {
        "access_token": token,
        "token_type": "bearer",
    }

@app.get("/salas", response_model=list[SalaResponse])
def listar_salas(
    db: Session = Depends(get_db),
):
    return db.scalars(select(Sala)).all()

@app.get(
    "/salas/{sala_id}",
    response_model=SalaResponse,
    dependencies=[Depends(obter_usuario_atual)],
)
def obter_sala(
    sala_id: int,
    db: Session = Depends(get_db),
):
    return buscar_sala_ou_404(sala_id, db)

@app.post(
    "/salas",
    response_model=SalaResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verificar_admin)],
)
def criar_sala(
    dados: SalaCreate,
    db: Session = Depends(get_db),
):
    sala = Sala(**dados.model_dump())
    db.add(sala)
    db.commit()
    db.refresh(sala)
    return sala


@app.put(
    "/salas/{sala_id}",
    response_model=SalaResponse,
    dependencies=[Depends(verificar_admin)],
)
def atualizar_sala(
    sala_id: int,
    dados: SalaUpdate,
    db: Session = Depends(get_db),
):
    sala = buscar_sala_ou_404(sala_id, db)
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(sala, campo, valor)
    db.commit()
    db.refresh(sala)
    return sala


@app.delete(
    "/salas/{sala_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(verificar_admin)],
)
def excluir_sala(
    sala_id: int,
    db: Session = Depends(get_db),
):
    sala = buscar_sala_ou_404(sala_id, db)
    db.delete(sala)
    db.commit()


@app.post(
    "/reservas",
    response_model=ReservaResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_reserva(
    dados: ReservaCreate,
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db),
):
    buscar_sala_ou_404(dados.sala_id, db)

    if dados.inicio >= dados.fim:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O horário de término deve ser posterior ao início.",
        )

    conflito = db.scalar(
        select(Reserva).where(
            Reserva.sala_id == dados.sala_id,
            Reserva.inicio < dados.fim,
            Reserva.fim > dados.inicio,
        )
    )

    if conflito:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A sala já possui uma reserva nesse horário.",
        )

    reserva = Reserva(
        sala_id=dados.sala_id,
        usuario_id=usuario.id,
        inicio=dados.inicio,
        fim=dados.fim,
    )
    db.add(reserva)
    db.commit()
    db.refresh(reserva)
    return reserva


@app.get("/reservas", response_model=list[ReservaResponse])
def listar_reservas_do_usuario(
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Reserva)
        .where(Reserva.usuario_id == usuario.id)
        .order_by(Reserva.inicio)
    ).all()


@app.delete(
    "/reservas/{reserva_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def excluir_reserva_do_usuario(
    reserva_id: int,
    usuario: Usuario = Depends(obter_usuario_atual),
    db: Session = Depends(get_db),
):
    reserva = db.get(Reserva, reserva_id)

    if reserva is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Reserva não encontrada",
        )

    if reserva.usuario_id != usuario.id and not usuario.is_admin:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Você não possui permissão para cancelar esta reserva.",
        )

    db.delete(reserva)
    db.commit()
