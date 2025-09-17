from datetime import date
from typing import Optional

from pydantic import BaseModel


#  ╭──────────────────────────────────────────────────────────╮
#  │                          Livro                           │
#  ╰──────────────────────────────────────────────────────────╯
class LivroCreate(BaseModel):
    titulo: str
    subtitulo: Optional[str] = None
    autor: str
    editora: Optional[str] = None
    ano_publicacao: Optional[int] = None
    isbn: str


class LivroRead(LivroCreate):
    id: int


#  ╭──────────────────────────────────────────────────────────╮
#  │                          Aluno                           │
#  ╰──────────────────────────────────────────────────────────╯
class AlunoCreate(BaseModel):
    nome: str
    matricula: str
    email: str


class AlunoRead(AlunoCreate):
    id: int


class AlunoUpdate(BaseModel):
    nome: Optional[str] = None
    matricula: Optional[str] = None
    email: Optional[str] = None


#  ╭──────────────────────────────────────────────────────────╮
#  │                         Exemplar                         │
#  ╰──────────────────────────────────────────────────────────╯
class ExemplarCreate(BaseModel):
    livro_id: int
    codigo_patrimonio: str


class ExemplarRead(ExemplarCreate):
    id: int


#  ╭──────────────────────────────────────────────────────────╮
#  │                        Empréstimo                        │
#  ╰──────────────────────────────────────────────────────────╯
class EmprestimoCreate(BaseModel):
    exemplar_id: int
    aluno_id: int
    data_prevista_devolucao: date


class EmprestimoRead(BaseModel):
    id: int
    exemplar_id: int
    aluno_id: int
    data_retirada: date
    data_prevista_devolucao: date
    data_devolucao_efetiva: Optional[date] = None


class Devolucao(BaseModel):
    data_devolucao_efetiva: date
