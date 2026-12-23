import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_estado_user_sobrevive_entre_sessoes():
    executor = agent.VERSOES["melhorada"]()
    res = asyncio.run(executor("Errei frações.\n---\nErrei frações.\n---\nO que devo revisar hoje?"))
    assert res.estado["user:erros"] == {"frações": 2}


def test_memoria_supera_o_tutor_sem_memoria():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] == 1.0
    assert r["simples"]["acerto"] == 0.0
