import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_chunking_por_secao_tem_recall_maior_que_fixo():
    m = agent.medir_busca()
    assert m["secao"]["recall@3"] > m["fixo-40"]["recall@3"]


def test_resposta_cita_a_fonte():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] >= r["simples"]["acerto"]
    assert r["melhorada"]["acerto"] >= 0.8
