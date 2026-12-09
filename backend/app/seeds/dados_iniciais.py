"""Dados de exemplo carregados no primeiro start (só se o banco estiver vazio)."""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from .. import models
from ..core.config import settings
from ..core.seguranca import hash_senha


# Contas de demonstração para a faculdade: quem abrir o site já consegue entrar como admin e como vendedor.
# Para desligar (produção de verdade), coloque CONTAS_DEMO=0 no .env.
CONTAS_DEMO = [
    {"nome": "Administrador Demo", "email": "admin@galaxia.com", "senha": "admin12345", "admin": True, "vendedor": False},
    {"nome": "Vendedor Demo", "email": "vendedor@galaxia.com", "senha": "vendedor12345", "admin": False, "vendedor": True},
]


def criar_contas_demo(db: Session) -> None:
    """Cria o admin e o vendedor de demonstração se ainda não existirem (não mexe nos que já existem)."""
    if not settings.CONTAS_DEMO:
        return
    for conta in CONTAS_DEMO:
        if db.query(models.Usuario).filter(models.Usuario.email == conta["email"]).first():
            continue
        db.add(models.Usuario(
            nome=conta["nome"], email=conta["email"], senha_hash=hash_senha(conta["senha"]),
            admin=conta["admin"], vendedor=conta["vendedor"],
        ))
    db.commit()


def popular_se_vazio(db: Session) -> None:
    if db.query(models.Produto).first():
        return  # já tem dados, não sobrescreve

    produtos = [
        models.Produto(titulo="Cidade de Deus", diretor="Fernando Meirelles", genero="Drama",
                       classificacao="16", ano=2002, preco_aluguel=8.9, preco_venda=39.9, estoque=4,
                       sinopse="Dois garotos da Cidade de Deus seguem caminhos opostos."),
        models.Produto(titulo="Bacurau", diretor="Kleber Mendonça Filho", genero="Suspense",
                       classificacao="16", ano=2019, preco_aluguel=9.9, preco_venda=44.9, estoque=3,
                       sinopse="Um povoado do sertão some do mapa e recebe visitas nada amistosas."),
        models.Produto(titulo="O Auto da Compadecida", diretor="Guel Arraes", genero="Comédia",
                       classificacao="12", ano=2000, preco_aluguel=7.5, preco_venda=34.9, estoque=5,
                       sinopse="João Grilo e Chicó aprontam golpes no sertão até serem julgados no céu."),
        models.Produto(titulo="Central do Brasil", diretor="Walter Salles", genero="Drama",
                       classificacao="12", ano=1998, preco_aluguel=7.5, preco_venda=32.9, estoque=2,
                       sinopse="Uma escrevente de cartas atravessa o país com um menino em busca do pai."),
        models.Produto(titulo="Tropa de Elite", diretor="José Padilha", genero="Ação",
                       classificacao="18", ano=2007, preco_aluguel=8.9, preco_venda=37.9, estoque=0,
                       sinopse="O capitão Nascimento procura um substituto antes de deixar o BOPE."),
        models.Produto(titulo="3%", diretor="Pedro Aguilera", genero="Ficção científica", tipo="serie", temporadas=4,
                       classificacao="16", ano=2016, preco_aluguel=14.9, preco_venda=89.9, estoque=3,
                       sinopse="Jovens disputam um processo seletivo brutal para viver no lado próspero do mundo."),
        models.Produto(titulo="Cidade Invisível", diretor="Carlos Saldanha", genero="Fantasia", tipo="serie", temporadas=2,
                       classificacao="14", ano=2021, preco_aluguel=12.9, preco_venda=79.9, estoque=1, estoque_minimo=2,
                       sinopse="Um policial investiga mortes ligadas a criaturas do folclore brasileiro."),
    ]
    db.add_all(produtos)

    planos = [
        models.Plano(nome="Prateleira", preco_mensal=24.9, limite_mensal=3,
                     beneficios="3 locações por mês, sem taxa de reserva"),
        models.Plano(nome="Sessão dupla", preco_mensal=39.9, limite_mensal=6, dias_bonus=1,
                     beneficios="6 locações por mês e 1 dia extra de prazo"),
        models.Plano(nome="Maratona", preco_mensal=69.9, limite_mensal=15, carencia_multa_dias=1,
                     beneficios="15 locações por mês, sem multa no primeiro dia de atraso"),
    ]
    db.add_all(planos)
    db.flush()  # garante os ids antes de referenciar em clientes

    hoje = date.today()
    mensalidade = hoje + timedelta(days=settings.DIAS_PLANO)
    clientes = [
        models.Cliente(nome="Marina Prado", email="marina@email.com", telefone="(18) 99712-4408",
                       documento="321.554.880-11", cidade="Araçatuba-SP",
                       plano_id=planos[1].id, plano_vencimento=mensalidade),
        models.Cliente(nome="Otávio Bandeira", email="otavio@email.com", telefone="(18) 99120-7733",
                       documento="118.902.446-30", cidade="Araçatuba-SP", plano_id=None),
        models.Cliente(nome="Cléo Nakamura", email="cleo@email.com", telefone="(18) 98844-1290",
                       documento="455.019.223-07", cidade="Birigui-SP",
                       plano_id=planos[0].id, plano_vencimento=mensalidade),
    ]
    db.add_all(clientes)
    db.flush()

    alugueis = [
        # Marina está com a fita atrasada → aparece como cliente bloqueado.
        models.Aluguel(cliente_id=clientes[0].id, produto_id=produtos[2].id,
                       data_retirada=hoje - timedelta(days=9), data_prevista=hoje - timedelta(days=4),
                       valor=7.5, status="ativo"),
        models.Aluguel(cliente_id=clientes[1].id, produto_id=produtos[0].id,
                       data_retirada=hoje - timedelta(days=2), data_prevista=hoje + timedelta(days=1),
                       valor=8.9, status="ativo"),
    ]
    db.add_all(alugueis)
    # As duas cópias acima estão na rua: o estoque disponível desce junto.
    produtos[2].estoque -= 1
    produtos[0].estoque -= 1

    db.commit()
