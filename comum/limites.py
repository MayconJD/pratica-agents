"""Limite de passos do loop do agente, como callback do ADK (before_model_callback)."""

from __future__ import annotations

from google.adk.models import LlmRequest, LlmResponse
from google.genai import types

from comum.modelo import eh_pergunta


def passos_ate_agora(llm_request: LlmRequest) -> int:
    """Número desta chamada ao modelo dentro da pergunta atual: 1 + respostas do modelo desde a pergunta.

    Conta pelo próprio contexto do agente, sem estado compartilhado. Assim, agentes em paralelo
    (parallel_worker) têm cada um o seu limite. Um contador em `temp:` seria compartilhado
    por toda a invocação e pararia todos juntos.
    """
    conteudos = llm_request.contents or []
    inicio = max((i for i, c in enumerate(conteudos) if eh_pergunta(c)), default=0)
    return 1 + sum(1 for c in conteudos[inicio:] if c.role == "model")


def limitar_passos(maximo: int, mensagem: str | None = None):
    """Devolve um callback que interrompe o agente na chamada `maximo + 1` ao modelo.

    A resposta de parada é honesta: diz que parou e por quê, em vez de inventar uma conclusão.
    """
    texto = mensagem or f"Parei após {maximo} passos sem concluir. Reformule a pergunta ou peça ajuda humana."

    def callback(callback_context, llm_request):
        if passos_ate_agora(llm_request) > maximo:
            return LlmResponse(content=types.Content(role="model", parts=[types.Part(text=texto)]))
        return None

    return callback
