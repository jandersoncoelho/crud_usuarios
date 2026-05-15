"""Camada de dados (Model) — baseado no database.py original.

Responsabilidades:
  - Abrir/fechar conexões seguras
  - Inicializar o schema
  - Expor operações CRUD de usuários
"""

import os
from sqlcipher3 import dbapi2 as sqlite
from .entities import User

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------

_DB_PATH = os.path.join(os.path.dirname(
    os.path.abspath(__file__)), "../usuarios.db")


def _conectar() -> sqlite.Connection:
    """Abre uma conexão encriptada e configura row_factory."""
    db_key = os.environ.get("DB_KEY")
    if not db_key:
        raise RuntimeError(
            "Variável de ambiente DB_KEY não definida. "
            "Defina uma chave forte antes de iniciar a aplicação."
        )
    conn = sqlite.connect(os.path.normpath(_DB_PATH))
    conn.execute(f"PRAGMA key='{db_key.replace("'", "''")}'")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite.Row
    return conn


def init_db() -> None:
    """Cria as tabelas se não existirem. Chamado na inicialização da app."""
    with _conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                nome      TEXT    NOT NULL,
                email     TEXT    NOT NULL UNIQUE,
                cargo     TEXT    NOT NULL,
                ativo     INTEGER NOT NULL DEFAULT 1,
                criado_em TEXT    NOT NULL DEFAULT (strftime('%d/%m/%Y %H:%M', 'now', 'localtime'))
            )
        """)
        conn.commit()


def listar(busca: str = "") -> list[User]:
    """Retorna todos os usuários, filtrando por nome ou e-mail se busca != ''."""
    sql_sem_filtro = "SELECT * FROM usuarios ORDER BY nome COLLATE NOCASE"
    sql_com_filtro = """
        SELECT * FROM usuarios
        WHERE nome  LIKE ? COLLATE NOCASE
           OR email LIKE ? COLLATE NOCASE
        ORDER BY nome COLLATE NOCASE
    """
    with _conectar() as conn:
        if busca.strip():
            termo = f"%{busca.strip()}%"
            rows = conn.execute(sql_com_filtro, (termo, termo)).fetchall()
        else:
            rows = conn.execute(sql_sem_filtro).fetchall()
    users: list[User] = []
    for r in rows:
        users.append(User(
            id=int(r["id"]),
            nome=r["nome"],
            email=r["email"],
            cargo=r["cargo"],
            ativo=bool(r["ativo"]),
            criado_em=r["criado_em"],
        ))
    return users


def criar(nome: str, email: str, cargo: str, ativo: bool = True) -> None:
    """Insere um novo usuário. Lança sqlite.IntegrityError se e-mail duplicado."""
    with _conectar() as conn:
        conn.execute(
            "INSERT INTO usuarios (nome, email, cargo, ativo) VALUES (?, ?, ?, ?)",
            (nome.strip(), email.strip().lower(), cargo.strip(), int(ativo)),
        )
        conn.commit()


def atualizar(id: int, nome: str, email: str, cargo: str, ativo: bool) -> None:
    """Atualiza os dados de um usuário existente."""
    with _conectar() as conn:
        conn.execute(
            "UPDATE usuarios SET nome=?, email=?, cargo=?, ativo=? WHERE id=?",
            (nome.strip(), email.strip().lower(), cargo.strip(), int(ativo), id),
        )
        conn.commit()


def deletar(id: int) -> None:
    """Remove permanentemente um usuário pelo ID."""
    with _conectar() as conn:
        conn.execute("DELETE FROM usuarios WHERE id=?", (id,))
        conn.commit()


def contagem() -> dict:
    """Retorna totais para o painel lateral."""
    with _conectar() as conn:
        total = conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
        ativos = conn.execute(
            "SELECT COUNT(*) FROM usuarios WHERE ativo=1").fetchone()[0]
    return {"total": total, "ativos": ativos, "inativos": total - ativos}
