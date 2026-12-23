import asyncio
from pathlib import Path

from comum import evals
from comum.executar import executar
from comum.modelo import ModeloSimulado
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def custo(gw) -> float:
    return sum(item.get("custo", 0) for item in gw.log)


def test_roteamento_mantem_acerto_e_corta_custo():
    gw = agent.criar_gateway(usar_cache=False)
    for caso in evals.carregar_casos(PASTA):
        res = executar(agent.criar_melhorada(gw), caso["entrada"])
        assert not evals.avaliar(res, caso["criterios"]), caso["id"]
    rotas = [item["rota"] for item in gw.log]
    assert rotas.count("barato") == 4 and rotas.count("forte") == 2
    tudo_forte = sum(item["tokens"] for item in gw.log) / 1000 * agent.PESOS["forte"]
    assert custo(gw) < tudo_forte / 2


def test_cache_responde_repetida_sem_chamar_modelo():
    gw = agent.criar_gateway()
    executar(agent.criar_melhorada(gw), "O frete é grátis?")
    executar(agent.criar_melhorada(gw), "O frete é grátis?")
    assert [item["rota"] for item in gw.log] == ["barato", "cache"]


def test_fallback_quando_o_barato_cai():
    def quebrado(req):
        raise ConnectionError("provedor fora do ar")

    gw = agent.criar_gateway()
    gw.rotas["barato"] = ModeloSimulado(roteiro=quebrado)
    res = executar(agent.criar_melhorada(gw), "O Pix tem desconto?")
    assert "5%" in res.texto and [i["rota"] for i in gw.log] == ["barato", "forte"]


def test_orcamento_esgotado_recusa():
    gw = agent.criar_gateway(orcamento=0.0)
    res = executar(agent.criar_melhorada(gw), "O frete é grátis?")
    assert "orçamento" in res.texto


def test_evals_das_duas_versoes():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["simples"]["acerto"] == r["melhorada"]["acerto"] == 1.0
