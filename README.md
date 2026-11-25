# API de reservas de salas

## Preparar o banco e criar o administrador inicial

Com o ambiente virtual do projeto ativado e as dependências de `requirements.txt` instaladas:

1. Aplique as migrations: `alembic upgrade head`.
2. Crie o primeiro administrador: `python criar_admin.py`. O script solicita o nome de usuário e a senha sem exibi-la no terminal. A senha precisa ter entre 12 e 256 caracteres e é armazenada como hash. O script recusa a criação se já existir uma conta administradora.
3. Gere uma chave aleatória com `python -c "import secrets; print(secrets.token_urlsafe(48))"` e configure o valor impresso na variável de ambiente `AUTH_SECRET_KEY`. Use a mesma chave em todas as instâncias da API e mantenha-a fora do código e do controle de versão. A chave precisa ter pelo menos 32 bytes.
4. Inicie a API com `uvicorn main:app --reload`, mantendo `AUTH_SECRET_KEY` definida no ambiente do processo.

O banco permanece no arquivo SQLite `salas.db`, conforme `database.py`. A etapa de migrations deve ser executada antes do script de criação do administrador.

## Autenticação

Envie `POST /auth/login` com JSON no formato `{"username":"...","password":"..."}`. A resposta contém um token Bearer válido por 30 minutos. Envie-o no cabeçalho `Authorization: Bearer <token>`. `GET /auth/me` retorna os dados não sigilosos da conta autenticada.

Todas as operações em `/salas` exigem uma conta ativa com permissão de administrador. Não há cadastro público de usuários.
