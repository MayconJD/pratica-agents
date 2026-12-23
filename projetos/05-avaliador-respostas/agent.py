"""05 · Avaliador de respostas: um juiz LLM, seus vieses e como reduzi-los.

O "agente" deste projeto é o juiz. O eval mede a **concordância com o rótulo humano**.

- simples:   juiz compara A e B uma vez, sem referência.
- melhorada: juiz recebe a resposta de referência e julga nas duas ordens; se mudar de ideia
             ao trocar a ordem, o veredito vira "empate" (viés de posição detectado).

O roteiro simulado imita vieses conhecidos de juízes LLM (preferir a resposta mais longa e,
no empate, a primeira). Isso testa o mecanismo; o tamanho real dos vieses do SEU juiz é "a medir".
"""

import json
import re
from pathlib import Path

from comum import juiz
from comum.metricas import Resultado
from comum.modelo import ultima_mensagem
from comum.recuperacao import tokenizar

PARES = {p["id"]: p for p in json.loads((Path(__file__).parent / "dados" / "pares.json").read_text(encoding="utf-8"))}


def juiz_simulado(req):
    prompt = ultima_mensagem(req)
    a = re.search(r"Resposta A:\n(.*?)\n\nResposta B:", prompt, flags=re.S).group(1)
    b = re.search(r"Resposta B:\n(.*?)\n\nCritério:", prompt, flags=re.S).group(1)
    ref = re.search(r"Referência: (.*?)(?:\n|$)", prompt)
    if ref:  # com referência: escolhe a que mais concorda com ela
        termos = set(tokenizar(ref.group(1)))
        pa, pb = len(termos & set(tokenizar(a))), len(termos & set(tokenizar(b)))
        vencedora = "A" if pa > pb else "B" if pb > pa else "A"
    elif abs(len(a) - len(b)) > 0.3 * max(len(a), len(b)):
        vencedora = "A" if len(a) > len(b) else "B"  # viés de verbosidade
    else:
        vencedora = "A"  # viés de posição
    return json.dumps({"vencedora": vencedora, "motivo": "simulado"})


def _somar(resultados: list[Resultado], texto: str) -> Resultado:
    return Resultado(
        texto=texto,
        latencia_s=sum(r.latencia_s for r in resultados),
        tokens_entrada=sum(r.tokens_entrada for r in resultados),
        tokens_saida=sum(r.tokens_saida for r in resultados),
        chamadas_llm=sum(r.chamadas_llm for r in resultados),
    )


def criar_simples():
    agente = juiz.criar_juiz(juiz_simulado)

    async def executor(caso_id: str) -> Resultado:
        p = PARES[caso_id]
        v = await juiz.comparar(agente, p["pergunta"], p["a"], p["b"])
        return _somar([v["resultado"]], f"Vencedora: {v['vencedora']}")

    return executor


def criar_melhorada():
    agente = juiz.criar_juiz(juiz_simulado)

    async def executor(caso_id: str) -> Resultado:
        p = PARES[caso_id]
        rubrica = f"{juiz.RUBRICA_PADRAO}\nReferência: {p['referencia']}"
        v = await juiz.comparar_nas_duas_ordens(agente, p["pergunta"], p["a"], p["b"], rubrica)
        return _somar(v["resultados"], f"Vencedora: {v['vencedora']}")

    return executor


VERSOES = {"simples": criar_simples, "melhorada": criar_melhorada}
