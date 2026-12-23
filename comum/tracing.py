"""Tracing mínimo e local: cada span vira uma linha JSON em .traces/<data>.jsonl.

É de propósito simples, para ensinar o que um trace contém. Para produção, o ADK
exporta OpenTelemetry (veja conceitos/observabilidade.md).
"""

from __future__ import annotations

import contextvars
import json
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

from comum import config

_trace_atual: contextvars.ContextVar[str | None] = contextvars.ContextVar("trace", default=None)
_span_atual: contextvars.ContextVar[str | None] = contextvars.ContextVar("span", default=None)


@contextmanager
def span(nome: str, **atributos: Any) -> Iterator[dict[str, Any]]:
    """Mede um trecho. Atributos extras podem ser adicionados ao dict devolvido."""
    trace_id = _trace_atual.get() or uuid.uuid4().hex[:16]
    span_id = uuid.uuid4().hex[:8]
    tok_t = _trace_atual.set(trace_id)
    tok_s = _span_atual.set(span_id)
    registro: dict[str, Any] = {
        "trace": trace_id,
        "span": span_id,
        "pai": None,
        "nome": nome,
        "inicio": datetime.now(UTC).isoformat(),
        **atributos,
    }
    registro["pai"] = _pai(tok_s)
    t0 = time.perf_counter()
    try:
        yield registro
        registro.setdefault("status", "ok")
    except Exception as exc:
        registro["status"] = "erro"
        registro["erro"] = repr(exc)
        raise
    finally:
        registro["duracao_s"] = round(time.perf_counter() - t0, 4)
        _span_atual.reset(tok_s)
        _trace_atual.reset(tok_t)
        _gravar(registro)


def _pai(token: contextvars.Token) -> str | None:
    anterior = token.old_value
    return None if anterior is contextvars.Token.MISSING else anterior


def _gravar(registro: dict[str, Any]) -> None:
    pasta = config.carregar().pasta_traces
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / f"{datetime.now():%Y-%m-%d}.jsonl"
    with arquivo.open("a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False, default=str) + "\n")


def ler(arquivo: str | None = None) -> list[dict[str, Any]]:
    pasta = config.carregar().pasta_traces
    alvo = pasta / arquivo if arquivo else max(pasta.glob("*.jsonl"), default=None)
    if not alvo or not alvo.exists():
        return []
    return [json.loads(linha) for linha in alvo.read_text(encoding="utf-8").splitlines() if linha]
