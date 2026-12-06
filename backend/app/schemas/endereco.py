"""Endereço: na API é um objeto (cep, rua, numero, complemento, bairro, cidade); no banco são colunas."""
import re
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

_CAMPOS = ("cep", "rua", "numero", "complemento", "bairro", "cidade")


class Endereco(BaseModel):
    """Como o endereço sai da API. Sem regras: mostra o que estiver no banco (inclusive dados antigos)."""
    cep: str = ""
    rua: str = ""
    numero: str = ""
    complemento: str = ""
    bairro: str = ""
    cidade: str = ""


class EnderecoEntrada(Endereco):
    """Como o endereço entra na API: com limites e validação."""
    model_config = ConfigDict(str_strip_whitespace=True)

    cep: str = Field(default="", max_length=9)
    rua: str = Field(default="", max_length=120)
    numero: str = Field(default="", max_length=20)
    complemento: str = Field(default="", max_length=80)
    bairro: str = Field(default="", max_length=80)
    cidade: str = Field(default="", max_length=80)

    @field_validator("cep")
    @classmethod
    def cep_valido(cls, v: str) -> str:
        if not v:
            return v
        digitos = re.sub(r"\D", "", v)
        if len(digitos) != 8:
            raise ValueError("O CEP precisa ter 8 números.")
        return f"{digitos[:5]}-{digitos[5:]}"

    @model_validator(mode="after")
    def completo(self) -> "EnderecoEntrada":
        # vazio vale (sem endereço); preenchido pela metade não
        if any(getattr(self, c) for c in _CAMPOS) and not all(getattr(self, c) for c in ("cep", "rua", "numero", "cidade")):
            raise ValueError("Endereço incompleto: informe CEP, rua, número e cidade.")
        return self


def aplicar(destino, e: Optional[Endereco]) -> None:
    """Copia o endereço para as colunas de um usuário/cliente (vazio limpa as colunas)."""
    for c in _CAMPOS:
        setattr(destino, c, getattr(e, c) if e else "")
