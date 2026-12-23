"""14 · Linha editorial: workflow sequencial, paralelo e em laço (grafo do ADK 2.x).

Tarefa: escrever um post curto da Loja Aurora (fictícia) a partir de um tema, seguindo a linha
editorial: até 80 palavras, sem palavras proibidas, preço igual ao catálogo, com chamada para ação.

- simples:   um agente escreve o post numa chamada.
- melhorada: rascunho (LLM) → 3 revisores em paralelo (código) → junta → editor decide:
             publicar ou refazer o rascunho com o feedback (no máximo 3 voltas).

Os revisores são código, não LLM: quando a regra cabe em código, código é mais barato e previsível.
"""

import re

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import JoinNode

from comum.executar import versao
from comum.modelo import instrucao, obter_modelo

CATALOGO = {"tênis corrida": 289.90, "fone bluetooth": 199.00, "garrafa térmica": 79.90}
PROIBIDAS = ["imperdível", "milagroso", "garantido"]
CTA = "Confira na loja Aurora."
MAX_PALAVRAS = 80
MAX_VOLTAS = 3  # ponto de partida
LINHA = f"Até {MAX_PALAVRAS} palavras. Nunca use: {', '.join(PROIBIDAS)}. Preços do catálogo: {CATALOGO}. Termine com '{CTA}'"


def _produto(texto: str) -> str:
    return next((p for p in CATALOGO if p.split()[0] in texto.lower()), "garrafa térmica")


def roteiro_redator(req):
    """Imita um redator entusiasmado: o primeiro rascunho erra; com feedback na instrução, corrige."""
    tema = next((p.text for c in req.contents or [] for p in c.parts or [] if p.text), "")  # 1ª mensagem: o tema
    prod = _produto(tema)
    if "Feedback:" in instrucao(req):
        return f"Nosso {prod} chegou para facilitar sua rotina, por R$ {CATALOGO[prod]:.2f}. {CTA}"
    return f"O {prod} é simplesmente imperdível! Qualidade garantida por apenas R$ {CATALOGO[prod] - 10:.2f}."


def criar_simples() -> Agent:
    return Agent(name="redator_unico", model=obter_modelo(roteiro_redator), instruction=f"Escreva o post. {LINHA}")


# --- workflow ----------------------------------------------------------------------------


def _instrucao_rascunho(ctx) -> str:
    base = f"Escreva o post da Loja Aurora sobre o tema recebido. {LINHA}"
    fb = ctx.state.get("feedback")
    return base + (f"\nFeedback: {fb}" if fb else "")


def _rascunho() -> Agent:
    return Agent(name="rascunho", model=obter_modelo(roteiro_redator), instruction=_instrucao_rascunho, output_key="rascunho")


def revisor_tom(ctx: Context) -> str:
    achadas = [p for p in PROIBIDAS if p in ctx.state["rascunho"].lower()]
    return f"remova: {', '.join(achadas)}" if achadas else "ok"


def revisor_fatos(ctx: Context) -> str:
    texto = ctx.state["rascunho"]
    prod = _produto(texto)
    precos = [float(p.replace(",", ".")) for p in re.findall(r"R\$ ?(\d+[.,]\d{2})", texto)]
    return "ok" if all(abs(p - CATALOGO[prod]) < 0.01 for p in precos) else f"preço do {prod} é R$ {CATALOGO[prod]:.2f}"


def revisor_seo(ctx: Context) -> str:
    texto = ctx.state["rascunho"]
    problemas = []
    if len(texto.split()) > MAX_PALAVRAS:
        problemas.append(f"corte para {MAX_PALAVRAS} palavras")
    if CTA not in texto:
        problemas.append(f"termine com '{CTA}'")
    return "; ".join(problemas) or "ok"


def editor(ctx: Context, node_input: dict):
    voltas = ctx.state.get("voltas", 0) + 1
    ctx.state["voltas"] = voltas
    problemas = [f"{nome}: {v}" for nome, v in node_input.items() if v != "ok"]
    if problemas and voltas < MAX_VOLTAS:
        ctx.state["feedback"] = " | ".join(problemas)
        return Event(output=ctx.state["feedback"], route="refazer")
    return Event(output=ctx.state["rascunho"], route="publicar")


def publicar(ctx: Context, node_input: str) -> str:
    return node_input


def criar_melhorada() -> Workflow:
    rascunho = _rascunho()
    junta = JoinNode(name="junta")
    return Workflow(
        name="linha_editorial",
        edges=[
            ("START", rascunho, (revisor_tom, revisor_fatos, revisor_seo), junta, editor),
            (editor, {"refazer": rascunho, "publicar": publicar}),
        ],
    )


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
