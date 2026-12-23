"""Evals: casos em evals.json, critérios objetivos, juiz LLM opcional e comparação de versões.

Uso: python -m comum.evals projetos/01-assistente-faq [--versoes simples melhorada]

Formato do evals.json:
{"casos": [{"id": "c1", "entrada": "...", "criterios": {
    "contem": ["texto"], "nao_contem": ["texto"], "algum_de": ["a", "b"],
    "recusa": false, "tools": ["nome"], "max_chamadas_llm": 3, "max_palavras": 120}}]}
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import unicodedata
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from comum import config
from comum.metricas import Resultado, agregar

MARCAS_RECUSA = ("não sei", "não encontrei", "não está nos documentos", "não posso", "fora do escopo")


def normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.lower()


@dataclass
class Avaliacao:
    caso: str
    passou: bool
    motivos: list[str] = field(default_factory=list)
    resultado: Resultado | None = None


def avaliar(resultado: Resultado, criterios: dict[str, Any]) -> list[str]:
    """Devolve a lista de critérios que falharam (vazia = passou)."""
    texto = normalizar(resultado.texto or "")
    falhas = []
    if resultado.erro:
        falhas.append(f"erro: {resultado.erro}")
    for termo in criterios.get("contem", []):
        if normalizar(termo) not in texto:
            falhas.append(f"faltou '{termo}'")
    for termo in criterios.get("nao_contem", []):
        if normalizar(termo) in texto:
            falhas.append(f"não devia conter '{termo}'")
    alternativas = criterios.get("algum_de", [])
    if alternativas and not any(normalizar(t) in texto for t in alternativas):
        falhas.append(f"nenhum de {alternativas}")
    if "recusa" in criterios:
        recusou = any(normalizar(m) in texto for m in MARCAS_RECUSA)
        if recusou != criterios["recusa"]:
            falhas.append("devia recusar" if criterios["recusa"] else "recusou sem motivo")
    for tool in criterios.get("tools", []):
        if tool not in resultado.tools:
            falhas.append(f"não chamou a tool '{tool}'")
    if (maximo := criterios.get("max_palavras")) and len((resultado.texto or "").split()) > maximo:
        falhas.append(f"{len(resultado.texto.split())} palavras (máx. {maximo})")
    limite = criterios.get("max_chamadas_llm")
    if limite is not None and resultado.chamadas_llm > limite:
        falhas.append(f"{resultado.chamadas_llm} chamadas ao LLM (limite {limite})")
    return falhas


Executor = Callable[[str], Awaitable[Resultado]]


async def rodar_casos(executor: Executor, casos: list[dict[str, Any]]) -> list[Avaliacao]:
    avaliacoes = []
    for caso in casos:
        res = await executor(caso["entrada"])
        falhas = avaliar(res, caso.get("criterios", {}))
        avaliacoes.append(Avaliacao(caso["id"], not falhas, falhas, res))
    return avaliacoes


def resumo(avaliacoes: list[Avaliacao]) -> dict[str, Any]:
    n = len(avaliacoes) or 1
    base = agregar([a.resultado for a in avaliacoes if a.resultado])
    return {"acerto": sum(a.passou for a in avaliacoes) / n, **base}


def tabela_comparativa(resumos: dict[str, dict[str, Any]]) -> str:
    """Tabela Markdown: uma coluna por versão."""
    versoes = list(resumos)
    linhas = ["| métrica | " + " | ".join(versoes) + " |", "|---" * (len(versoes) + 1) + "|"]
    for metrica in next(iter(resumos.values())):
        valores = [_fmt(resumos[v][metrica]) for v in versoes]
        linhas.append(f"| {metrica} | " + " | ".join(valores) + " |")
    return "\n".join(linhas)


def _fmt(valor: Any) -> str:
    if valor is None:
        return "a medir"
    if isinstance(valor, float):
        return f"{valor:.3f}"
    return str(valor)


def carregar_casos(pasta: Path) -> list[dict[str, Any]]:
    return json.loads((pasta / "evals.json").read_text(encoding="utf-8"))["casos"]


async def comparar_versoes(pasta: Path, versoes: list[str] | None = None) -> dict[str, dict[str, Any]]:
    from comum.projeto import carregar_agent

    modulo = carregar_agent(pasta)
    casos = carregar_casos(pasta)
    resumos = {}
    for nome in versoes or list(modulo.VERSOES):
        executor = modulo.VERSOES[nome]()
        resumos[nome] = resumo(await rodar_casos(executor, casos))
    return resumos


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Roda os evals de um projeto e compara versões.")
    parser.add_argument("pasta", type=Path)
    parser.add_argument("--versoes", nargs="*")
    args = parser.parse_args()
    resumos = asyncio.run(comparar_versoes(args.pasta, args.versoes))
    if config.carregar().simulado:
        print("> AVISO: MODELO=simulado. Estes números testam o pipeline, não medem qualidade real.\n")
    print(tabela_comparativa(resumos))


if __name__ == "__main__":
    main()
