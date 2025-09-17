CREATE TABLE IF NOT EXISTS livro (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    subtitulo TEXT,
    autor TEXT NOT NULL,
    editora TEXT,
    ano_publicacao INTEGER,
    isbn TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS exemplar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    livro_id INTEGER NOT NULL,
    codigo_patrimonio TEXT UNIQUE NOT NULL,
    data_ultima_manutencao DATE,
    FOREIGN KEY (livro_id) REFERENCES livro(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS aluno (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    matricula TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS emprestimo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exemplar_id INTEGER NOT NULL REFERENCES exemplar(id) ON DELETE CASCADE,
    aluno_id INTEGER NOT NULL REFERENCES aluno(id),
    data_retirada DATE NOT NULL,
    data_prevista_devolucao DATE NOT NULL,
    data_devolucao_efetiva DATE NULL
);
