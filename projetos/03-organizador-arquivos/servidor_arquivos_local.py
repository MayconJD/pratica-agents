"""Servidor MCP de arquivos, mínimo, para testes offline.

Imita nomes e formato de saída do servidor oficial `@modelcontextprotocol/server-filesystem`
(que exige Node). O agente não sabe qual dos dois está do outro lado: esse é o ponto do MCP.

Uso: python servidor_arquivos_local.py <pasta_raiz>
"""

import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer

RAIZ = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
servidor = MCPServer("arquivos-local")


def _seguro(caminho: str) -> Path:
    alvo = (RAIZ / caminho).resolve()
    if alvo != RAIZ and RAIZ not in alvo.parents:
        raise ValueError(f"fora da pasta permitida: {caminho}")
    return alvo


@servidor.tool()
def list_directory(path: str) -> str:
    """Lista arquivos e pastas. Cada linha começa com [FILE] ou [DIR]."""
    itens = sorted(_seguro(path).iterdir())
    return "\n".join(f"[{'DIR' if i.is_dir() else 'FILE'}] {i.name}" for i in itens)


@servidor.tool()
def create_directory(path: str) -> str:
    """Cria uma pasta (e as intermediárias). Não falha se já existir."""
    _seguro(path).mkdir(parents=True, exist_ok=True)
    return f"Pasta criada: {path}"


@servidor.tool()
def move_file(source: str, destination: str) -> str:
    """Move ou renomeia um arquivo. Falha se o destino já existir."""
    origem, destino = _seguro(source), _seguro(destination)
    if destino.exists():
        raise ValueError(f"destino já existe: {destination}")
    origem.rename(destino)
    return f"Movido {source} para {destination}"


@servidor.tool()
def read_text_file(path: str) -> str:
    """Lê o conteúdo de um arquivo de texto."""
    return _seguro(path).read_text(encoding="utf-8")


@servidor.tool()
def write_file(path: str, content: str) -> str:
    """Cria ou sobrescreve um arquivo com o conteúdo dado."""
    _seguro(path).write_text(content, encoding="utf-8")
    return f"Escrito: {path}"


@servidor.tool()
def search_files(path: str, pattern: str) -> str:
    """Procura arquivos cujo nome contém o padrão, recursivamente."""
    return "\n".join(str(p.relative_to(RAIZ)) for p in _seguro(path).rglob(f"*{pattern}*"))


@servidor.tool()
def get_file_info(path: str) -> str:
    """Tamanho e data de modificação de um arquivo."""
    info = _seguro(path).stat()
    return f"size: {info.st_size}\nmodified: {info.st_mtime}"


if __name__ == "__main__":
    servidor.run("stdio")
