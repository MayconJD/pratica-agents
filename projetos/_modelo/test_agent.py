import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_evals_passam_com_modelo_simulado():
    resumos = asyncio.run(evals.comparar_versoes(PASTA))
    assert all(r["acerto"] == 1.0 for r in resumos.values())
