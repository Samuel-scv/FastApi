from pydantic import BaseModel, ConfigDict, Field


class Faixa(BaseModel):
    """Faixa vermelha rolante do topo do site."""
    texto: str
    ativa: bool


class FaixaAtualizar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    texto: str = Field(max_length=300)
    ativa: bool
