# API de Reservas de Salas

API para cadastro de salas e gerenciamento de reservas, com autenticação de usuários por token JWT.

## Tecnologias

- Python
- FastAPI
- SQLAlchemy
- Alembic
- SQLite
- PyJWT

## Requisitos

- Python 3.10 ou superior
- Git

## Instalação

Clone o repositório e acesse a pasta do projeto:

```bash
git clone https://github.com/Yago-Guerra/API_Reservas_Salas.git
cd API_Reservas_Salas
```

Crie e ative o ambiente virtual:

```bash
python -m venv venv
```

No Windows (PowerShell):

```powershell
venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
source venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Banco de dados

O projeto utiliza um banco SQLite, armazenado no arquivo `salas.db`. Para criar as tabelas, execute as migrations:

```bash
alembic upgrade head
```

Em seguida, crie o administrador inicial. O programa solicita o nome de usuário e a senha, que deve ter no mínimo 12 caracteres:

```bash
python criar_admin.py
```

## Execução

Antes de iniciar a API, é necessário definir a variável de ambiente `SECRET_KEY`, utilizada para assinar os tokens de autenticação. A chave não deve ser incluída no código nem no repositório.

No Windows (PowerShell):

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(48))"
uvicorn main:app --reload
```

No Linux ou macOS:

```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(48))")
uvicorn main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`. A documentação interativa pode ser acessada em `http://127.0.0.1:8000/docs`.

Observação: ao gerar uma nova chave, os tokens emitidos anteriormente deixam de ser válidos, sendo necessário realizar o login novamente.

## Autenticação

O acesso às rotas protegidas é feito por meio de um token JWT. Para obtê-lo, realize o login em `POST /login`. O token é válido por 30 minutos e deve ser enviado no cabeçalho das requisições:

```
Authorization: Bearer <token>
```

## Rotas

| Método | Rota | Descrição | Acesso |
|---|---|---|---|
| GET | `/` | Verifica se a API está em funcionamento | Público |
| POST | `/usuarios` | Cadastra um novo usuário | Público |
| POST | `/login` | Realiza o login e retorna o token | Público |
| GET | `/salas` | Lista as salas | Público |
| GET | `/salas/{id}` | Consulta uma sala | Usuário autenticado |
| POST | `/salas` | Cadastra uma sala | Administrador |
| PUT | `/salas/{id}` | Atualiza uma sala | Administrador |
| DELETE | `/salas/{id}` | Exclui uma sala | Administrador |
| POST | `/reservas` | Cria uma reserva | Usuário autenticado |
| GET | `/reservas` | Lista as reservas do usuário | Usuário autenticado |
| DELETE | `/reservas/{id}` | Cancela uma reserva | Dono da reserva ou administrador |

## Regras de reserva

- A reserva não pode começar em uma data ou horário que já passou.
- A reserva pode ser feita com, no máximo, 90 dias de antecedência.
- O horário de término deve ser posterior ao horário de início.
- Cada reserva pode durar, no máximo, 8 horas.
- Não é permitido reservar uma sala em um horário que coincida, total ou parcialmente, com outra reserva da mesma sala.
- Os horários são considerados no fuso de Brasília (UTC−3).

## Exemplos de requisições

O arquivo `API_Reservas_Salas_Insomnia.yaml` contém uma coleção com exemplos de todas as requisições da API. Para utilizá-la, importe o arquivo no Insomnia. A variável `base_url` já está configurada para `http://127.0.0.1:8000`.
