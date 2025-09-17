import sqlite3
from contextlib import contextmanager
from pathlib import Path

from sqlmodel import Session, create_engine

SRC_DIR = Path(__file__).parent.parent
DATABASE_FILE = SRC_DIR.parent / "biblioteca.db"
DATABASE_URL = f"sqlite:///{DATABASE_FILE}"
engine = create_engine(DATABASE_URL, echo=False)


def init_db():
    try:
        schema_path = SRC_DIR / "backend" / "schema.sql"
        seed_path = SRC_DIR / "backend" / "seed.sql"

        # Cria o banco na raiz do projeto, um nível acima de /src
        db_file = SRC_DIR.parent / "biblioteca.db"

        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()

        with open(schema_path, "r") as f:
            cursor.executescript(f.read())
        print("Schema do banco de dados criado com sucesso.")

        cursor.execute("SELECT COUNT(id) FROM livro")
        if cursor.fetchone()[0] == 0:
            with open(seed_path, "r") as f:
                cursor.executescript(f.read())
            print("Banco de dados populado com dados iniciais.")

        conn.commit()
        conn.close()
    except FileNotFoundError as e:
        print(
            f"Erro Crítico: Arquivo SQL não encontrado. Verifique a estrutura de diretórios. Detalhe: {e}"
        )
    except Exception as e:
        print(f"Erro ao inicializar o banco de dados: {e}")


def get_session():
    """Fornece uma sessão de banco de dados."""
    with Session(engine) as session:
        yield session


@contextmanager
def session_scope():
    """Provide a transactional scope around a series of operations."""
    session = Session(engine)
    try:
        yield session
        session.commit()
    except:
        session.rollback()
        raise
    finally:
        session.close()
