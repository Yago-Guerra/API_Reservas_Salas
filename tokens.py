#$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
#uvicorn main:app --reload

import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import HTTPException, status

ALGORITMO = "HS256"
EXPIRACAO_MINUTOS = 30


def _chave_secreta() -> str:
    chave = os.getenv("SECRET_KEY")
    if not chave:
        raise RuntimeError("Variável de ambiente SECRET_KEY não definida")
    return chave


def criar_token(username: str) -> str:
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "iat": agora,
        "exp": agora + timedelta(minutes=EXPIRACAO_MINUTOS),
    }
    return jwt.encode(payload, _chave_secreta(), algorithm=ALGORITMO)


def validar_token(token: str) -> str:
    try:
        payload = jwt.decode(
            token,
            _chave_secreta(),
            algorithms=[ALGORITMO],
            options={"require": ["sub", "exp"]},
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload["sub"]
