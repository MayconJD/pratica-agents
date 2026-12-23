"""19 · Central de modelos: AI gateway com roteamento por dificuldade, cache, fallback e orçamento.

Usa o FAQ do projeto 01 como conhecimento. Perguntas simples pedem um fato; compostas pedem dois.

- simples:   tudo vai para o modelo forte (MODELO_FORTE).
- melhorada: `comum.gateway.Gateway` como modelo do agente. Um classificador local decide a rota
             (barato ou forte), respostas repetidas saem do cache, e se o barato falhar o forte assume.

Os PESOS são custos relativos ilustrativos (forte = 10x barato), não preços. Para custo real,
use os preços do seu provedor e `python -m comum.evals` com `PRECO_*` no .env.
"""

import os
from pathlib import Path

from google.adk import Agent
from google.adk.labs.classifiers import Choice

from comum.classificador import ClassificadorLocal
from comum.executar import versao
from comum.gateway import Gateway
from comum.modelo import obter_modelo, ultima_mensagem
from comum.projeto import carregar_agent

p01 = carregar_agent(Path(__file__).parent.parent / "01-assistente-faq")
PESOS = {"barato": 1.0, "forte": 10.0}  # ilustrativo: unidades relativas por 1.000 tokens
DIFICULDADE = Choice(
    instructions="A pergunta pede um fato ou vários?",
    criteria={"simples": "uma pergunta direta sobre um único assunto",  # empate cai aqui (primeira opção)
              "composta": "também, além, compare, duas perguntas"},
)


def _respostas(pergunta: str, k: int) -> str:
    achados = p01.INDICE.buscar(pergunta, k=k)
    return " ".join(p01.POR_ID[a.trecho.id]["resposta"] for a in achados) or p01.RECUSA


def roteiro_forte(req):
    """Imita o modelo forte: cobre até duas partes da pergunta."""
    return _respostas(ultima_mensagem(req), 2)


def roteiro_barato(req):
    """Imita o modelo barato: responde bem uma parte só."""
    return _respostas(ultima_mensagem(req), 1)


def modelo(nome: str):
    real = os.getenv("MODELO_FORTE" if nome == "forte" else "MODELO_BARATO")
    return obter_modelo(roteiro_forte if nome == "forte" else roteiro_barato, nome=real)


async def rotear(req) -> str:
    resp = await ClassificadorLocal().classify(input=ultima_mensagem(req), questions={"d": DIFICULDADE})
    return "forte" if resp.answers["d"].choice == "composta" else "barato"


INSTRUCAO = "Você é o atendimento da Loja Aurora. Responda só com base no FAQ."


def criar_simples() -> Agent:
    return Agent(name="tudo_no_forte", model=modelo("forte"), instruction=INSTRUCAO)


def criar_gateway(**extra) -> Gateway:
    return Gateway(rotas={"barato": modelo("barato"), "forte": modelo("forte")}, roteador=rotear,
                   fallback=["forte"], pesos=PESOS, **extra)


def criar_melhorada(gateway: Gateway | None = None) -> Agent:
    return Agent(name="com_gateway", model=gateway or criar_gateway(), instruction=INSTRUCAO)


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
