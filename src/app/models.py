from datetime import date
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class Livro(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    titulo: str
    subtitulo: Optional[str] = None
    autor: str
    editora: Optional[str] = None
    ano_publicacao: Optional[int] = None
    isbn: str = Field(unique=True)

    exemplares: List["Exemplar"] = Relationship(
        back_populates="livro", sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class Exemplar(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    livro_id: int = Field(foreign_key="livro.id")
    codigo_patrimonio: str = Field(unique=True)
    data_ultima_manutencao: Optional[date] = None

    livro: Livro = Relationship(back_populates="exemplares")
    emprestimos: List["Emprestimo"] = Relationship(
        back_populates="exemplar",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class Aluno(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str
    matricula: str = Field(unique=True)
    email: str = Field(unique=True)

    emprestimos: List["Emprestimo"] = Relationship(back_populates="aluno")


class Emprestimo(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    exemplar_id: int = Field(foreign_key="exemplar.id")
    aluno_id: int = Field(foreign_key="aluno.id")
    data_retirada: date
    data_prevista_devolucao: date

    data_devolucao_efetiva: Optional[date] = Field(default=None)

    exemplar: Exemplar = Relationship(back_populates="emprestimos")
    aluno: Aluno = Relationship(back_populates="emprestimos")
