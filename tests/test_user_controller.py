import pytest

from controllers import user_controller as controller
from models.entities import User


def test_criar_valid_calls_model(monkeypatch):
    called = {}

    def fake_criar(nome, email, cargo, ativo=True):
        called['args'] = (nome, email, cargo, ativo)

    monkeypatch.setattr('models.database.criar', fake_criar)

    controller.criar('Ana', 'ANA@Exemplo.Com', 'Dev', True)
    assert called['args'][0] == 'Ana'
    assert called['args'][1] == 'ana@exemplo.com'
    assert called['args'][2] == 'Dev'
    assert called['args'][3] is True


def test_criar_invalid_name():
    with pytest.raises(ValueError):
        controller.criar('', 'a@b.com', 'Dev')


def test_criar_invalid_email():
    with pytest.raises(ValueError):
        controller.criar('Ana', 'invalid-email', 'Dev')


def test_atualizar_invalid_id():
    with pytest.raises(ValueError):
        controller.atualizar(0, 'Ana', 'a@b.com', 'Dev', True)


def test_listar_returns_users(monkeypatch):
    sample = [User(id=1, nome='Ana', email='a@b.com', cargo='Dev',
                   ativo=True, criado_em='01/01/2020 12:00')]

    monkeypatch.setattr('models.database.listar', lambda busca='': sample)

    res = controller.listar()
    assert isinstance(res, list)
    assert len(res) == 1
    assert isinstance(res[0], User)


def test_deletar_invalid_id():
    with pytest.raises(ValueError):
        controller.deletar(0)


def test_contagem_calls_model(monkeypatch):
    monkeypatch.setattr('models.database.contagem', lambda: {
                        'total': 1, 'ativos': 1, 'inativos': 0})
    res = controller.contagem()
    assert res['total'] == 1
