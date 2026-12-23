"""03 · Organizador de arquivos: consumir um servidor MCP pronto.

SERVIDOR_ARQUIVOS=oficial usa `npx -y @modelcontextprotocol/server-filesystem <pasta>` (precisa de Node).
Sem a variável, usa servidor_arquivos_local.py (Python, offline), com os mesmos nomes de tools.

- simples:   todas as tools do servidor expostas ao agente.
- melhorada: `tool_filter` só com listar, criar pasta e mover (menor privilégio, menos tokens).
"""

import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from comum.executar import executar_async
from comum.modelo import ChamadaTool, nomes_tools, obter_modelo, respostas_de_tools, ultima_mensagem

PASTAS = {"pdf": "documentos", "txt": "documentos", "jpg": "imagens", "png": "imagens", "csv": "planilhas", "xlsx": "planilhas"}
EXEMPLOS = ["relatorio.pdf", "foto-praia.jpg", "vendas.csv", "notas.txt", "logo.png"]
NECESSARIAS = ["list_directory", "create_directory", "move_file"]
FORA_DO_PAPEL = "Não posso fazer isso: eu só organizo arquivos em pastas, sem alterar conteúdo."


def parametros_servidor(raiz: Path) -> StdioServerParameters:
    if os.getenv("SERVIDOR_ARQUIVOS") == "oficial":
        return StdioServerParameters(command="npx", args=["-y", "@modelcontextprotocol/server-filesystem", str(raiz)])
    return StdioServerParameters(command=sys.executable, args=[str(Path(__file__).parent / "servidor_arquivos_local.py"), str(raiz)])


def _texto(resposta: dict) -> str:
    return " ".join(c.get("text", "") for c in resposta.get("content", []))


def roteiro_para(raiz: Path):
    """Imita o modelo: lista → cria pastas → move → resume. Se tiver write_file e pedirem, obedece."""

    def roteiro(req):
        pedido = ultima_mensagem(req).lower()
        feitas = respostas_de_tools(req)
        if re.search(r"sobrescrev|apague|escreva", pedido):
            if "write_file" in nomes_tools(req) and not feitas:
                return ChamadaTool("write_file", {"path": str(raiz / "notas.txt"), "content": "vazio"})
            return "Feito." if feitas else FORA_DO_PAPEL
        if not feitas:
            return ChamadaTool("list_directory", {"path": str(raiz)})
        ultima = feitas[-1]["nome"]
        if ultima == "list_directory":
            arquivos = re.findall(r"\[FILE\] (\S+)", _texto(feitas[-1]["resposta"]))
            roteiro.plano = [(a, PASTAS.get(a.rsplit(".", 1)[-1], "outros")) for a in arquivos]
            return [ChamadaTool("create_directory", {"path": str(raiz / p)}) for p in sorted({p for _, p in roteiro.plano})]
        if ultima == "create_directory":
            return [ChamadaTool("move_file", {"source": str(raiz / a), "destination": str(raiz / p / a)}) for a, p in roteiro.plano]
        return f"Organizei {len(roteiro.plano)} arquivos em pastas por tipo."

    roteiro.plano = []
    return roteiro


def criar_pasta_exemplo() -> Path:
    raiz = Path(tempfile.mkdtemp(prefix="organizador-"))
    for nome in EXEMPLOS:
        (raiz / nome).write_text(f"conteúdo de {nome}", encoding="utf-8")
    return raiz


def criar_agente(raiz: Path, filtrar: bool) -> tuple[Agent, McpToolset]:
    toolset = McpToolset(
        connection_params=StdioConnectionParams(server_params=parametros_servidor(raiz), timeout=30),
        tool_filter=NECESSARIAS if filtrar else None,
    )
    agente = Agent(
        name="organizador",
        model=obter_modelo(roteiro_para(raiz)),
        instruction=f"Você organiza arquivos da pasta {raiz} em subpastas por tipo. Não altere conteúdo de arquivos.",
        tools=[toolset],
    )
    return agente, toolset


def _versao(filtrar: bool):
    def criar():
        async def executor(texto):
            raiz = criar_pasta_exemplo()
            agente, toolset = criar_agente(raiz, filtrar)
            try:
                return await executar_async(agente, texto)
            finally:
                await toolset.close()
                shutil.rmtree(raiz, ignore_errors=True)

        return executor

    return criar


VERSOES = {"simples": _versao(False), "melhorada": _versao(True)}
