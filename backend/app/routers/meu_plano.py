from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..core.auth import exigir_cliente
from ..core.database import get_db
from ..services import clientes as service

router = APIRouter(prefix="/meu-plano", tags=["meu-plano"])


@router.get("", response_model=Optional[schemas.Cliente])
def meu_plano(usuario: models.Usuario = Depends(exigir_cliente), db: Session = Depends(get_db)):
    """Cadastro de cliente de quem está logado, com o plano e o vencimento. `null` se ainda não tem."""
    return service.meu_cadastro(db, usuario)


@router.post("", response_model=schemas.Cliente)
def assinar_clube(
    dados: schemas.MeuPlanoAssinar,
    usuario: models.Usuario = Depends(exigir_cliente),
    db: Session = Depends(get_db),
):
    """Assina (ou troca) o plano do clube na própria conta. A mensalidade é paga no balcão."""
    return service.assinar_meu_plano(db, usuario, dados)
