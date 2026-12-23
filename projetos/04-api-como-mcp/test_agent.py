import asyncio
from pathlib import Path

from comum import evals
from comum.executar import executar_async
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_logica_do_servidor():
    assert agent.api.consultar_pedido("a1002")["status"] == "em transporte"
    assert not agent.api.consultar_pedido("DROP TABLE")["encontrado"]


def test_servidor_mcp_lista_e_executa_tools():
    async def rodar():
        toolset = agent.criar_toolset()
        try:
            nomes = sorted(t.name for t in await toolset.get_tools())
            ag = agent.Agent(name="t", model=agent.obter_modelo(agent.roteiro), instruction="", tools=[toolset])
            res = await executar_async(ag, "status do pedido A1001?")
            return nomes, res
        finally:
            await toolset.close()

    nomes, res = asyncio.run(rodar())
    assert nomes == ["consultar_pedido", "pedidos_do_cliente"]
    assert "entregue" in res.texto


def test_evals_function_tool():
    resumos = asyncio.run(evals.comparar_versoes(PASTA, ["function_tool"]))
    assert resumos["function_tool"]["acerto"] == 1.0
