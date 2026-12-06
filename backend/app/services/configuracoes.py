from sqlalchemy.orm import Session

from .. import models, schemas

FAIXA_TEXTO_PADRAO = (
    "*** PROMOCAO RELAMPAGO: ALUGUE 2 FITAS E LEVE A 3a POR 1 REAL !!! "
    "*** DEVOLVA A FITA REBOBINADA, POR FAVOR !!! *** ABERTO ATE AS 23H TODOS OS DIAS ***"
)


def _ler(db: Session, chave: str, padrao: str) -> str:
    linha = db.get(models.Configuracao, chave)
    return linha.valor if linha else padrao


def _gravar(db: Session, chave: str, valor: str) -> None:
    linha = db.get(models.Configuracao, chave)
    if linha:
        linha.valor = valor
    else:
        db.add(models.Configuracao(chave=chave, valor=valor))


def obter_faixa(db: Session) -> schemas.Faixa:
    return schemas.Faixa(
        texto=_ler(db, "faixa_texto", FAIXA_TEXTO_PADRAO),
        ativa=_ler(db, "faixa_ativa", "1") == "1",
    )


def salvar_faixa(db: Session, dados: schemas.FaixaAtualizar) -> schemas.Faixa:
    _gravar(db, "faixa_texto", dados.texto)
    _gravar(db, "faixa_ativa", "1" if dados.ativa else "0")
    db.commit()
    return obter_faixa(db)
