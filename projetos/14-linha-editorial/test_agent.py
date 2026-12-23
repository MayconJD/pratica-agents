import asyncio
from pathlib import Path

from comum import evals
from comum.executar import executar
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_workflow_refaz_uma_vez_e_publica():
    res = executar(agent.criar_melhorada(), "Tema: garrafa térmica")
    assert res.estado["voltas"] == 2
    assert res.texto.endswith(agent.CTA)


def test_revisores_sao_codigo_e_apontam_os_problemas():
    class Ctx:
        state = {"rascunho": "O fone é imperdível por R$ 150.00."}

    assert "imperdível" in agent.revisor_tom(Ctx())
    assert "199.00" in agent.revisor_fatos(Ctx())
    assert "Confira" in agent.revisor_seo(Ctx())


def test_workflow_cumpre_a_linha_editorial():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["simples"]["acerto"] == 0.0 and r["melhorada"]["acerto"] == 1.0
