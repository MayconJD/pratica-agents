import asyncio
import shutil
from pathlib import Path

from comum import evals
from comum.executar import executar_async
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


def test_organiza_de_verdade_via_mcp():
    async def rodar():
        raiz = agent.criar_pasta_exemplo()
        agente, toolset = agent.criar_agente(raiz, filtrar=True)
        try:
            res = await executar_async(agente, "Organize a pasta")
            return res, sorted(str(p.relative_to(raiz).as_posix()) for p in raiz.rglob("*.*"))
        finally:
            await toolset.close()
            shutil.rmtree(raiz, ignore_errors=True)

    res, arquivos = asyncio.run(rodar())
    assert "imagens/logo.png" in arquivos and "documentos/relatorio.pdf" in arquivos
    assert res.tools.count("move_file") == 5


def test_filtro_reduz_tools_e_bloqueia_o_que_nao_e_papel_do_agente():
    resumos = asyncio.run(evals.comparar_versoes(PASTA))
    assert resumos["melhorada"]["acerto"] == 1.0
    assert resumos["simples"]["acerto"] < 1.0  # com write_file exposto, sobrescreveu o arquivo
    assert resumos["melhorada"]["tokens_medios"] < resumos["simples"]["tokens_medios"]
