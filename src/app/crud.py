from datetime import date

from sqlmodel import Session, func, select

from app.models import Aluno, Emprestimo, Exemplar, Livro
from app.schemas import AlunoCreate, AlunoUpdate, EmprestimoCreate, LivroCreate

#  ╭──────────────────────────────────────────────────────────╮
#  │                          Livros                          │
#  ╰──────────────────────────────────────────────────────────╯


def get_livro(db: Session, livro_id: int):
    return db.get(Livro, livro_id)


def get_livros(db: Session, skip: int = 0, limit: int = 100):
    return db.exec(select(Livro).offset(skip).limit(limit)).all()


def create_livro(db: Session, livro: LivroCreate):
    db_livro = Livro.model_validate(livro)
    db.add(db_livro)
    db.commit()
    db.refresh(db_livro)
    return db_livro


def delete_livro(db: Session, livro_id: int):
    if db_livro := db.get(Livro, livro_id):
        db.delete(db_livro)
        db.commit()
        return db_livro


def get_exemplares_por_livro(db: Session, livro_id: int):
    """Retorna todos os exemplares de um livro específico."""
    statement = select(Exemplar).where(Exemplar.livro_id == livro_id)
    return db.exec(statement).all()


#  ╭──────────────────────────────────────────────────────────╮
#  │                          Alunos                          │
#  ╰──────────────────────────────────────────────────────────╯


def get_alunos(db: Session, skip: int = 0, limit: int = 100):
    return db.exec(select(Aluno).offset(skip).limit(limit)).all()


def create_aluno(db: Session, aluno: AlunoCreate):
    db_aluno = Aluno.model_validate(aluno)
    db.add(db_aluno)
    db.commit()
    db.refresh(db_aluno)
    return db_aluno


def get_aluno(db: Session, aluno_id: int):
    return db.get(Aluno, aluno_id)


def update_aluno(db: Session, aluno_id: int, aluno_data: AlunoUpdate):
    db_aluno = db.get(Aluno, aluno_id)
    if not db_aluno:
        return None

    # Pega os dados do schema que foram enviados (não nulos)
    aluno_update_data = aluno_data.model_dump(exclude_unset=True)

    # Atualiza o objeto do banco
    for key, value in aluno_update_data.items():
        setattr(db_aluno, key, value)

    db.add(db_aluno)
    db.commit()
    db.refresh(db_aluno)
    return db_aluno


def delete_aluno(db: Session, aluno_id: int):
    if db_aluno := db.get(Aluno, aluno_id):
        db.delete(db_aluno)
        db.commit()
        return db_aluno


#  ╭──────────────────────────────────────────────────────────╮
#  │                        Exemplares                        │
#  ╰──────────────────────────────────────────────────────────╯


def get_exemplares_disponiveis(db: Session):
    # Seleciona IDs de exemplares que estão em empréstimos não devolvidos
    emprestados_query = select(Emprestimo.exemplar_id).where(
        Emprestimo.data_devolucao_efetiva is None
    )
    ids_emprestados = db.exec(emprestados_query).all()

    # Seleciona todos os exemplares cujo ID não está na lista de emprestados
    query = select(Exemplar).where(Exemplar.id.notin_(ids_emprestados))
    return db.exec(query).all()


def is_exemplar_disponivel(db: Session, exemplar_id: int) -> bool:
    statement = select(Emprestimo).where(
        Emprestimo.exemplar_id == exemplar_id,
        Emprestimo.data_devolucao_efetiva is None,
    )
    emprestimo_ativo = db.exec(statement).first()
    return emprestimo_ativo is None


#  ╭──────────────────────────────────────────────────────────╮
#  │                        Empréstimo                        │
#  ╰──────────────────────────────────────────────────────────╯
def create_emprestimo(db: Session, emprestimo: EmprestimoCreate):
    if not is_exemplar_disponivel(db, emprestimo.exemplar_id):
        return None

    db_emprestimo = Emprestimo(
        exemplar_id=emprestimo.exemplar_id,
        aluno_id=emprestimo.aluno_id,
        data_retirada=date.today(),
        data_prevista_devolucao=emprestimo.data_prevista_devolucao,
    )
    db.add(db_emprestimo)
    db.commit()
    db.refresh(db_emprestimo)
    return db_emprestimo


def registrar_devolucao(db: Session, emprestimo_id: int):
    db_emprestimo = db.get(Emprestimo, emprestimo_id)
    if not db_emprestimo:
        return None

    db_emprestimo.data_devolucao_efetiva = date.today()
    db.add(db_emprestimo)
    db.commit()
    db.refresh(db_emprestimo)
    return db_emprestimo


def get_emprestimos_pendentes(db: Session):
    statement = (
        select(Emprestimo)
        .where(Emprestimo.data_devolucao_efetiva.is_(None))
        .order_by(Emprestimo.data_prevista_devolucao)
    )
    return db.exec(statement).all()


def count_livros(db: Session) -> int:
    return db.exec(select(func.count(Livro.id))).one()


def count_exemplares(db: Session) -> int:
    return db.exec(select(func.count(Exemplar.id))).one()


def count_alunos(db: Session) -> int:
    return db.exec(select(func.count(Aluno.id))).one()


def count_emprestimos_pendentes(db: Session) -> int:
    return db.exec(
        select(func.count(Emprestimo.id)).where(
            Emprestimo.data_devolucao_efetiva.is_(None)
        )
    ).one()
