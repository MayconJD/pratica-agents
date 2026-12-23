"""10 · Consulta a normas: RAG híbrido x GraphRAG x KAG sobre normas internas fictícias (NIL).

As normas se citam, se revogam e criam exceções (dados/normas.json). Cada versão entrega ao LLM
um conjunto diferente de evidências pela tool `consultar_normas`:

- simples:   RAG híbrido, top-2 trechos.
- graphrag:  trechos + vizinhança no grafo (normas citadas e exceções), sem as revogadas.
- melhorada: KAG. GraphRAG + passos lógicos explícitos (proibição → exceção → condição),
             devolvendo uma conclusão e a cadeia que a justifica.

No KAG real, a decomposição em passos é feita por um LLM planejador; aqui ela é código, para
que o teste seja determinístico e a cadeia fique visível.
"""

import json
import re
from pathlib import Path

from google.adk import Agent

from comum.executar import versao
from comum.modelo import obter_modelo, roteiro_tool
from comum.recuperacao import BM25, Hibrido, IndiceVetorial, Trecho

NORMAS = {n["id"]: n for n in json.loads((Path(__file__).parent / "dados" / "normas.json").read_text(encoding="utf-8"))}
TRECHOS = [Trecho(i, f"{n['id']} {n['titulo']}. {n['texto']}") for i, n in NORMAS.items()]
BUSCA = Hibrido([BM25(TRECHOS), IndiceVetorial(TRECHOS)])
REVOGADAS = {r for n in NORMAS.values() for r in n["revoga"]}


def _ev(ids) -> list[dict]:
    return [{"id": i, "texto": NORMAS[i]["texto"]} for i in ids]


def rag(pergunta: str) -> dict:
    return {"evidencias": _ev(a.trecho.id for a in BUSCA.buscar(pergunta, 2)), "cadeia": ["busca híbrida top-2"]}


def graphrag(pergunta: str) -> dict:
    sementes = [a.trecho.id for a in BUSCA.buscar(pergunta, 2)]
    ids, cadeia = list(sementes), [f"sementes: {sementes}"]
    for s in sementes:
        for n in NORMAS.values():
            if s in n["revoga"] and n["id"] not in ids:
                ids.append(n["id"])
                cadeia.append(f"{s} foi revogada por {n['id']}")
        for citada in NORMAS[s]["cita"]:
            if citada not in ids:
                ids.append(citada)
                cadeia.append(f"{s} cita {citada}")
        for n in NORMAS.values():
            if n["excecao_de"] == s and n["id"] not in ids:
                ids.append(n["id"])
                cadeia.append(f"{n['id']} é exceção de {s}")
    for r in [i for i in ids if i in REVOGADAS]:
        ids.remove(r)
        cadeia.append(f"{r} removida: revogada")
    return {"evidencias": _ev(ids), "cadeia": cadeia}


def kag(pergunta: str) -> dict:
    base = graphrag(pergunta)
    q = pergunta.lower()
    if not re.search(r"\bpode\b", q):
        return base
    cadeia = base["cadeia"] + []
    proibido = "sozinho" in q and "solvente" in q
    cadeia.append(f"regra NIL-04 (proíbe sozinho com solventes) se aplica: {proibido}")
    conclusao = "Pode, nenhuma norma proíbe."
    if proibido:
        conclusao = "Não pode: a NIL-04 proíbe."
        excecao = NORMAS["NIL-06"]["condicao"]
        hora = re.search(r"(\d{1,2})\s*h", q)
        tem_cert = excecao["certificacao"].lower() in q
        dentro = hora is not None and int(hora.group(1)) <= excecao["hora_max"]
        cadeia.append(f"exceção NIL-06: certificação {excecao['certificacao']}={tem_cert}, até {excecao['hora_max']}h={dentro}")
        if tem_cert and dentro:
            conclusao = "Pode, pela exceção da NIL-06."
    return {**base, "cadeia": cadeia, "conclusao": conclusao}


def responder(resultado: dict, pergunta: str) -> str:
    """Imita o LLM: usa a conclusão se houver; senão resume as evidências (e decide 'pode' pela primeira)."""
    if resultado.get("conclusao"):
        return f"{resultado['conclusao']} Evidências: " + "; ".join(e["id"] for e in resultado["evidencias"])
    textos = " ".join(f"{e['id']}: {e['texto']}" for e in resultado["evidencias"])
    if re.search(r"\bpode\b", pergunta.lower()):
        primeira = resultado["evidencias"][0]["texto"].lower()
        return ("Não pode. " if "proibido" in primeira else "Pode. ") + textos
    return textos


def criar_agente(estrategia, nome: str) -> Agent:
    def consultar_normas(pergunta: str) -> dict:
        """Consulta as normas internas do laboratório (NIL) e devolve as evidências relevantes.

        Args:
            pergunta: a dúvida sobre as normas, como foi feita.
        """
        return estrategia(pergunta)

    return Agent(
        name=nome,
        model=obter_modelo(roteiro_tool("consultar_normas", responder=responder)),
        instruction="Responda dúvidas sobre as normas do laboratório citando os códigos NIL. Use consultar_normas.",
        tools=[consultar_normas],
    )


VERSOES = {
    "simples": versao(lambda: criar_agente(rag, "normas_rag")),
    "graphrag": versao(lambda: criar_agente(graphrag, "normas_graphrag")),
    "melhorada": versao(lambda: criar_agente(kag, "normas_kag")),
}
root_agent = criar_agente(kag, "normas_kag")
