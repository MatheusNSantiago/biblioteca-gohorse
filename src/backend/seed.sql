-- Inserir Livros
INSERT INTO livro (titulo, autor, editora, ano_publicacao, isbn) VALUES
('Engenharia de Software Moderna', 'Marco Tulio Valente', 'Independente', 2020, '978-85-915222-9-8'),
('Código Limpo', 'Robert C. Martin', 'Alta Books', 2009, '978-85-7608-267-5'),
('O Programador Pragmático', 'Andrew Hunt, David Thomas', 'Bookman', 2000, '978-85-7307-757-0'),
('Arquitetura Limpa', 'Robert C. Martin', 'Alta Books', 2019, '978-85-508-0460-6'),
('Padrões de Projetos', 'Erich Gamma, et al.', 'Bookman', 2000, '978-85-7307-610-8');

-- Inserir Exemplares
-- 3x Engenharia de Software
INSERT INTO exemplar (livro_id, codigo_patrimonio) VALUES
(1, 'GOHORSE-001'),
(1, 'GOHORSE-002'),
(1, 'GOHORSE-003');
-- 2x Código Limpo
INSERT INTO exemplar (livro_id, codigo_patrimonio) VALUES
(2, 'GOHORSE-004'),
(2, 'GOHORSE-005');
-- 2x O Programador Pragmático
INSERT INTO exemplar (livro_id, codigo_patrimonio) VALUES
(3, 'GOHORSE-006'),
(3, 'GOHORSE-007');
-- 2x Arquitetura Limpa
INSERT INTO exemplar (livro_id, codigo_patrimonio) VALUES
(4, 'GOHORSE-008'),
(4, 'GOHORSE-009');
-- 1x Padrões de Projetos
INSERT INTO exemplar (livro_id, codigo_patrimonio) VALUES
(5, 'GOHORSE-010');

-- Inserir Alunos
INSERT INTO aluno (nome, matricula, email) VALUES
('Alice Silva', '20230101', 'alice.silva@gohorse.edu'),
('Bruno Costa', '20230102', 'bruno.costa@gohorse.edu'),
('Carla Dias', '20230103', 'carla.dias@gohorse.edu'),
('Daniel Farias', '20230104', 'daniel.farias@gohorse.edu'),
('Elisa Borges', '20230105', 'elisa.borges@gohorse.edu');

-- Inserir Empréstimos (3 pendentes)
-- Empréstimo 1: Alice pegou o exemplar 1
INSERT INTO emprestimo (exemplar_id, aluno_id, data_retirada, data_prevista_devolucao, data_devolucao_efetiva)
VALUES (1, 1, date('now', '-10 days'), date('now', '+4 days'), NULL);

-- Empréstimo 2: Bruno pegou o exemplar 4
INSERT INTO emprestimo (exemplar_id, aluno_id, data_retirada, data_prevista_devolucao, data_devolucao_efetiva)
VALUES (4, 2, date('now', '-5 days'), date('now', '+9 days'), NULL);

-- Empréstimo 3: Carla pegou o exemplar 6
INSERT INTO emprestimo (exemplar_id, aluno_id, data_retirada, data_prevista_devolucao, data_devolucao_efetiva)
VALUES (6, 3, date('now', '-1 day'), date('now', '+13 days'), NULL);

-- Empréstimo 4: Daniel pegou o exemplar 8 e já devolveu
INSERT INTO emprestimo (exemplar_id, aluno_id, data_retirada, data_prevista_devolucao, data_devolucao_efetiva)
VALUES (8, 4, date('now', '-20 days'), date('now', '-6 days'), date('now', '-5 days'));
