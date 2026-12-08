from dataclasses import dataclass


@dataclass
class Profissao:
    """
    Representação em Python da tabela 'profissao' do banco de dados.
    """
    id: int
    nome: str
