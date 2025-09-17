from datetime import date
from typing import cast

from fastapi import HTTPException, Request
from fasthtml.common import (
    H2,
    H3,
    H4,
    A,
    Div,
    Li,
    Option,
    P,
    Thead,
    Title,
    Tr,
    fast_app,
)
from monsterui.all import (
    AlertT,
    Button,
    ButtonT,
    Card,
    CardBody,
    CardHeader,
    CardTitle,
    Container,
    DivLAligned,
    Form,
    Grid,
    Input,
    LabelInput,
    LabelSelect,
    Modal,
    ModalBody,
    ModalCloseButton,
    ModalHeader,
    ModalTitle,
    NavContainer,
    NavHeaderLi,
    Strong,
    Table,
    TableFromDicts,
    TableT,
    Tbody,
    Td,
    Th,
    Theme,
    Toast,
    ToastHT,
    ToastVT,
    UkIcon,
)
from sqlmodel import Session, select
from starlette.middleware.base import BaseHTTPMiddleware

from app.models import Aluno, Livro

from . import crud, schemas
from .db import get_session, init_db

init_db()
hdrs = Theme.blue.headers(daisy=True)
app, rt = fast_app(hdrs=hdrs)


class DBSessionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        session = next(get_session())
        request.state.db = session
        try:
            response = await call_next(request)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        return response


app.add_middleware(DBSessionMiddleware)


def PageLayout(*c, title: str):
    """Layout base para todas as páginas, com sidebar e toast de notificação."""
    sidebar_links = [
        ("home", "Dashboard", "/"),
        ("book", "Livros & Exemplares", "/livros"),
        ("users", "Alunos", "/alunos"),
        ("arrow-left-right", "Empréstimos", "/emprestimos"),
    ]
    sidebar = NavContainer(
        NavHeaderLi(H3("GoHorse Biblioteca")),
        *[
            Li(A(DivLAligned(UkIcon(icon), P(text)), href=href))
            for icon, text, href in sidebar_links
        ],
        cls="p-4 w-64 bg-base-200 min-h-screen",
    )
    content = Container(H2(title, cls="mb-6"), *c, cls="flex-1 p-8")

    success_toast = Toast(
        id="success-toast", alert_cls=AlertT.success, cls=(ToastHT.end, ToastVT.bottom)
    )

    return Title(f"GoHorse - {title}"), Div(sidebar, content, success_toast, cls="flex")


def TabelaEmprestimos(db: Session):
    """Renderiza a tabela de empréstimos pendentes."""
    pendentes = crud.get_emprestimos_pendentes(db)
    table_header = ["Cód. Exemplar", "Aluno", "Matrícula", "Prev. Devolução", "Ações"]
    table_body = [
        {
            "Cód. Exemplar": e.exemplar.codigo_patrimonio,
            "Aluno": e.aluno.nome,
            "Matrícula": e.aluno.matricula,
            "Prev. Devolução": e.data_prevista_devolucao.strftime("%d/%m/%Y"),
            "Ações": Button(
                "Registrar Devolução",
                cls=ButtonT.secondary + ButtonT.sm,
                hx_post=f"/api/emprestimos/{e.id}/devolver",
                hx_target="closest tr",
                hx_swap="outerHTML",
                hx_confirm=f"Confirmar devolução do livro por {e.aluno.nome}?",
            ),
        }
        for e in pendentes
    ]
    return TableFromDicts(
        header_data=table_header,
        body_data=table_body,
        cls=TableT.striped,
        id="lista-emprestimos",
    )


def AlunoTableRow(aluno: Aluno):
    """Renderiza uma única linha (<tr>) da tabela de alunos para visualização."""
    return Tr(
        Td(aluno.id),
        Td(aluno.nome),
        Td(aluno.matricula),
        Td(aluno.email),
        Td(
            Div(
                Button(
                    "Editar",
                    cls=ButtonT.primary + ButtonT.sm,
                    hx_get=f"/alunos/{aluno.id}/edit",
                    hx_target=f"#aluno-{aluno.id}",
                    hx_swap="outerHTML",
                ),
                Button(
                    "Excluir",
                    cls=ButtonT.destructive + ButtonT.sm,
                    hx_delete=f"/api/alunos/{aluno.id}",
                    hx_target="closest tr",
                    hx_swap="outerHTML",
                    hx_confirm=f"Tem certeza que deseja excluir o aluno {aluno.nome}?",
                ),
                cls="flex gap-2",
            )
        ),
        id=f"aluno-{aluno.id}",
    )


def NovoAlunoModal():
    return Modal(
        ModalHeader(ModalTitle("Cadastrar Novo Aluno")),
        ModalBody(
            Form(
                LabelInput("Nome Completo", name="nome", required=True),
                LabelInput("Matrícula", name="matricula", required=True),
                LabelInput("Email", name="email", type="email", required=True),
                ModalCloseButton(
                    "Cadastrar",
                    cls=ButtonT.primary + "mt-4",
                    hx_post="/api/alunos",
                    hx_target="#alunos-tbody",
                    hx_swap="beforeend",
                ),
            )
        ),
        id="modal-novo-aluno",
    )


@rt("/")
def get_dashboard(request: Request):
    db = request.state.db
    cards_data = [
        ("Total de Títulos", crud.count_livros(db), "book-open"),
        ("Total de Exemplares", crud.count_exemplares(db), "copy"),
        ("Alunos Cadastrados", crud.count_alunos(db), "users"),
        (
            "Empréstimos Pendentes",
            crud.count_emprestimos_pendentes(db),
            "arrow-right-left",
        ),
    ]
    info_cards = [
        Card(
            CardHeader(
                DivLAligned(
                    UkIcon(icon, cls="w-8 h-8 mr-4 text-primary"),
                    Div(H4(title), P(f"{value}", cls="text-2xl font-bold")),
                )
            )
        )
        for title, value, icon in cards_data
    ]
    return PageLayout(Grid(*info_cards, cols_lg=4, cls="mb-8"), title="Dashboard")


@rt("/emprestimos")
def get_emprestimos_page(request: Request):
    db = request.state.db
    alunos = crud.get_alunos(db)
    exemplares = crud.get_exemplares_disponiveis(db)

    form_novo_emprestimo = Card(
        Form(
            LabelSelect(
                *[Option(f"{a.nome} ({a.matricula})", value=a.id) for a in alunos],
                label="Aluno",
                name="aluno_id",
                placeholder="Selecione uma opção"
            ),
            LabelSelect(
                *[
                    Option(f"{ex.codigo_patrimonio} - {ex.livro.titulo}", value=ex.id)
                    for ex in exemplares
                ],
                label="Exemplar Disponível",
                name="exemplar_id",
                placeholder="Selecione uma opção"
            ),
            LabelInput(
                label="Data Prev. Devolução",
                name="data_prevista_devolucao",
                type="date",
                required=True,
            ),
            Button("Registrar Empréstimo", cls=ButtonT.primary, type="submit"),
            hx_post="/api/emprestimos",
            hx_target="#lista-emprestimos",
            hx_swap="outerHTML",
        ),
        header=CardTitle("Novo Empréstimo"),
    )
    return PageLayout(
        Grid(form_novo_emprestimo, cols=1),
        Div(TabelaEmprestimos(db)),
        title="Gestão de Empréstimos",
    )


def LivroTableRow(livro: Livro):
    return Tr(
        Td(livro.id),
        Td(livro.titulo),
        Td(livro.autor),
        Td(livro.isbn),
        Td(
            Div(
                A(
                    Button("Detalhes", cls=ButtonT.primary + ButtonT.sm + "w-full"),
                    href=f"/livros/{livro.id}",
                    cls="flex-1",
                ),
                Button(
                    "Excluir",
                    cls=ButtonT.destructive + ButtonT.sm + "flex-1",
                    hx_delete=f"/api/livros/{livro.id}",
                    hx_target="closest tr",
                    hx_swap="outerHTML",
                    hx_confirm=f"Tem certeza que deseja excluir o livro '{livro.titulo}'?",
                ),
                cls="flex gap-2",
            )
        ),
        id=f"livro-{livro.id}",
    )


def NovoLivroModal():
    return Modal(
        ModalHeader(ModalTitle("Cadastrar Novo Livro")),
        ModalBody(
            Form(
                LabelInput("Título", name="titulo", required=True),
                LabelInput("Autor", name="autor", required=True),
                LabelInput("ISBN", name="isbn", required=True),
                LabelInput("Subtítulo", name="subtitulo"),
                LabelInput("Editora", name="editora"),
                LabelInput("Ano de Publicação", name="ano_publicacao", type="number"),
                ModalCloseButton(
                    "Cadastrar",
                    cls=ButtonT.primary + "mt-4",
                    hx_post="/api/livros",
                    hx_target="#livros-tbody",
                    hx_swap="beforeend",
                ),
            )
        ),
        id="modal-novo-livro",
    )


@rt("/livros")
def get_livros_page(request: Request):
    db = cast(Session, request.state.db)
    livros = crud.get_livros(db)
    table_header = ["ID", "Título", "Autor", "ISBN", "Ações"]

    botao_novo_livro = Button(
        "Novo Livro", cls=ButtonT.primary, data_uk_toggle="target: #modal-novo-livro"
    )

    tabela = Table(
        Thead(Tr(*map(Th, table_header))),
        Tbody(*[LivroTableRow(livro) for livro in livros], id="livros-tbody"),
        cls=(TableT.striped, TableT.hover),
    )

    return PageLayout(
        Div(botao_novo_livro, cls="flex justify-end mb-4"),
        tabela,
        NovoLivroModal(),
        title="Livros e Exemplares",
    )


@rt("/livros/{livro_id}")
def get_livro_details_page(livro_id: int, request: Request):
    db = request.state.db
    livro = crud.get_livro(db, livro_id)
    if not livro:
        return PageLayout(H3("Livro não encontrado."), title="Erro")

    exemplares = crud.get_exemplares_por_livro(db, livro_id)

    detalhes_card = Card(
        CardBody(
            P(Strong("Subtítulo: "), livro.subtitulo or "N/A"),
            P(Strong("Autor: "), livro.autor),
            P(Strong("Editora: "), livro.editora or "N/A"),
            P(Strong("Ano: "), livro.ano_publicacao or "N/A"),
            P(Strong("ISBN: "), livro.isbn),
        ),
        header=CardTitle(livro.titulo),
    )

    tabela_exemplares = TableFromDicts(
        header_data=["ID", "Código do Patrimônio", "Status"],
        body_data=[
            {
                "ID": ex.id,
                "Código do Patrimônio": ex.codigo_patrimonio,
                "Status": "Disponível"
                if crud.is_exemplar_disponivel(db, ex.id)
                else "Emprestado",
            }
            for ex in exemplares
        ],
        cls=TableT.striped,
    )

    return PageLayout(
        detalhes_card,
        H3("Exemplares", cls="mt-6"),
        tabela_exemplares,
        title=f"Detalhes: {livro.titulo}",
    )


@rt("/alunos")
def get_alunos_page(request: Request):
    db = request.state.db
    alunos = crud.get_alunos(db)
    table_header = ["ID", "Nome", "Matrícula", "Email", "Ações"]

    botao_novo_aluno = Button(
        "Novo Aluno", cls=ButtonT.primary, data_uk_toggle="target: #modal-novo-aluno"
    )

    tabela = Table(
        Thead(Tr(*map(Th, table_header))),
        Tbody(*[AlunoTableRow(a) for a in alunos], id="alunos-tbody"),
        cls=(TableT.striped, TableT.hover),
    )

    return PageLayout(
        Div(botao_novo_aluno, cls="flex justify-end mb-4"),
        tabela,
        NovoAlunoModal(),
        title="Alunos",
    )


@rt("/alunos/{aluno_id}/edit")
def get_aluno_edit_form(aluno_id: int, request: Request):
    """Retorna uma linha de tabela (<tr>) com um formulário para editar o aluno."""
    db = request.state.db
    aluno = crud.get_aluno(db, aluno_id=aluno_id)
    if not aluno:
        return Div("Aluno não encontrado")

    return Tr(
        Td(aluno.id),
        Td(
            Input(
                name="nome",
                value=aluno.nome,
                cls="input input-bordered input-sm w-full",
            )
        ),
        Td(
            Input(
                name="matricula",
                value=aluno.matricula,
                cls="input input-bordered input-sm w-full",
            )
        ),
        Td(
            Input(
                name="email",
                value=aluno.email,
                cls="input input-bordered input-sm w-full",
            )
        ),
        Td(
            Button(
                "Salvar",
                cls=ButtonT.primary + ButtonT.sm,
                hx_put=f"/api/alunos/{aluno.id}",
                hx_include="closest tr",
                hx_target="closest tr",
                hx_swap="outerHTML",
            ),
            Button(
                "Cancelar",
                cls=ButtonT.ghost + ButtonT.sm,
                hx_get=f"/alunos/{aluno.id}",
                hx_target="closest tr",
                hx_swap="outerHTML",
            ),
            cls="space-x-2",
        ),
        id=f"aluno-{aluno.id}",
    )


@rt("/alunos/{aluno_id}")
def get_aluno_row(aluno_id: int, request: Request):
    """Retorna uma única linha de aluno atualizada para visualização."""
    db = request.state.db
    aluno = crud.get_aluno(db, aluno_id)
    return AlunoTableRow(aluno) if aluno else ""


@app.post("/api/emprestimos/{emprestimo_id}/devolver")
def registrar_devolucao_endpoint(emprestimo_id: int, request: Request):
    db = request.state.db
    devolvido = crud.registrar_devolucao(db, emprestimo_id)
    if not devolvido:
        raise HTTPException(status_code=404, detail="Empréstimo não encontrado.")
    return ""  # Retorna resposta vazia para o HTMX remover a linha da tabela


@app.post("/api/alunos")
def create_aluno_endpoint(
    request: Request, nome: str = Form(), matricula: str = Form(), email: str = Form()
):
    db = request.state.db
    # Validação de duplicados (simples)
    if db.exec(select(Aluno).where(Aluno.matricula == matricula)).first():
        raise HTTPException(status_code=400, detail="Matrícula já cadastrada.")
    aluno_schema = schemas.AlunoCreate(nome=nome, matricula=matricula, email=email)
    novo_aluno = crud.create_aluno(db, aluno_schema)
    return AlunoTableRow(novo_aluno)


@app.post("/api/livros")
def create_livro_endpoint(
    request: Request,
    titulo: str = Form(),
    autor: str = Form(),
    isbn: str = Form(),
    subtitulo: str = Form(None),
    editora: str = Form(None),
    ano_publicacao: int = Form(None),
):
    db = request.state.db
    if db.exec(select(Livro).where(Livro.isbn == isbn)).first():
        raise HTTPException(status_code=400, detail="ISBN já cadastrado.")
    livro_schema = schemas.LivroCreate(
        titulo=titulo,
        autor=autor,
        isbn=isbn,
        subtitulo=subtitulo,
        editora=editora,
        ano_publicacao=ano_publicacao,
    )
    novo_livro = crud.create_livro(db, livro_schema)
    return LivroTableRow(novo_livro)


@app.put("/api/alunos/{aluno_id}")
def update_aluno_endpoint(
    aluno_id: int,
    request: Request,
    nome: str = Form(),
    matricula: str = Form(),
    email: str = Form(),
):
    db = request.state.db
    aluno_data = schemas.AlunoUpdate(nome=nome, matricula=matricula, email=email)
    updated_aluno = crud.update_aluno(db, aluno_id, aluno_data)
    if not updated_aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    return AlunoTableRow(updated_aluno)


@app.delete("/api/alunos/{aluno_id}")
def delete_aluno_endpoint(aluno_id: int, request: Request):
    db = request.state.db
    deleted = crud.delete_aluno(db, aluno_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Aluno não encontrado")
    return ""


@app.delete("/api/livros/{livro_id}")
def delete_livro_endpoint(livro_id: int, request: Request):
    db = request.state.db
    deleted = crud.delete_livro(db, livro_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    return ""


@app.post("/api/emprestimos")
def create_emprestimo_endpoint(
    request: Request,
    aluno_id: int = Form(),
    exemplar_id: int = Form(),
    data_prevista_devolucao: date = Form(),
):
    db = request.state.db
    emprestimo_schema = schemas.EmprestimoCreate(
        aluno_id=aluno_id,
        exemplar_id=exemplar_id,
        data_prevista_devolucao=data_prevista_devolucao,
    )
    novo_emprestimo = crud.create_emprestimo(db, emprestimo_schema)
    if novo_emprestimo is None:
        raise HTTPException(status_code=400, detail="Exemplar não está disponível.")
    return TabelaEmprestimos(db)
