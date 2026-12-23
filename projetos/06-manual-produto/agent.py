"""06 · Manual de produto: CAG (o manual inteiro no contexto) e cache de contexto.

O manual (~500 palavras) cabe com folga na janela. Não há busca: o modelo lê tudo.
A diferença entre as versões é **onde** fica o que varia, e isso decide se o cache funciona.

- simples:   instrução começa com data e hora → o prefixo muda a cada chamada → cache miss sempre.
- melhorada: manual em `static_instruction` (prefixo fixo) + data no fim + `ContextCacheConfig` no App.

O cache de contexto do ADK atua em modelos Gemini. Em outros provedores, o prefixo estável
ainda ajuda o cache automático de prompt, quando o provedor oferece.
"""

from datetime import datetime
from pathlib import Path

from google.adk import Agent
from google.adk.agents.context_cache_config import ContextCacheConfig
from google.adk.apps import App

from comum.executar import versao
from comum.modelo import instrucao, obter_modelo, ultima_mensagem
from comum.recuperacao import BM25, fatiar_por_secao

MANUAL = (Path(__file__).parent / "dados" / "manual.md").read_text(encoding="utf-8")
SECOES = fatiar_por_secao(MANUAL, "manual.md")
INDICE = BM25(SECOES)
BASE = "Você é o suporte da Cafeteira Aurora CX-200. Responda só com o que está no manual abaixo; se não estiver, diga que não está no manual.\n\n"
FORA = "Não encontrei isso no manual da CX-200."


def roteiro_cag(req):
    """Imita um modelo que lê o manual do contexto. Se o manual não estiver no prompt, não sabe responder."""
    if "Descalcificação" not in instrucao(req):
        return "Não sei: o manual não está no meu contexto."
    achados = INDICE.buscar(ultima_mensagem(req), k=1)
    if not achados or achados[0].score < 2.0:  # ponto de partida, calibrado no evals.json
        return FORA
    return achados[0].trecho.texto.split("\n", 1)[-1]


def _agora(_ctx=None) -> str:
    return datetime.now().isoformat(timespec="microseconds")


def criar_simples() -> Agent:
    return Agent(
        name="manual_simples",
        model=obter_modelo(roteiro_cag),
        instruction=lambda ctx: f"Agora: {_agora()}\n{BASE}{MANUAL}",
    )


def criar_melhorada() -> App:
    agente = Agent(
        name="manual_cag",
        model=obter_modelo(roteiro_cag),
        static_instruction=BASE + MANUAL,  # prefixo fixo: vai para o system_instruction
        instruction=lambda ctx: f"Data de hoje: {_agora()[:10]}",  # o que varia vai no fim
    )
    cache = ContextCacheConfig(min_tokens=0, ttl_seconds=600, cache_intervals=20)  # pontos de partida
    return App(name="manual_cag", root_agent=agente, context_cache_config=cache)


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada().root_agent
