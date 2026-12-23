import asyncio
from pathlib import Path

from starlette.testclient import TestClient

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_simetrico_resolve_chamados_mistos_com_mais_saltos():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] == 1.0
    assert r["simples"]["acerto"] == 0.6  # os 2 mistos saem pela metade
    assert r["melhorada"]["chamadas_llm_medias"] > r["simples"]["chamadas_llm_medias"]


def test_servico_a2a_publica_o_agent_card():
    with TestClient(agent.app_financeiro()) as cliente:
        card = cliente.get("/.well-known/agent-card.json").json()
    assert card["name"] == "financeiro"
    assert "financeiros" in card["description"]


def test_coordenador_consome_especialista_remoto_via_a2a():
    import httpx
    from google.adk import Agent

    from comum.executar import executar_async
    from comum.modelo import ChamadaTool, ModeloSimulado

    async def rodar():
        app = agent.app_financeiro()
        async with app.router.lifespan_context(app):  # HTTP em memória: sem porta, sem rede
            cliente = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001")
            remoto = agent.financeiro_remoto(httpx_client=cliente)
            transferir = ModeloSimulado(roteiro=lambda r: ChamadaTool("transfer_to_agent", {"agent_name": "financeiro"}))
            return await executar_async(Agent(name="coord", model=transferir, sub_agents=[remoto]), "Fui cobrado duas vezes")

    assert "estorno" in asyncio.run(rodar()).texto
