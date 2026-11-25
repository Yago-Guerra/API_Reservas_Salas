"""Cria interativamente a conta administradora inicial (atividade da Semana 16)."""

from getpass import getpass

from sqlalchemy import select

from database import SessionLocal
from models import Usuario
from passwords import hash_password


def main() -> None:
    with SessionLocal() as db:
        if db.scalar(select(Usuario.id).where(Usuario.is_admin.is_(True))) is not None:
            raise SystemExit("Já existe um administrador. Nenhuma conta foi criada.")

        username = input("Nome de usuário do administrador: ").strip()
        if not username or len(username) > 100:
            raise SystemExit("O nome de usuário deve ter entre 1 e 100 caracteres.")
        if db.scalar(select(Usuario.id).where(Usuario.username == username)) is not None:
            raise SystemExit("Esse nome de usuário já está cadastrado.")

        password = getpass("Senha (mínimo de 12 caracteres): ")
        confirmation = getpass("Confirme a senha: ")
        if not 12 <= len(password) <= 256:
            raise SystemExit("A senha precisa ter entre 12 e 256 caracteres.")
        if password != confirmation:
            raise SystemExit("As senhas não coincidem.")

        db.add(
            Usuario(
                username=username,
                senha_hash=hash_password(password),
                is_admin=True,
                is_active=True,
            )
        )
        db.commit()
    print("Administrador inicial criado.")


if __name__ == "__main__":
    main()
