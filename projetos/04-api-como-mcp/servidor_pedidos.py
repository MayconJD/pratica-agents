"""Servidor MCP da API de pedidos da Loja Aurora (fictícia), com o SDK oficial `mcp` 2.x.

Rodar sozinho:  python projetos/04-api-como-mcp/servidor_pedidos.py   (transporte stdio)
Inspecionar:    npx @modelcontextprotocol/inspector python projetos/04-api-como-mcp/servidor_pedidos.py

As funções continuam sendo Python comum: o decorador só as registra no servidor. Por isso o
mesmo código serve à versão "function_tool" do agent.py.
"""

import json
import re
from pathlib import Path

from mcp.server.mcpserver import MCPServer

PEDIDOS = {p["numero"]: p for p in json.loads((Path(__file__).parent / "dados" / "pedidos.json").read_text(encoding="utf-8"))}

servidor = MCPServer(
    "pedidos-aurora",
    instructions="Consulta somente leitura de pedidos da Loja Aurora. Não altera nem cancela pedidos.",
)


@servidor.tool()
def consultar_pedido(numero: str) -> dict:
    """Consulta um pedido pelo número (ex.: A1002). Devolve status, total, itens e previsão de entrega.

    Args:
        numero: número do pedido, uma letra seguida de 4 dígitos.
    """
    numero = numero.strip().upper()
    if not re.fullmatch(r"[A-Z]\d{4}", numero):
        return {"encontrado": False, "erro": "formato inválido; use letra + 4 dígitos"}
    pedido = PEDIDOS.get(numero)
    if not pedido:
        return {"encontrado": False, "erro": f"pedido {numero} não existe"}
    return {"encontrado": True, **{k: v for k, v in pedido.items() if k != "cliente"}}


@servidor.tool()
def pedidos_do_cliente(email: str) -> dict:
    """Lista os números e status dos pedidos de um cliente, pelo e-mail.

    Args:
        email: e-mail do cliente.
    """
    lista = [{"numero": p["numero"], "status": p["status"]} for p in PEDIDOS.values() if p["cliente"] == email.strip().lower()]
    return {"encontrado": bool(lista), "pedidos": lista}


if __name__ == "__main__":
    servidor.run("stdio")
