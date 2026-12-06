from sqlalchemy import Column, String

CAMPOS_ENDERECO = ("cep", "rua", "numero", "complemento", "bairro", "cidade")


class EnderecoMixin:
    """Colunas de endereço, iguais em usuarios e clientes."""
    cep = Column(String, nullable=False, default="")
    rua = Column(String, nullable=False, default="")
    numero = Column(String, nullable=False, default="")
    complemento = Column(String, nullable=False, default="")
    bairro = Column(String, nullable=False, default="")
    cidade = Column(String, nullable=False, default="")

    @property
    def endereco(self) -> dict | None:
        """Endereço como objeto para a API; None quando nada foi preenchido."""
        dados = {c: getattr(self, c) or "" for c in CAMPOS_ENDERECO}
        return dados if any(dados.values()) else None
