import asyncio
from pathlib import Path

from comum import evals, tracing
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_tool_encontra_e_recusa():
    assert agent.buscar_faq("prazo para trocar")["encontrado"]
    assert not agent.buscar_faq("senha do wi-fi")["encontrado"]


def test_melhorada_passa_em_todos_os_casos():
    resumos = asyncio.run(evals.comparar_versoes(PASTA, ["melhorada"]))
    assert resumos["melhorada"]["acerto"] == 1.0


def test_simples_falha_fora_do_escopo_e_gasta_mais_contexto():
    resumos = asyncio.run(evals.comparar_versoes(PASTA))
    simples, melhorada = resumos["simples"], resumos["melhorada"]
    assert simples["acerto"] < 1.0  # sem regra de recusa, responde o que não sabe
    assert simples["chamadas_llm_medias"] < melhorada["chamadas_llm_medias"]  # a tool custa uma ida a mais


def test_trace_registra_a_tool(tmp_path, monkeypatch):
    monkeypatch.setenv("PASTA_TRACES", str(tmp_path))
    asyncio.run(agent.VERSOES["melhorada"]()("tem frete grátis?"))
    nomes = [s["nome"] for s in tracing.ler()]
    assert "tool.buscar_faq" in nomes and "agente" in nomes
