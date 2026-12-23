import asyncio
from pathlib import Path

from comum import evals
from comum.executar import executar
from comum.modelo import ChamadaTool
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def teimoso(_req):
    """Modelo que nunca se dá por satisfeito: repete a mesma busca para sempre."""
    return ChamadaTool("buscar", {"consulta": "ônibus"})


def test_evals_passam_nas_duas_versoes():
    resumos = asyncio.run(evals.comparar_versoes(PASTA))
    assert all(r["acerto"] == 1.0 for r in resumos.values())


def test_limite_de_passos_interrompe_o_loop():
    res = executar(agent.criar_melhorada(teimoso), "horário do ônibus")
    assert len(res.tools) == agent.MAX_PASSOS
    assert "Parei após" in res.texto


def test_sem_limite_o_loop_gasta_muito_mais():
    sem = executar(agent.criar_simples(teimoso), "horário do ônibus")
    com = executar(agent.criar_melhorada(teimoso), "horário do ônibus")
    assert sem.tokens_entrada > 10 * com.tokens_entrada
