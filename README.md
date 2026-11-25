# API de reservas de salas

## Banco de dados e administrador inicial (Semana 16)

Com o ambiente virtual do projeto ativado e as dependências de `requirements.txt` instaladas:

1. Aplique as migrations com `alembic upgrade head`.
2. Crie o administrador inicial com `python criar_admin.py`. O programa solicita o nome de usuário e a senha de forma interativa e recusa criar um segundo administrador inicial.
3. Inicie a API com `uvicorn main:app --reload`.

O banco usa o arquivo SQLite `salas.db`, conforme configurado em `database.py`.

## Cadastro de usuários (Semana 17)

O cadastro é feito por `POST /usuarios`, enviando JSON no formato `{"username":"nome","password":"uma-senha-com-pelo-menos-12-caracteres"}`. A resposta contém somente o identificador e o nome de usuário. Nomes já cadastrados retornam HTTP 409; dados inválidos retornam HTTP 422. A senha é armazenada como hash, e novos usuários não recebem permissão de administrador.

Login, tokens JWT e proteção/autorização de rotas não fazem parte desta etapa.
