import pytest
from fastapi.testclient import TestClient
import app as tarefas_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    banco_teste = tmp_path / "test.db"

    monkeypatch.setattr(
        tarefas_app,
        "DATABASE_URL",
        banco_teste
    )

    tarefas_app.criar_tabela()

    with TestClient(tarefas_app.app) as cliente:
        yield cliente


def test_autenticacao_invalida(client):
    resposta = client.get(
        "/tarefas",
        auth=("admin", "senha_errada")
    )

    assert resposta.status_code == 401


def test_adicionar_tarefa(client):
    resposta = client.post(
        "/tarefas",
        auth=("admin", "123456"),
        json={
            "nome": "Estudar Python",
            "descricao": "Praticar FastAPI",
            "concluida": False
        }
    )

    assert resposta.status_code == 200
    assert resposta.json()["tarefa"]["nome"] == "Estudar Python"


def test_listar_tarefas(client):
    resposta = client.get(
        "/tarefas",
        auth=("admin", "123456")
    )

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_concluir_tarefa(client):
    client.post(
        "/tarefas",
        auth=("admin", "123456"),
        json={
            "nome": "Estudar Python",
            "descricao": "Praticar testes"
        }
    )

    resposta = client.put(
        "/tarefas/Estudar Python",
        auth=("admin", "123456")
    )

    assert resposta.status_code == 200
    assert resposta.json()["tarefa"]["concluida"] is True


def test_remover_tarefa(client):
    client.post(
        "/tarefas",
        auth=("admin", "123456"),
        json={
            "nome": "Estudar Python",
            "descricao": "Praticar testes"
        }
    )

    resposta = client.delete(
        "/tarefas/Estudar Python",
        auth=("admin", "123456")
    )

    assert resposta.status_code == 200


def test_ordenacao_invalida(client):
    resposta = client.get(
        "/tarefas?order_by=senha",
        auth=("admin", "123456")
    )

    assert resposta.status_code == 400