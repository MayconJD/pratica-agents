import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_classificador_acerta_as_rotas_do_eval():
    from google.adk.labs.classifiers import Choice

    from comum.classificador import ClassificadorLocal

    esperado = {"sql": "vendas", "rag": "politicas", "cag": "manual", "kag": "normas"}
    q = {"fonte": Choice(instructions="fonte?", criteria=agent.ROTAS)}
    for caso in evals.carregar_casos(PASTA):
        resp = asyncio.run(ClassificadorLocal().classify(input=caso["entrada"], questions=q))
        assert resp.answers["fonte"].choice == esperado[caso["id"].split("-")[0]], caso["id"]


def test_roteamento_por_classificador_economiza_chamadas():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] == r["simples"]["acerto"] == 1.0
    assert r["melhorada"]["chamadas_llm_medias"] < r["simples"]["chamadas_llm_medias"]
