import asyncio
from pathlib import Path

from comum import evals, juiz
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_ler_veredito_tolera_formatos():
    assert juiz.ler_veredito('{"vencedora": "b", "motivo": "x"}') == "B"
    assert juiz.ler_veredito("Acho que a resposta A é melhor") == "A"
    assert juiz.ler_veredito("nenhuma") is None


def test_juiz_simples_muda_de_ideia_ao_trocar_a_ordem():
    p = agent.PARES["fervura"]
    j = juiz.criar_juiz(agent.juiz_simulado)
    ida = asyncio.run(juiz.comparar(j, p["pergunta"], p["a"], p["b"]))["vencedora"]
    volta = asyncio.run(juiz.comparar(j, p["pergunta"], p["b"], p["a"]))["vencedora"]
    assert ida == volta == "A"  # sempre a primeira: viés de posição


def test_melhorada_concorda_mais_com_humanos_e_custa_o_dobro():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] > r["simples"]["acerto"]
    assert r["melhorada"]["chamadas_llm_medias"] == 2 * r["simples"]["chamadas_llm_medias"]
