# API de Tarefas com FastAPI, Poetry e Docker

Projeto de uma API REST desenvolvida com FastAPI e SQLite, containerizada com Docker e Docker Compose. O Poetry é utilizado para gerenciar as dependências.

## Tecnologias utilizadas

- Python 3.14
- FastAPI
- Uvicorn
- Pydantic
- SQLite
- Poetry
- Docker
- Docker Compose

## Pré-requisitos

- Docker Desktop instalado e em execução.
- Docker Compose disponível.

## Como executar o projeto

1. Clone o repositório:

```bash
git clone https://github.com/joaovdasilvadev-oss/projeto-ebac-back-end-13.git
```

2. Entre na pasta do projeto:

```bash
cd projeto-ebac-back-end-13
```

3. Construa a imagem e inicie o container:

```bash
docker compose up --build -d
```

4. Acesse a documentação interativa da API:

http://127.0.0.1:8000/docs

## Comandos úteis

Visualizar os containers:

```bash
docker compose ps
```

Visualizar os logs:

```bash
docker compose logs -f
```

Parar os containers:

```bash
docker compose down
```

## Desenvolvimento

O Docker Compose utiliza um volume para sincronizar os arquivos locais com o container. Assim, alterações no código são detectadas automaticamente pelo Uvicorn, graças à opção `--reload`.

## Estrutura do projeto

```text
projeto-ebac-back-end-13/
├── app.py
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── pyproject.toml
├── poetry.lock
└── README.md
```