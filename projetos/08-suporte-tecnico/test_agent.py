import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_mede_os_tres_niveis_e_recomenda_o_mais_simples_que_basta():
    medidas = agent.medir_busca()
    assert list(medidas) == ["vetorial", "hibrido", "hibrido+rerank"]
    assert agent.recomendar_nivel(medidas) == "vetorial"  # com embeddings lexicais, subir de nível não ganha


def test_recomendacao_sobe_quando_ha_ganho():
    falso = {"a": {"mrr": 0.5}, "b": {"mrr": 0.7}, "c": {"mrr": 0.72}}
    assert agent.recomendar_nivel(falso) == "b"


def test_evals_da_versao_melhorada():
    r = asyncio.run(evals.comparar_versoes(PASTA, ["melhorada"]))
    # "visitas" e "zerar" falham: vocabulário diferente do artigo, e embedding lexical não resolve sinônimo
    assert r["melhorada"]["acerto"] >= 0.6
