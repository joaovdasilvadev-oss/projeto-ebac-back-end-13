from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import Optional
from pathlib import Path
import sqlite3
import secrets

app = FastAPI()

security = HTTPBasic()

USUARIO_CORRETO = "admin"
SENHA_CORRETA = "123456"

# Localização do banco de dados
DATABASE_URL = Path(__file__).resolve().parent / "tarefas.db"


# Modelo das tarefas
class Tarefa(BaseModel):
    nome: str
    descricao: str
    concluida: bool = False


# Criar conexão com o banco de dados
def conectar_banco():
    conexao = sqlite3.connect(DATABASE_URL)
    conexao.row_factory = sqlite3.Row
    return conexao


# Criar a tabela automaticamente
def criar_tabela():
    conexao = conectar_banco()

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            descricao TEXT NOT NULL,
            concluida INTEGER NOT NULL DEFAULT 0
        )
    """)

    conexao.commit()
    conexao.close()


criar_tabela()


# Autenticação básica
def autenticar(credentials: HTTPBasicCredentials = Depends(security)):
    usuario_correto = secrets.compare_digest(
        credentials.username, USUARIO_CORRETO
    )

    senha_correta = secrets.compare_digest(
        credentials.password, SENHA_CORRETA
    )

    if not (usuario_correto and senha_correta):
        raise HTTPException(
            status_code=401,
            detail="Usuário ou senha incorretos!",
            headers={"WWW-Authenticate": "Basic"},
        )

    return credentials.username


# Converter registro do banco em dicionário
def converter_tarefa(tarefa):
    return {
        "id": tarefa["id"],
        "nome": tarefa["nome"],
        "descricao": tarefa["descricao"],
        "concluida": bool(tarefa["concluida"])
    }


# POST - Adicionar tarefa
@app.post("/tarefas")
def adicionar_tarefa(
    tarefa: Tarefa,
    usuario: str = Depends(autenticar)
):
    conexao = conectar_banco()

    cursor = conexao.execute(
        """
        INSERT INTO tarefas (nome, descricao, concluida)
        VALUES (?, ?, ?)
        """,
        (tarefa.nome, tarefa.descricao, int(tarefa.concluida))
    )

    conexao.commit()

    tarefa_salva = conexao.execute(
        "SELECT * FROM tarefas WHERE id = ?",
        (cursor.lastrowid,)
    ).fetchone()

    resultado = converter_tarefa(tarefa_salva)

    conexao.close()

    return {
        "mensagem": "Tarefa adicionada com sucesso!",
        "tarefa": resultado
    }


# GET - Listar tarefas com paginação e ordenação
@app.get("/tarefas")
def listar_tarefas(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1),
    order_by: Optional[str] = None,
    usuario: str = Depends(autenticar)
):
    campos_permitidos = ["nome", "descricao"]

    if order_by is not None and order_by not in campos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Campo de ordenação inválido! Use nome ou descricao."
        )

    conexao = conectar_banco()

    consulta = "SELECT * FROM tarefas"

    if order_by:
        consulta += f" ORDER BY {order_by} COLLATE NOCASE"

    consulta += " LIMIT ? OFFSET ?"

    inicio = (page - 1) * size

    tarefas = conexao.execute(
        consulta,
        (size, inicio)
    ).fetchall()

    resultado = [converter_tarefa(tarefa) for tarefa in tarefas]

    conexao.close()

    return resultado


# PUT - Concluir tarefa
@app.put("/tarefas/{nome}")
def concluir_tarefa(
    nome: str,
    usuario: str = Depends(autenticar)
):
    conexao = conectar_banco()

    tarefa = conexao.execute(
        "SELECT * FROM tarefas WHERE nome = ? LIMIT 1",
        (nome,)
    ).fetchone()

    if tarefa is None:
        conexao.close()
        raise HTTPException(
            status_code=404,
            detail="Tarefa não encontrada!"
        )

    conexao.execute(
        "UPDATE tarefas SET concluida = 1 WHERE id = ?",
        (tarefa["id"],)
    )

    conexao.commit()

    tarefa_atualizada = conexao.execute(
        "SELECT * FROM tarefas WHERE id = ?",
        (tarefa["id"],)
    ).fetchone()

    resultado = converter_tarefa(tarefa_atualizada)

    conexao.close()

    return {
        "mensagem": "Tarefa concluída com sucesso!",
        "tarefa": resultado
    }


# DELETE - Remover tarefa
@app.delete("/tarefas/{nome}")
def remover_tarefa(
    nome: str,
    usuario: str = Depends(autenticar)
):
    conexao = conectar_banco()

    tarefa = conexao.execute(
        "SELECT * FROM tarefas WHERE nome = ? LIMIT 1",
        (nome,)
    ).fetchone()

    if tarefa is None:
        conexao.close()
        raise HTTPException(
            status_code=404,
            detail="Tarefa não encontrada!"
        )

    conexao.execute(
        "DELETE FROM tarefas WHERE id = ?",
        (tarefa["id"],)
    )

    conexao.commit()
    conexao.close()

    return {
        "mensagem": "Tarefa removida com sucesso!"
    }

# Teste de sincronizacao com Docker