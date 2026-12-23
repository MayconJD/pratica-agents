"""Classificadores na interface do ADK (google.adk.labs.classifiers): local e gratuito, ou Jev.

- `ClassificadorLocal`: probabilidades por sobreposição lexical. Sem rede, sem chave. É a
  alternativa comum ao Jev; serve para ensinar a interface e como linha de base.
- `obter_classificador()`: usa o Jev (TypesafeClassifier, experimental) se TYPESAFE_API_KEY existir.

As probabilidades do classificador local NÃO são calibradas. Calibre com seus dados.
"""

from __future__ import annotations

import math
import os
from typing import Any

from google.adk.labs.classifiers import (
    BaseClassifier,
    Binary,
    BinaryAnswer,
    Choice,
    ChoiceAnswer,
    ClassifierResponse,
)

from comum.recuperacao import tokenizar


def _texto(valor: Any) -> str:
    if isinstance(valor, str):
        return valor
    if isinstance(valor, dict):
        return " ".join(_texto(v) for v in valor.values())
    if isinstance(valor, list | tuple):
        return " ".join(_texto(v) for v in valor)
    partes = getattr(valor, "parts", None)
    if partes:
        return " ".join(p.text or "" for p in partes)
    return str(valor)


def cobertura(pergunta: str, evidencia: str) -> float:
    """Fração dos termos da pergunta que aparecem na evidência (0 a 1)."""
    termos = set(tokenizar(pergunta))
    if not termos:
        return 0.0
    return len(termos & set(tokenizar(evidencia))) / len(termos)


class ClassificadorLocal(BaseClassifier):
    """Binary: se a entrada tem 'pergunta' e 'trechos', P = cobertura da pergunta pelos trechos.
    Choice: P(rótulo) = softmax da sobreposição entre a entrada e o rótulo + critério."""

    temperatura: float = 0.15

    def __init__(self, **dados: Any):
        dados.setdefault("model", "local-lexical")
        super().__init__(**dados)

    async def classify(self, *, input: Any, questions: dict[str, Any]) -> ClassifierResponse:
        respostas = {}
        for nome, q in questions.items():
            if isinstance(q, Binary):
                respostas[nome] = BinaryAnswer(probability=self._binaria(input))
            elif isinstance(q, Choice):
                respostas[nome] = self._escolha(input, q)
        return ClassifierResponse(answers=respostas, model_version="local-lexical")

    def _binaria(self, entrada: Any) -> float:
        if isinstance(entrada, dict) and "pergunta" in entrada:
            return round(cobertura(entrada["pergunta"], _texto(entrada.get("trechos", ""))), 4)
        return 0.5  # sem estrutura, o local não sabe: devolve incerteza máxima

    def _escolha(self, entrada: Any, q: Choice) -> ChoiceAnswer:
        termos = set(tokenizar(_texto(entrada)))
        brutos = {}
        for rotulo, criterio in q.criteria.items():
            alvo = set(tokenizar(f"{rotulo} {_texto(criterio or '')}"))
            brutos[rotulo] = len(termos & alvo) / (len(alvo) ** 0.5 or 1)
        exp = {r: math.exp(v / self.temperatura) for r, v in brutos.items()}
        total = sum(exp.values())
        probs = {r: round(v / total, 4) for r, v in exp.items()}
        return ChoiceAnswer(choice=max(probs, key=probs.get), probabilities=probs)


def obter_classificador() -> BaseClassifier:
    if os.getenv("TYPESAFE_API_KEY"):
        from google.adk.integrations.typesafe import TypesafeClassifier

        return TypesafeClassifier()
    return ClassificadorLocal()
