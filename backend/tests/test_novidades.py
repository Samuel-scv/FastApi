"""Faixa do topo, endereço em colunas, aluguel feito pelo próprio cliente e contas de demonstração."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.database import Base
from app.seeds import dados_iniciais as seeds
from app.services import usuarios as service
from tests.test_api import estoque, novo_produto
from tests.test_perguntas import cadastrar

ENDERECO = {"cep": "96010000", "rua": "Rua A", "numero": "10", "complemento": "ap 2", "bairro": "Centro", "cidade": "Pelotas-RS"}


def _db():
  engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
  Base.metadata.create_all(bind=engine)
  return sessionmaker(bind=engine)()


# ---------- faixa do topo ----------
def test_faixa_e_publica_e_tem_texto_padrao(anonimo):
  r = anonimo.get("/config/faixa")
  assert r.status_code == 200
  assert r.json()["ativa"] is True and r.json()["texto"]


def test_so_admin_muda_a_faixa(client, anonimo):
  corpo = {"texto": "Natal: 2 por 1", "ativa": True}
  assert anonimo.put("/config/faixa", json=corpo).status_code == 401
  cli, _ = cadastrar(anonimo, "Maria", "maria@x.com")
  assert anonimo.put("/config/faixa", json=corpo, headers=cli).status_code == 403
  assert client.put("/config/faixa", json=corpo).json() == corpo
  assert anonimo.get("/config/faixa").json() == corpo


def test_admin_esconde_a_faixa_e_o_texto_fica_guardado(client, anonimo):
  client.put("/config/faixa", json={"texto": "Promo", "ativa": False})
  assert anonimo.get("/config/faixa").json() == {"texto": "Promo", "ativa": False}


def test_faixa_limita_o_texto_em_300_caracteres(client):
  assert client.put("/config/faixa", json={"texto": "a" * 301, "ativa": True}).status_code == 422


# ---------- endereço ----------
def test_cadastro_guarda_o_endereco_em_colunas_e_normaliza_o_cep(anonimo):
  r = anonimo.post("/auth/registrar", json={"nome": "Ana", "email": "ana@x.com", "senha": "12345678", "endereco": ENDERECO})
  assert r.status_code == 201
  assert r.json()["endereco"] == {**ENDERECO, "cep": "96010-000"}


def test_cadastro_sem_endereco_vale(anonimo):
  r = anonimo.post("/auth/registrar", json={"nome": "Bia", "email": "bia@x.com", "senha": "12345678"})
  assert r.status_code == 201 and r.json()["endereco"] is None


def test_endereco_invalido_e_recusado(anonimo):
  base = {"nome": "C", "email": "c@x.com", "senha": "12345678"}
  assert anonimo.post("/auth/registrar", json={**base, "endereco": {**ENDERECO, "cep": "123"}}).status_code == 422
  assert anonimo.post("/auth/registrar", json={**base, "endereco": {"rua": "Só a rua"}}).status_code == 422
  assert anonimo.post("/auth/registrar", json={**base, "endereco": "Rua solta, 10"}).status_code == 422


def test_endereco_do_cliente_cria_atualiza_e_limpa(client):
  c = client.post("/clientes", json={"nome": "Zé", "endereco": ENDERECO}).json()
  assert c["endereco"]["rua"] == "Rua A"
  assert client.put(f"/clientes/{c['id']}", json={"endereco": {**ENDERECO, "rua": "Rua B"}}).json()["endereco"]["rua"] == "Rua B"
  assert client.put(f"/clientes/{c['id']}", json={"nome": "Zé 2"}).json()["endereco"]["rua"] == "Rua B"  # sem mexer no endereço
  assert client.put(f"/clientes/{c['id']}", json={"endereco": {**ENDERECO, "cep": "1"}}).status_code == 422
  assert client.put(f"/clientes/{c['id']}", json={"endereco": None}).json()["endereco"] is None


# ---------- cliente alugando para si ----------
def _pedido(produto_id, **extra):
  return {"produto_id": produto_id, "dias": 2, "telefone": "(53) 99999-0000", "endereco": ENDERECO, **extra}


def test_cliente_comum_aluga_pelo_proprio_login(client, anonimo):
  produto = novo_produto(client, estoque=2)
  cli, uid = cadastrar(anonimo, "Maria Souza", "maria@x.com")
  r = anonimo.post("/meus-alugueis", json=_pedido(produto["id"]), headers=cli)
  assert r.status_code == 201, r.text
  assert r.json()["status"] == "ativo" and r.json()["valor"] == 5
  assert estoque(client, produto["id"]) == 1
  # o cadastro de cliente nasce da conta, com telefone e endereço de entrega
  cadastro = [c for c in client.get("/clientes").json()["itens"] if c["nome"] == "Maria Souza"][0]
  assert cadastro["telefone"] == "(53) 99999-0000" and cadastro["endereco"]["cep"] == "96010-000"
  # alugar de novo reaproveita o mesmo cadastro
  anonimo.post("/meus-alugueis", json=_pedido(produto["id"]), headers=cli)
  assert len([c for c in client.get("/clientes").json()["itens"] if c["nome"] == "Maria Souza"]) == 1


def test_meus_alugueis_lista_so_os_do_proprio_cliente(client, anonimo):
  produto = novo_produto(client, estoque=3)
  maria, _ = cadastrar(anonimo, "Maria Souza", "maria@x.com")
  joao, _ = cadastrar(anonimo, "João Lima", "joao@x.com")
  anonimo.post("/meus-alugueis", json=_pedido(produto["id"]), headers=maria)
  assert len(anonimo.get("/meus-alugueis", headers=maria).json()) == 1
  assert anonimo.get("/meus-alugueis", headers=joao).json() == []


def test_aluguel_pelo_cliente_exige_login_endereco_e_estoque(client, anonimo):
  produto = novo_produto(client, estoque=1)
  assert anonimo.post("/meus-alugueis", json=_pedido(produto["id"])).status_code == 401
  assert anonimo.get("/meus-alugueis").status_code == 401
  cli, _ = cadastrar(anonimo, "Maria Souza", "maria@x.com")
  sem_endereco = _pedido(produto["id"], endereco={})
  assert anonimo.post("/meus-alugueis", json=sem_endereco, headers=cli).status_code == 422
  assert anonimo.post("/meus-alugueis", json=_pedido(produto["id"]), headers=cli).status_code == 201
  assert anonimo.post("/meus-alugueis", json=_pedido(produto["id"]), headers=cli).status_code == 409  # acabou o estoque


def test_rotas_de_balcao_continuam_so_para_equipe(anonimo):
  cli, _ = cadastrar(anonimo, "Maria Souza", "maria@x.com")
  assert anonimo.get("/alugueis", headers=cli).status_code == 403
  assert anonimo.get("/clientes", headers=cli).status_code == 403


# ---------- contas de demonstração ----------
def test_contas_demo_criam_admin_e_vendedor_sem_duplicar(monkeypatch):
  monkeypatch.setattr(settings, "CONTAS_DEMO", True)
  db = _db()
  seeds.criar_contas_demo(db)
  seeds.criar_contas_demo(db)  # idempotente
  assert len(service.listar(db)) == 2
  admin = service.autenticar(db, "admin@galaxia.com", "admin12345")
  vendedor = service.autenticar(db, "vendedor@galaxia.com", "vendedor12345")
  assert admin and admin.admin is True
  assert vendedor and vendedor.vendedor is True and vendedor.admin is False


def test_contas_demo_podem_ser_desligadas(monkeypatch):
  monkeypatch.setattr(settings, "CONTAS_DEMO", False)
  db = _db()
  seeds.criar_contas_demo(db)
  assert service.listar(db) == []


# ---------- clube de sócios pela própria conta ----------
def _plano(client):
  return client.post("/planos", json={"nome": "Gold", "preco_mensal": 30, "limite_mensal": 5}).json()


def test_cliente_assina_o_clube_e_o_plano_fica_ligado_a_conta(client, anonimo):
  plano = _plano(client)
  cli, uid = cadastrar(anonimo, "Maria Souza", "maria@x.com")
  assert anonimo.get("/meu-plano", headers=cli).json() is None  # ainda sem cadastro
  r = anonimo.post("/meu-plano", json={"plano_id": plano["id"], "telefone": "(53) 99999-0000"}, headers=cli)
  assert r.status_code == 200, r.text
  assert r.json()["nome"] == "Maria Souza" and r.json()["plano_id"] == plano["id"] and r.json()["plano_status"] == "ativo"
  assert r.json()["usuario_id"] == uid  # ligado à conta de quem assinou
  assert anonimo.get("/meu-plano", headers=cli).json()["telefone"] == "(53) 99999-0000"


def test_clube_nao_cria_cadastro_duplicado_e_aceita_troca_de_plano(client, anonimo):
  ouro = _plano(client)
  prata = client.post("/planos", json={"nome": "Prata", "preco_mensal": 20, "limite_mensal": 3}).json()
  cli, _ = cadastrar(anonimo, "Maria Souza", "maria@x.com")
  anonimo.post("/meu-plano", json={"plano_id": ouro["id"], "telefone": "(53) 99999-0000"}, headers=cli)
  assert anonimo.post("/meu-plano", json={"plano_id": ouro["id"], "telefone": "(53) 99999-0000"}, headers=cli).status_code == 409
  assert anonimo.post("/meu-plano", json={"plano_id": prata["id"], "telefone": "(53) 99999-0000"}, headers=cli).json()["plano_id"] == prata["id"]
  assert len([c for c in client.get("/clientes").json()["itens"] if c["nome"] == "Maria Souza"]) == 1


def test_clube_exige_login_plano_valido_e_telefone(client, anonimo):
  plano = _plano(client)
  corpo = {"plano_id": plano["id"], "telefone": "(53) 99999-0000"}
  assert anonimo.post("/meu-plano", json=corpo).status_code == 401
  cli, _ = cadastrar(anonimo, "Maria Souza", "maria@x.com")
  assert anonimo.post("/meu-plano", json={**corpo, "plano_id": 999}, headers=cli).status_code == 400
  assert anonimo.post("/meu-plano", json={**corpo, "telefone": ""}, headers=cli).status_code == 422


# ---------- vendedor não entra na área do cliente; admin entra ----------
def _vendedor(client, anonimo):
  ven, vid = cadastrar(anonimo, "João Vendedor", "joao@x.com")
  assert client.patch(f"/usuarios/{vid}", json={"vendedor": True}).status_code == 200
  return ven, vid


def test_vendedor_nao_acessa_a_area_do_cliente(client, anonimo):
  produto = novo_produto(client)
  plano = _plano(client)
  ven, _ = _vendedor(client, anonimo)
  assert anonimo.get("/meus-alugueis", headers=ven).status_code == 403
  assert anonimo.post("/meus-alugueis", json=_pedido(produto["id"]), headers=ven).status_code == 403
  assert anonimo.get("/meu-plano", headers=ven).status_code == 403
  assert anonimo.post("/meu-plano", json={"plano_id": plano["id"], "telefone": "(53) 99999-0000"}, headers=ven).status_code == 403
  assert anonimo.get("/favoritos", headers=ven).status_code == 403
  assert anonimo.get("/perguntas/minhas", headers=ven).status_code == 403
  assert anonimo.post(f"/perguntas/produto/{produto['id']}", json={"texto": "Tem dublado?"}, headers=ven).status_code == 403


def test_vendedor_continua_com_o_balcao(client, anonimo):
  ven, _ = _vendedor(client, anonimo)
  assert anonimo.get("/clientes", headers=ven).status_code == 200
  assert anonimo.get("/alugueis", headers=ven).status_code == 200
  assert anonimo.get("/perguntas", headers=ven).status_code == 200  # caixa de entrada


def test_admin_entra_na_area_do_cliente_mesmo_marcado_como_vendedor(client, anonimo):
  produto = novo_produto(client, estoque=2)
  assert client.get("/meus-alugueis").status_code == 200  # `client` é o admin
  assert client.get("/meu-plano").status_code == 200
  assert client.get("/favoritos").status_code == 200
  assert client.post("/meus-alugueis", json=_pedido(produto["id"])).status_code == 201
  ven, vid = _vendedor(client, anonimo)
  assert client.patch(f"/usuarios/{vid}", json={"admin": True}).status_code == 200  # vendedor + admin
  assert anonimo.get("/meus-alugueis", headers=ven).status_code == 200
