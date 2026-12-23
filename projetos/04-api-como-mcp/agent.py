"""04 · API própria como MCP: a mesma lógica servida como function tool e como servidor MCP.

- function_tool: o agente importa as funções e as chama no mesmo processo.
- mcp:           o agente sobe servidor_pedidos.py por stdio e usa as tools via McpToolset.

A pergunta da decisão não é "qual é melhor", e sim "o reuso compensa o processo extra?".
"""

import json
import re
import sys
from pathlib import Path

from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from comum.executar import versao
from comum.modelo import ChamadaTool, obter_modelo, respostas_de_tools, ultima_mensagem
from comum.projeto import carregar_modulo

SERVIDOR = Path(__file__).parent / "servidor_pedidos.py"
api = carregar_modulo(SERVIDOR)

INSTRUCAO = "Você consulta pedidos da Loja Aurora. Use as tools. Se o pedido não existir, diga 'Não encontrei o pedido'."


def _dados(resposta: dict) -> dict:
    """Function tool devolve o dict; MCP devolve {'content': [{'text': '<json>'}]}. Normaliza os dois."""
    estruturado = resposta.get("structuredContent")
    if isinstance(estruturado, dict):
        return estruturado.get("result", estruturado)
    if "content" in resposta:
        try:
            return json.loads(resposta["content"][0]["text"])
        except (KeyError, IndexError, json.JSONDecodeError):
            return {"encontrado": False}
    return resposta


def roteiro(req):
    pergunta = ultima_mensagem(req)
    feitas = respostas_de_tools(req)
    if not feitas:
        if m := re.search(r"[\w.]+@[\w.]+", pergunta):
            return ChamadaTool("pedidos_do_cliente", {"email": m.group(0)})
        m = re.search(r"\b[A-Za-z]\d{4}\b", pergunta)
        return ChamadaTool("consultar_pedido", {"numero": m.group(0) if m else pergunta})
    d = _dados(feitas[-1]["resposta"])
    if not d.get("encontrado"):
        return "Não encontrei o pedido informado."
    if "pedidos" in d:
        return "Pedidos: " + ", ".join(f"{p['numero']} ({p['status']})" for p in d["pedidos"])
    return f"O pedido {d['numero']} está {d['status']}."


def criar_function_tool() -> Agent:
    return Agent(name="pedidos_local", model=obter_modelo(roteiro), instruction=INSTRUCAO,
                 tools=[api.consultar_pedido, api.pedidos_do_cliente])


def criar_toolset() -> McpToolset:
    parametros = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    return McpToolset(connection_params=StdioConnectionParams(server_params=parametros, timeout=30))


def criar_mcp() -> Agent:
    return Agent(name="pedidos_mcp", model=obter_modelo(roteiro), instruction=INSTRUCAO, tools=[criar_toolset()])


VERSOES = {"function_tool": versao(criar_function_tool), "mcp": versao(criar_mcp)}
root_agent = criar_function_tool()
