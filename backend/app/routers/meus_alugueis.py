from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..core.auth import exigir_cliente
from ..core.database import get_db
from ..services import alugueis as service

router = APIRouter(prefix="/meus-alugueis", tags=["meus-alugueis"])


@router.get("", response_model=list[schemas.Aluguel])
def meus_alugueis(usuario: models.Usuario = Depends(exigir_cliente), db: Session = Depends(get_db)):
    """Aluguéis de quem está logado (qualquer conta, não só equipe)."""
    return service.listar_meus(db, usuario)


@router.post("", response_model=schemas.Aluguel, status_code=201)
def alugar_para_mim(
    dados: schemas.MeuAluguelCriar,
    usuario: models.Usuario = Depends(exigir_cliente),
    db: Session = Depends(get_db),
):
    """Cliente logado aluga um título. Cria o cadastro de cliente dele na primeira vez."""
    return service.registrar_meu(db, usuario, dados)
