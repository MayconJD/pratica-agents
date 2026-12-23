"""Métricas de uma execução e agregação de várias."""

from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from typing import Any

from comum import config


@dataclass
class Resultado:
    """O que uma execução de agente produziu e quanto custou."""

    texto: str = ""
    saida: Any = None
    latencia_s: float = 0.0
    tokens_entrada: int = 0
    tokens_saida: int = 0
    chamadas_llm: int = 0
    tools: list[str] = field(default_factory=list)
    erro: str | None = None
    estado: dict[str, Any] = field(default_factory=dict)

    @property
    def custo_usd(self) -> float | None:
        return custo_usd(self.tokens_entrada, self.tokens_saida)


def custo_usd(tokens_entrada: int, tokens_saida: int) -> float | None:
    """Custo pelos preços do .env. Sem preço configurado, devolve None ("a medir")."""
    cfg = config.carregar()
    if cfg.preco_entrada_mtok is None or cfg.preco_saida_mtok is None:
        return None
    return (tokens_entrada * cfg.preco_entrada_mtok + tokens_saida * cfg.preco_saida_mtok) / 1_000_000


def percentil(valores: list[float], p: float) -> float:
    if not valores:
        return 0.0
    ordenados = sorted(valores)
    indice = min(len(ordenados) - 1, round(p / 100 * (len(ordenados) - 1)))
    return ordenados[indice]


def agregar(resultados: list[Resultado]) -> dict[str, Any]:
    """Resumo usado nas comparações entre versões."""
    n = len(resultados) or 1
    latencias = [r.latencia_s for r in resultados]
    custos = [r.custo_usd for r in resultados]
    return {
        "execucoes": len(resultados),
        "taxa_falha": sum(r.erro is not None for r in resultados) / n,
        "latencia_p50_s": statistics.median(latencias) if latencias else 0.0,
        "latencia_p95_s": percentil(latencias, 95),
        "tokens_medios": sum(r.tokens_entrada + r.tokens_saida for r in resultados) / n,
        "chamadas_llm_medias": sum(r.chamadas_llm for r in resultados) / n,
        "custo_total_usd": None if any(c is None for c in custos) else sum(custos),
    }
