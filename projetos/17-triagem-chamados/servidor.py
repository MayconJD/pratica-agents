"""Sobe o especialista financeiro como serviço A2A de verdade, na porta 8001.

python projetos/17-triagem-chamados/servidor.py
curl http://localhost:8001/.well-known/agent-card.json
"""

import sys
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comum.projeto import carregar_agent  # noqa: E402

if __name__ == "__main__":
    uvicorn.run(carregar_agent(Path(__file__).parent).app_financeiro(8001), host="localhost", port=8001)
