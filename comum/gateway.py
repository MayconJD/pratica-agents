"""AI gateway mínimo, como um BaseLlm do ADK: rotas, fallback, cache, orçamento e log.

O agente usa `Gateway(...)` como `model=`. Para ele, é um modelo como outro qualquer.
Para produção, prefira um gateway dedicado (LiteLLM Proxy ou o da sua nuvem); este existe para
mostrar as peças e permitir medir cada uma.
"""

from __future__ import annotations

import hashlib
import json
import time
from collections.abc import AsyncGenerator, Callable
from typing import Any

from google.adk.models import BaseLlm, LlmRequest, LlmResponse
from google.genai import types

from comum.modelo import instrucao


def instanciar(modelo: Any) -> BaseLlm:
    """Strings de modelo (ex.: Gemini) viram instâncias pelo registro do ADK."""
    if isinstance(modelo, BaseLlm):
        return modelo
    from google.adk.models.registry import LLMRegistry

    return LLMRegistry.new_llm(modelo)


def _chave(req: LlmRequest) -> str:
    conteudo = instrucao(req) + json.dumps([c.model_dump(mode="json", exclude_none=True) for c in req.contents or []])
    return hashlib.sha256(conteudo.encode()).hexdigest()


class Gateway(BaseLlm):
    model: str = "gateway"
    rotas: dict[str, Any]
    roteador: Callable[..., Any]
    fallback: list[str] = []
    pesos: dict[str, float] = {}  # custo relativo por 1.000 tokens, por rota
    orcamento: float | None = None  # em unidades de `pesos`
    usar_cache: bool = True
    gasto: float = 0.0
    cache: dict[str, list[LlmResponse]] = {}
    log: list[dict[str, Any]] = []

    async def generate_content_async(self, llm_request: LlmRequest, stream: bool = False) -> AsyncGenerator[LlmResponse, None]:
        t0 = time.perf_counter()
        chave = _chave(llm_request)
        cacheavel = self.usar_cache and not llm_request.tools_dict  # com tools, a resposta depende de efeitos
        if cacheavel and chave in self.cache:
            self.log.append({"rota": "cache", "cache_hit": True, "custo": 0.0, "latencia_s": time.perf_counter() - t0})
            for r in self.cache[chave]:
                yield r
            return
        if self.orcamento is not None and self.gasto >= self.orcamento:
            self.log.append({"rota": None, "erro": "orçamento esgotado"})
            yield LlmResponse(error_code="ORCAMENTO", error_message="Orçamento do gateway esgotado.",
                              content=types.Content(role="model", parts=[types.Part(text="Não posso responder agora: orçamento esgotado.")]))
            return
        rota = await self._rota(llm_request)
        tentativas = [rota] + [f for f in self.fallback if f != rota]
        for nome in tentativas:
            try:
                respostas = [r async for r in instanciar(self.rotas[nome]).generate_content_async(llm_request, stream)]
            except Exception as exc:  # provedor caiu: tenta o próximo
                self.log.append({"rota": nome, "erro": repr(exc)})
                continue
            tokens = sum((r.usage_metadata.total_token_count or 0) for r in respostas if r.usage_metadata)
            custo = tokens / 1000 * self.pesos.get(nome, 0.0)
            self.gasto += custo
            self.log.append({"rota": nome, "pedida": rota, "cache_hit": False, "tokens": tokens, "custo": custo,
                             "latencia_s": time.perf_counter() - t0})
            if cacheavel:
                self.cache[chave] = respostas
            for r in respostas:
                yield r
            return
        yield LlmResponse(error_code="SEM_ROTA", error_message="Todas as rotas falharam.")

    async def _rota(self, req: LlmRequest) -> str:
        escolha = self.roteador(req)
        if hasattr(escolha, "__await__"):
            escolha = await escolha
        return escolha if escolha in self.rotas else next(iter(self.rotas))
