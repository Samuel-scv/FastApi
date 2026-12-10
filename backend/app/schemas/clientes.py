from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .alugueis import Aluguel
from .endereco import Endereco, EnderecoEntrada
from .vendas import Venda


class ClienteBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1)
    email: str = ""
    telefone: str = ""
    documento: str = ""
    endereco: Optional[Endereco] = None
    plano_id: Optional[int] = None


class MeuPlanoAssinar(BaseModel):
    """Quem está logado assinando o clube: o cadastro de cliente é criado/ligado à conta."""
    model_config = ConfigDict(str_strip_whitespace=True)

    plano_id: int
    telefone: str = Field(min_length=8, max_length=30)


class VincularUsuario(BaseModel):
    usuario_id: int


class ClienteCriar(ClienteBase):
    endereco: Optional[EnderecoEntrada] = None


class ClienteAtualizar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: Optional[str] = Field(min_length=1, default=None)
    email: Optional[str] = None
    telefone: Optional[str] = None
    documento: Optional[str] = None
    endereco: Optional[EnderecoEntrada] = None
    plano_id: Optional[int] = None


class Cliente(ClienteBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    plano_vencimento: Optional[date] = None
    plano_status: str = "sem_plano"      # sem_plano | ativo | vencido
    bloqueado: bool = False              # tem aluguel em atraso
    locacoes_no_mes: int = 0
    limite_mensal: Optional[int] = None  # do plano vigente
    limite_atingido: bool = False
    usuario_id: Optional[int] = None  # conta do site vinculada, se houver


class RenovacaoPlano(BaseModel):
    cliente_id: int
    plano: str
    valor_cobrado: float
    vencimento_anterior: Optional[date] = None
    novo_vencimento: date


class HistoricoCliente(BaseModel):
    cliente: Cliente
    alugueis: list[Aluguel]
    vendas: list[Venda]
