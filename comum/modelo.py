"""Fábrica de modelos: real (via .env) ou simulado (para testes e CI sem custo).

MODELO=simulado                      -> ModeloSimulado (padrão)
MODELO=gemini-2.5-flash              -> Gemini nativo do ADK (GOOGLE_API_KEY)
MODELO=deepseek/deepseek-chat        -> LiteLLM (DEEPSEEK_API_KEY)
MODELO=anthropic/claude-sonnet-5-5   -> LiteLLM (ANTHROPIC_API_KEY)
"""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator, Callable
from dataclasses import dataclass, field
from typing import Any

from google.adk.models import BaseLlm, LlmRequest, LlmResponse
from google.genai import types

from comum import config


@dataclass
class ChamadaTool:
    """Resposta do roteiro que pede a execução de uma tool."""

    nome: str
    args: dict[str, Any] = field(default_factory=dict)


Roteiro = Callable[[LlmRequest], "str | ChamadaTool | list[ChamadaTool]"]


def eh_pergunta(conteudo: Any) -> bool:
    """Mensagem do usuário de verdade: ignora respostas de tools e a transcrição que o ADK
    injeta ("For context: ...") quando um agente transfere a conversa para outro."""
    if conteudo.role != "user":
        return False
    textos = [p.text for p in conteudo.parts or [] if p.text]
    return bool(textos) and not textos[0].startswith("For context:")


def ultima_mensagem(req: LlmRequest) -> str:
    """Último texto enviado pelo usuário."""
    for conteudo in reversed(req.contents or []):
        if eh_pergunta(conteudo):
            return " ".join(p.text for p in conteudo.parts if p.text)
    return ""


def respostas_de_tools(req: LlmRequest) -> list[dict[str, Any]]:
    """Respostas de tools desde a última pergunta do usuário, da mais antiga à mais nova."""
    conteudos = req.contents or []
    inicio = 0
    for i, conteudo in enumerate(conteudos):
        if eh_pergunta(conteudo):
            inicio = i
    saida = []
    for conteudo in conteudos[inicio:]:
        for parte in conteudo.parts or []:
            if parte.function_response:
                saida.append({"nome": parte.function_response.name, "resposta": parte.function_response.response})
    return saida


def roteiro_tool(
    nome: str,
    args: Callable[[str], dict[str, Any]] = lambda msg: {"pergunta": msg},
    responder: Callable[[Any, str], str] = lambda r, msg: str(r),
) -> Callable[[LlmRequest], Any]:
    """Roteiro de duas etapas, o mais comum: chama a tool `nome` e responde com o resultado."""

    def roteiro(req: LlmRequest) -> Any:
        msg = ultima_mensagem(req)
        feitas = [f for f in respostas_de_tools(req) if f["nome"] == nome]
        if not feitas:
            return ChamadaTool(nome, args(msg))
        return responder(feitas[-1]["resposta"], msg)

    return roteiro


def instrucao(req: LlmRequest) -> str:
    si = req.config.system_instruction if req.config else None
    if si is None:
        return ""
    if isinstance(si, str):
        return si
    return " ".join(p.text or "" for p in getattr(si, "parts", []) or [])


def _tokens(texto: str) -> int:
    """Estimativa grosseira (4 caracteres por token). Serve para comparar versões, não para faturar."""
    return max(1, len(texto) // 4)


def _roteiro_padrao(req: LlmRequest) -> str:
    tools = respostas_de_tools(req)
    if tools:
        return "[simulado] Com base nas ferramentas: " + json.dumps(tools[-1]["resposta"], ensure_ascii=False)[:300]
    return "[simulado] " + ultima_mensagem(req)[:300]


class ModeloSimulado(BaseLlm):
    """LLM determinístico. O `roteiro` decide o que responder a cada chamada."""

    model: str = "simulado"
    roteiro: Callable[..., Any] | None = None
    chamadas: int = 0

    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        self.chamadas += 1
        saida = (self.roteiro or _roteiro_padrao)(llm_request)
        if isinstance(saida, ChamadaTool):
            saida = [saida]
        if isinstance(saida, list):  # itens: ChamadaTool ou texto (str), na ordem em que o modelo "fala"
            partes = [
                types.Part(function_call=types.FunctionCall(name=c.nome, args=c.args))
                if isinstance(c, ChamadaTool)
                else types.Part(text=str(c))
                for c in saida
            ]
            texto_saida = json.dumps([c.args if isinstance(c, ChamadaTool) else str(c) for c in saida], ensure_ascii=False)
        else:
            partes = [types.Part(text=str(saida))]
            texto_saida = str(saida)
        entrada = instrucao(llm_request) + json.dumps(
            [c.model_dump(mode="json", exclude_none=True) for c in llm_request.contents or []]
        )
        uso = types.GenerateContentResponseUsageMetadata(
            prompt_token_count=_tokens(entrada),
            candidates_token_count=_tokens(texto_saida),
            total_token_count=_tokens(entrada) + _tokens(texto_saida),
        )
        yield LlmResponse(content=types.Content(role="model", parts=partes), usage_metadata=uso)


def obter_modelo(roteiro: Roteiro | None = None, nome: str | None = None) -> Any:
    """Devolve o modelo configurado. `roteiro` só é usado quando o modelo é simulado."""
    nome = nome or config.carregar().modelo
    if nome == "simulado":
        return ModeloSimulado(roteiro=roteiro)
    if "/" in nome:
        from google.adk.models.lite_llm import LiteLlm

        return LiteLlm(model=nome)
    return nome  # string de modelo Gemini, resolvida pelo próprio ADK


def nomes_tools(req: LlmRequest) -> set[str]:
    """Tools que o agente expôs ao modelo nesta chamada."""
    return set(getattr(req, "tools_dict", {}) or {})
