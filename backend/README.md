# Video Locadora Galaxia — API

Backend em **FastAPI** da videolocadora: acervo de produtos, clientes, planos de
assinatura, aluguéis (com prazo e multa por atraso) e vendas definitivas.

## Como rodar

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

A API sobe em `http://127.0.0.1:8000`. Swagger em `http://127.0.0.1:8000/docs`.

No primeiro start o banco `galaxia.db` (SQLite) é criado e populado com produtos,
planos e clientes de exemplo. Para voltar ao estado inicial, apague o `galaxia.db`
e suba de novo.

## Testes

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Os testes usam um banco em memória e não mexem no `galaxia.db`.

## Configuração (.env)

Opcional — copie o `.env.example` para `.env`. Sem ele valem os padrões.

| Chave           | Padrão               | O que controla                     |
|-----------------|----------------------|------------------------------------|
| `DATABASE_URL`  | `sqlite:///./galaxia.db` | banco de dados                 |
| `CORS_ORIGINS`  | `*`                  | origens liberadas (separe por vírgula) |
| `MULTA_POR_DIA` | `3.5`                | multa por dia de atraso (R$)       |
| `DIAS_PLANO`    | `30`                 | duração de cada mensalidade (dias) |
| `ADMIN_EMAIL` / `ADMIN_SENHA` | vazio  | se preenchidos, criam o 1º admin no start |
| `VENDEDOR_EMAIL` / `VENDEDOR_SENHA` | vazio | se preenchidos, criam o 1º vendedor no start |
| `CONTAS_DEMO`   | `1`                  | `0` desliga as contas de demonstração (abaixo) |

### Contas de demonstração

Para a faculdade, o backend cria sozinho duas contas no start (se ainda não existirem):

| Conta | E-mail | Senha |
|-------|--------|-------|
| Admin | `admin@galaxia.com` | `admin12345` |
| Vendedor | `vendedor@galaxia.com` | `vendedor12345` |

As senhas são públicas de propósito. Num uso real, coloque `CONTAS_DEMO=0` no `.env`.
Não existe "código da equipe": vendedor é quem o admin promove em `PATCH /usuarios/{id}`, ou a conta de demonstração acima.

## Estrutura

```
backend/
  app/
    main.py              # cria o app, CORS, registra os routers
    regras.py            # regras de negócio puras: multa, bloqueio, plano vigente
    core/
      config.py          # lê o .env
      database.py        # engine, sessão e get_db
    models/              # tabelas SQLAlchemy (um arquivo por entidade)
    schemas/             # validação e serialização (Pydantic)
    services/            # lógica de cada módulo (consulta, valida, grava)
    routers/             # só HTTP: recebe a requisição e chama o service
    seeds/
      dados_iniciais.py  # dados de exemplo do primeiro start
  tests/
```

Fluxo de uma requisição: `router → service → (regras + models) → schema de resposta`.

## Regras de negócio

- **Vínculo de conta:** quem se cadastra no site (login) não é automaticamente o mesmo registro do `Cliente` de balcão.
  `POST /clientes/{id}/vincular-usuario` liga os dois, e só depois disso essa conta consegue avaliar títulos.
- **Papéis:** quem se cadastra no site é `cliente` (só pergunta e vê a vitrine). `vendedor` e `admin` acessam o balcão
  (clientes, aluguéis, vendas, estoque) e respondem perguntas. O admin promove vendedores em `PATCH /usuarios/{id}`.
  **Vendedor comum não entra na área do cliente** (`/meus-alugueis`, `/meu-plano`, `/favoritos`, fazer pergunta, avaliar): recebe 403.
  Cliente e admin entram. Quem é vendedor e admin ao mesmo tempo também entra.
- **Endereço:** usuário e cliente têm as colunas `cep`, `rua`, `numero`, `complemento`, `bairro` e `cidade`. A API recebe e devolve
  um objeto `endereco` (ou `null`). O CEP precisa ter 8 números e vai salvo como `00000-000`; se algum campo vier preenchido,
  `cep`, `rua`, `numero` e `cidade` são obrigatórios. A busca do endereço pelo CEP (ViaCEP) é feita pelo frontend.
- **Cliente alugando para si:** `POST /meus-alugueis` (qualquer conta logada) cria o cadastro de cliente ligado à conta, guarda
  telefone e endereço de entrega e abre o aluguel. `GET /meus-alugueis` lista só os aluguéis de quem está logado.
  As rotas `/alugueis` e `/clientes` continuam só para a equipe.
- **Clube pela própria conta:** `POST /meu-plano` (qualquer conta logada) assina ou troca o plano, cria o cadastro de cliente ligado à
  conta e guarda o telefone. `GET /meu-plano` mostra o plano e o vencimento. A mensalidade continua sendo paga no balcão.
- **Faixa do topo:** `GET /config/faixa` (público) e `PUT /config/faixa` (admin) mudam o texto da faixa vermelha ou a escondem.
- **Estoque:** alugar ou vender sem cópia disponível retorna 409. A devolução repõe 1 cópia.
  Toda mudança no estoque (cadastro, aluguel, devolução, venda, entrada, perda, ajuste) grava uma linha em
  `GET /estoque/movimentos`. `GET /estoque` mostra, por título, quantas cópias estão na prateleira, na rua e no total,
  e marca como `baixo` quem tem acervo total menor ou igual ao `estoque_minimo`. Títulos são `filme` ou `serie` (campo `tipo`).
- **Bloqueio:** cliente com aluguel em atraso não abre novo aluguel (409).
- **Multa:** `MULTA_POR_DIA` por dia de atraso, calculada até a devolução. O balcão pode
  informar outro valor em `multa` na devolução (ex.: `0` para perdoar).
- **Plano:** vale até `plano_vencimento` (`plano_status`: `sem_plano`, `ativo` ou `vencido`).
  Assinar ou trocar de plano define o vencimento para hoje + `DIAS_PLANO`;
  `POST /clientes/{id}/plano/renovar` cobra a próxima mensalidade. Plano vencido perde
  `dias_bonus` e `carencia_multa_dias` até renovar.
- **Limite mensal:** não bloqueia. `limite_atingido` avisa que a próxima locação é avulsa.
- **Aluguel em lote:** `POST /alugueis/lote` leva vários títulos de uma vez — se um
  falhar, nenhum é gravado.
- **Venda:** baixa definitiva no estoque, sem devolução. `GET /vendas/{id}/comprovante`
  devolve os dados do comprovante.
- **Exclusão:** cliente ou título com aluguel em aberto **ou** com histórico não pode ser
  excluído (409). Para tirar um título de circulação, zere o estoque.

A lista completa de rotas está em [`../rotas.md`](../rotas.md).
