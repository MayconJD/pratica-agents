"""Roda um agente ou workflow do ADK e devolve um `Resultado` com métricas."""

from __future__ import annotations

import asyncio
import time
from typing import Any

from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types

from comum.metricas import Resultado
from comum.tracing import span

APP = "estudos-llm"


async def executar_async(
    agente: Any,
    texto: str,
    estado: dict[str, Any] | None = None,
    runner: InMemoryRunner | None = None,
    sessao_id: str | None = None,
    usuario: str = "aluno",
) -> Resultado:
    """Envia `texto` a um agente, workflow ou App. Passe `runner` e `sessao_id` para continuar a conversa."""
    if runner is None:
        runner = InMemoryRunner(app=agente) if isinstance(agente, App) else InMemoryRunner(agent=agente, app_name=APP)
    app_name = runner.app_name
    if sessao_id is None:
        sessao = await runner.session_service.create_session(app_name=app_name, user_id=usuario, state=estado or {})
        sessao_id = sessao.id
    mensagem = types.Content(role="user", parts=[types.Part(text=texto)])
    res = Resultado()
    t0 = time.perf_counter()
    with span("agente", agente=getattr(agente, "name", "?"), entrada=texto[:200]) as s:
        try:
            async for ev in runner.run_async(user_id=usuario, session_id=sessao_id, new_message=mensagem):
                _acumular(res, ev)
        except Exception as exc:  # a falha é métrica, não só exceção
            res.erro = repr(exc)
        res.latencia_s = time.perf_counter() - t0
        s.update(
            tokens_entrada=res.tokens_entrada,
            tokens_saida=res.tokens_saida,
            chamadas_llm=res.chamadas_llm,
            tools=res.tools,
            erro=res.erro,
        )
    sessao = await runner.session_service.get_session(app_name=app_name, user_id=usuario, session_id=sessao_id)
    res.estado = dict(sessao.state) if sessao else {}
    return res


def _acumular(res: Resultado, ev: Any) -> None:
    if ev.usage_metadata:
        res.chamadas_llm += 1
        res.tokens_entrada += ev.usage_metadata.prompt_token_count or 0
        res.tokens_saida += ev.usage_metadata.candidates_token_count or 0
    if ev.content and ev.content.parts:
        for parte in ev.content.parts:
            if parte.function_call:
                res.tools.append(parte.function_call.name)
            elif parte.text and ev.author != "user" and not getattr(parte, "thought", False):
                res.texto = parte.text
    if getattr(ev, "output", None) is not None:
        res.saida = ev.output
        if isinstance(ev.output, str):
            res.texto = ev.output


def versao(fabrica: Any, estado: dict[str, Any] | None = None) -> Any:
    """Transforma uma fábrica de agente na entrada de `VERSOES` usada pelos evals.

    Cada chamada da fábrica cria um agente novo; cada pergunta usa uma sessão nova.
    """

    def criar():
        agente = fabrica()
        return lambda texto: executar_async(agente, texto, estado)

    return criar


def executar(agente: Any, texto: str, estado: dict[str, Any] | None = None) -> Resultado:
    """Versão síncrona, para scripts e testes."""
    return asyncio.run(executar_async(agente, texto, estado))
