"""Controller para operações de usuário entre View e Model.

Aqui aplicamos validações simples e normalização antes de delegar
para `models.database`.
"""
import re
from models import database as mdb
from models.entities import User
from sqlite3 import IntegrityError

_EMAIL_RE = re.compile(r"[^@]+@[^@]+\.[^@]+")


def init_db() -> None:
    return mdb.init_db()


def listar(busca: str = "") -> list[User]:
    return mdb.listar(busca)


def criar(nome: str, email: str, cargo: str, ativo: bool = True) -> None:
    nome = (nome or "").strip()
    email = (email or "").strip().lower()
    if not nome:
        raise ValueError("Nome é obrigatório")
    if not _EMAIL_RE.match(email):
        raise ValueError("E-mail inválido")
    try:
        return mdb.criar(nome, email, cargo, ativo)
    except IntegrityError:
        raise


def atualizar(id: int, nome: str, email: str, cargo: str, ativo: bool) -> None:
    if not id:
        raise ValueError("ID inválido")
    nome = (nome or "").strip()
    email = (email or "").strip().lower()
    if not nome:
        raise ValueError("Nome é obrigatório")
    if not _EMAIL_RE.match(email):
        raise ValueError("E-mail inválido")
    return mdb.atualizar(id, nome, email, cargo, ativo)


def deletar(id: int) -> None:
    if not id:
        raise ValueError("ID inválido")
    return mdb.deletar(id)


def contagem() -> dict:
    return mdb.contagem()
