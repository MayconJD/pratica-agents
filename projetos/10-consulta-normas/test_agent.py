import asyncio
from pathlib import Path

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_graphrag_remove_revogada_e_segue_citacao():
    ids = [e["id"] for e in agent.graphrag("Até que horas é permitido o acesso ao laboratório?")["evidencias"]]
    assert "NIL-03" not in ids and "NIL-05" in ids
    ids = [e["id"] for e in agent.graphrag("equipamentos para manusear solventes")["evidencias"]]
    assert "NIL-01" in ids


def test_kag_explica_a_cadeia_da_excecao():
    r = agent.kag("Um técnico T2 pode trabalhar sozinho com solventes às 19h?")
    assert r["conclusao"].startswith("Não pode")
    assert any("NIL-06" in passo for passo in r["cadeia"])


def test_cada_nivel_acerta_mais():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["simples"]["acerto"] < r["graphrag"]["acerto"] < r["melhorada"]["acerto"] == 1.0
