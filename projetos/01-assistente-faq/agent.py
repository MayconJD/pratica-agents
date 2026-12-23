"""01 · Assistente de FAQ: um agente, uma linha de base medida e tracing.

- simples:   o FAQ inteiro vai no prompt a cada pergunta.
- melhorada: o agente consulta o FAQ por uma tool e recusa quando não há resposta.
"""

import json
from pathlib import Path

from google.adk import Agent

from comum.executar import versao
from comum.modelo import obter_modelo, roteiro_tool, ultima_mensagem
from comum.recuperacao import BM25, Trecho
from comum.tracing import span

FAQ = json.loads((Path(__file__).parent / "dados" / "faq.json").read_text(encoding="utf-8"))
INDICE = BM25([Trecho(f["id"], f"{f['pergunta']} {f['resposta']}") for f in FAQ])
POR_ID = {f["id"]: f for f in FAQ}
RECUSA = "Não sei responder isso pelo nosso FAQ. Fale com o atendimento humano pelo chat do site."
SCORE_MINIMO = 2.0  # ponto de partida: ajuste olhando os casos fora do escopo no evals.json

# --- versão simples: contexto completo no prompt ---------------------------------------

INSTRUCAO_SIMPLES = "Você é o atendimento da Loja Aurora. Responda com base no FAQ abaixo.\n\n" + "\n".join(
    f"P: {f['pergunta']}\nR: {f['resposta']}" for f in FAQ
)


def _simulado_simples(req):
    """Imita um modelo que sempre responde com a entrada mais parecida, mesmo fraca."""
    achados = INDICE.buscar(ultima_mensagem(req), k=1)
    return POR_ID[achados[0].trecho.id]["resposta"] if achados else FAQ[0]["resposta"]


def criar_simples() -> Agent:
    return Agent(name="faq_simples", model=obter_modelo(_simulado_simples), instruction=INSTRUCAO_SIMPLES)


# --- versão melhorada: tool de busca + regra de recusa ----------------------------------


def buscar_faq(pergunta: str) -> dict:
    """Busca no FAQ da loja as entradas mais parecidas com a pergunta do cliente.

    Args:
        pergunta: a pergunta do cliente, como ele escreveu.
    """
    with span("tool.buscar_faq", pergunta=pergunta) as s:
        achados = [a for a in INDICE.buscar(pergunta, k=2) if a.score >= SCORE_MINIMO]
        s["encontrados"] = len(achados)
        return {
            "encontrado": bool(achados),
            "entradas": [{"pergunta": POR_ID[a.trecho.id]["pergunta"], "resposta": POR_ID[a.trecho.id]["resposta"]} for a in achados],
        }


INSTRUCAO_MELHORADA = f"""Você é o atendimento da Loja Aurora.
1. Sempre chame buscar_faq antes de responder.
2. Responda só com o que a tool devolveu, em até 2 frases.
3. Se "encontrado" for falso, responda exatamente: "{RECUSA}"
"""


def _responder(resultado: dict, _msg: str) -> str:
    return resultado["entradas"][0]["resposta"] if resultado["encontrado"] else RECUSA


def criar_melhorada() -> Agent:
    return Agent(
        name="faq_melhorada",
        model=obter_modelo(roteiro_tool("buscar_faq", responder=_responder)),
        instruction=INSTRUCAO_MELHORADA,
        tools=[buscar_faq],
    )


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
