from dataclasses import dataclass


@dataclass
class User:
    id: int
    nome: str
    email: str
    cargo: str
    ativo: bool
    criado_em: str
