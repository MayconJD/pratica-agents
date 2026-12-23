import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_tools_calculam_certo():
    assert agent.calcular_preco("garrafa térmica", 50) == {"total": 3595.5, "desconto": 0.1}
    assert agent.calcular_prazo("Recife")["dias_uteis"] == 7


def test_mesmo_acerto_custo_maior_e_a_decisao_e_um_agente():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["um_agente"]["acerto"] == r["varios_agentes"]["acerto"] == 1.0
    assert r["varios_agentes"]["chamadas_llm_medias"] > r["um_agente"]["chamadas_llm_medias"]
    assert agent.decidir(r).startswith("um agente")
