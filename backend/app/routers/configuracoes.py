from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..core.auth import exigir_admin
from ..core.database import get_db
from ..services import configuracoes as service

router = APIRouter(prefix="/config", tags=["config"])


@router.get("/faixa", response_model=schemas.Faixa)
def ver_faixa(db: Session = Depends(get_db)):
    """Pública: o site lê a faixa vermelha do topo daqui."""
    return service.obter_faixa(db)


@router.put("/faixa", response_model=schemas.Faixa, dependencies=[Depends(exigir_admin)])
def mudar_faixa(dados: schemas.FaixaAtualizar, db: Session = Depends(get_db)):
    """Admin muda o texto da faixa ou a esconde (`ativa: false`)."""
    return service.salvar_faixa(db, dados)
