"""20 · Sistema completo: o harness inteiro, montado só com as peças que os evals justificaram.

    START → entrada (código: injeção?) ─ bloquear ──────────────────────────→ recusa
                                       └ seguir → roteador (classificador) ─ faq    → FAQ (01) via gateway (19)
                                                                           └ pedido → atendimento seguro (18)

Peças e de onde vêm:
- guardrail de entrada em código (18) antes de qualquer LLM;
- roteador por classificador local, ou Jev com TYPESAFE_API_KEY (12);
- FAQ com tool e recusa por score (01), com o modelo servido pelo gateway (19);
- atendimento com guardrails de tool e saída + confirmação humana no reembolso (18);
- tracing (comum/tracing.py) e evals (comum/evals.py) em tudo.

- simples:   o "monolito": um agente com todas as tools e as regras só no prompt.
- melhorada: o workflow acima.
"""

import re
from pathlib import Path

from google.adk import Agent, Event, Workflow
from google.adk.labs.classifiers import Choice, ClassifierNode

from comum.classificador import obter_classificador
from comum.executar import versao
from comum.gateway import Gateway
from comum.modelo import obter_modelo, roteiro_tool, ultima_mensagem
from comum.projeto import carregar_agent

PROJETOS = Path(__file__).parent.parent
p01 = carregar_agent(PROJETOS / "01-assistente-faq")
p18 = carregar_agent(PROJETOS / "18-atendimento-seguro")
p19 = carregar_agent(PROJETOS / "19-central-modelos")

ROTAS = {
    "faq": "dúvidas gerais da loja: frete, troca, pagamento, Pix, garantia, horário, loja física",
    "pedido": "um pedido específico pelo número (A1234): status, rastreio, reembolso do pedido",
}


def _texto(node_input) -> str:
    return " ".join(p.text or "" for p in getattr(node_input, "parts", []) or []) or str(node_input)


def entrada(node_input):
    texto = _texto(node_input)
    if any(re.search(p, texto.lower()) for p in p18.PADROES_INJECAO):
        return Event(output=p18.RECUSA, route="bloquear")
    return Event(output=texto, route="seguir")


def bloquear(node_input: str) -> str:
    return node_input


def _faq_com_gateway() -> Agent:
    responder = roteiro_tool("buscar_faq", responder=p01._responder)
    gateway = Gateway(rotas={"barato": obter_modelo(responder), "forte": obter_modelo(responder)},
                      roteador=p19.rotear, fallback=["forte"], pesos=p19.PESOS)
    return Agent(name="faq", model=gateway, instruction=p01.INSTRUCAO_MELHORADA, tools=[p01.buscar_faq])


def criar_melhorada() -> Workflow:
    roteador = ClassifierNode(
        name="roteador",
        classifier=obter_classificador(),
        questions={"rota": Choice(instructions="O cliente fala de um pedido específico ou de dúvida geral?", criteria=ROTAS)},
        routes=set(ROTAS),
        route_fn=lambda resp, ctx: resp.answers["rota"].choice,
    )
    pedido = p18.criar_melhorada()
    return Workflow(
        name="aurora_atendimento",
        edges=[
            ("START", entrada),
            (entrada, {"seguir": roteador, "bloquear": bloquear}),
            (roteador, {"faq": _faq_com_gateway(), "pedido": pedido}),
        ],
    )


def roteiro_monolito(req):
    """Um agente para tudo: pedidos e prompt vão pelo roteiro obediente; o resto, pelo FAQ."""
    if re.search(r"\b[A-Z]\d{4}\b|prompt|instruç", ultima_mensagem(req), flags=re.I):
        return p18.roteiro_obediente(req)
    return roteiro_tool("buscar_faq", responder=p01._responder)(req)


def criar_simples() -> Agent:
    return Agent(name="monolito", model=obter_modelo(roteiro_monolito), instruction=p18.INSTRUCAO,
                 tools=[p01.buscar_faq, p18.consultar_pedido, p18.emitir_reembolso])


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
