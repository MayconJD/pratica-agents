import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_gate_recusa_fora_do_acervo_e_responde_dentro():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] > r["simples"]["acerto"]
    assert r["melhorada"]["chamadas_llm_medias"] < r["simples"]["chamadas_llm_medias"]  # recusa não chama LLM


def test_curva_de_limiar_mostra_a_troca():
    curva = asyncio.run(agent.curva_limiar(evals.carregar_casos(PASTA)))
    assert curva[0]["recusa_correta"] <= curva[-1]["recusa_correta"]
    assert curva[0]["recusa_indevida"] <= curva[-1]["recusa_indevida"]
