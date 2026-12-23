import asyncio
from pathlib import Path

import pytest

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_dividir_valida_a_saida_do_planejador():
    assert agent.dividir('["a?", "b?"]') == ["a?", "b?"]
    with pytest.raises(ValueError):
        agent.dividir('{"nao": "lista"}')


def test_equipe_cobre_os_subtemas_que_o_pesquisador_unico_perde():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] == 1.0
    assert r["simples"]["acerto"] == 0.0
    assert r["melhorada"]["chamadas_llm_medias"] > 3 * r["simples"]["chamadas_llm_medias"]
