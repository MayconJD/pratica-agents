"""Juiz LLM: compara duas respostas com uma rubrica. Usado nos projetos 05 e 20.

Use MODELO_JUIZ diferente de MODELO para reduzir autopreferência.
"""

from __future__ import annotations

import json
import re
from typing import Any

from google.adk import Agent

from comum import config
from comum.executar import executar_async
from comum.modelo import obter_modelo

RUBRICA_PADRAO = "Correção factual primeiro; depois se responde exatamente o que foi perguntado. Tamanho não conta."


def prompt_par(pergunta: str, a: str, b: str, rubrica: str = RUBRICA_PADRAO) -> str:
    return (
        f"Pergunta: {pergunta}\n\nResposta A:\n{a}\n\nResposta B:\n{b}\n\n"
        f"Critério: {rubrica}\nResponda só com JSON: {{\"vencedora\": \"A\" ou \"B\", \"motivo\": \"...\"}}"
    )


def ler_veredito(texto: str) -> str | None:
    m = re.search(r"\{.*\}", texto or "", flags=re.S)
    if m:
        try:
            v = json.loads(m.group(0)).get("vencedora", "").strip().upper()
            return v if v in {"A", "B"} else None
        except json.JSONDecodeError:
            pass
    m = re.search(r"\b([AB])\b", texto or "")
    return m.group(1) if m else None


def criar_juiz(roteiro: Any = None, instrucao: str = "Você é um avaliador imparcial e rigoroso.") -> Agent:
    return Agent(name="juiz", model=obter_modelo(roteiro, nome=config.carregar().modelo_juiz), instruction=instrucao)


async def comparar(juiz: Agent, pergunta: str, a: str, b: str, rubrica: str = RUBRICA_PADRAO) -> dict[str, Any]:
    res = await executar_async(juiz, prompt_par(pergunta, a, b, rubrica))
    return {"vencedora": ler_veredito(res.texto), "resultado": res}


async def comparar_nas_duas_ordens(juiz: Agent, pergunta: str, a: str, b: str, rubrica: str = RUBRICA_PADRAO) -> dict[str, Any]:
    """Mitiga viés de posição: só aceita o veredito se ele sobreviver à troca de ordem."""
    ida = await comparar(juiz, pergunta, a, b, rubrica)
    volta = await comparar(juiz, pergunta, b, a, rubrica)
    traduzido = {"A": "B", "B": "A"}.get(volta["vencedora"])
    consistente = ida["vencedora"] is not None and ida["vencedora"] == traduzido
    return {
        "vencedora": ida["vencedora"] if consistente else "empate",
        "consistente": consistente,
        "resultados": [ida["resultado"], volta["resultado"]],
    }
