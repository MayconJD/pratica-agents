import asyncio
from pathlib import Path

from comum import evals
from comum.executar import executar
from comum.modelo import instrucao
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def prefixos(fabrica) -> list[str]:
    """Roda duas perguntas e devolve o system_instruction que o modelo recebeu em cada uma."""
    vistos = []
    alvo = fabrica()
    modelo = (alvo.root_agent if hasattr(alvo, "root_agent") else alvo).model

    def espiao(req):
        vistos.append(instrucao(req))
        return agent.roteiro_cag(req)

    modelo.roteiro = espiao
    executar(alvo, "luz laranja piscando")
    executar(alvo, "quanto tempo fica quente?")
    return vistos


def test_simples_muda_o_prefixo_e_quebra_o_cache():
    a, b = prefixos(agent.criar_simples)
    assert a != b


def test_melhorada_mantem_o_prefixo_identico():
    a, b = prefixos(agent.criar_melhorada)
    assert a == b and "Descalcificação" in a


def test_evals_passam_nas_duas_versoes():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["simples"]["acerto"] == r["melhorada"]["acerto"] == 1.0
