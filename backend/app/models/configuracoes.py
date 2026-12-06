from sqlalchemy import Column, String, Text

from ..core.database import Base


class Configuracao(Base):
    """Ajustes do site editáveis pelo admin (chave -> valor em texto)."""
    __tablename__ = "configuracoes"

    chave = Column(String, primary_key=True)
    valor = Column(Text, nullable=False, default="")
