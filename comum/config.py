"""Configuração lida do ambiente (.env). Nenhuma chave fica no código."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

try:  # python-dotenv vem com o ADK; se faltar, segue só com o ambiente
    from dotenv import load_dotenv

    load_dotenv(RAIZ / ".env")
except ImportError:  # pragma: no cover
    pass


def _float(nome: str) -> float | None:
    valor = os.getenv(nome)
    return float(valor) if valor else None


@dataclass(frozen=True)
class Config:
    modelo: str
    modelo_juiz: str
    embeddings: str
    preco_entrada_mtok: float | None
    preco_saida_mtok: float | None
    pasta_traces: Path

    @property
    def simulado(self) -> bool:
        return self.modelo == "simulado"


def carregar() -> Config:
    """Lê a configuração a cada chamada, para testes poderem trocar o ambiente."""
    return Config(
        modelo=os.getenv("MODELO", "simulado"),
        modelo_juiz=os.getenv("MODELO_JUIZ") or os.getenv("MODELO", "simulado"),
        embeddings=os.getenv("EMBEDDINGS", "hash"),
        preco_entrada_mtok=_float("PRECO_ENTRADA_USD_MTOK"),
        preco_saida_mtok=_float("PRECO_SAIDA_USD_MTOK"),
        pasta_traces=RAIZ / os.getenv("PASTA_TRACES", ".traces"),
    )
