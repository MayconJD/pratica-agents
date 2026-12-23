"""08 · Suporte técnico: RAG híbrido (BM25 + vetorial) e reranking.

Clientes escrevem códigos exatos ("E-204") e também descrições vagas ("luz piscando laranja").

- simples:   busca vetorial, top-3.
- hibrido:   BM25 + vetorial fundidos por RRF, top-3.
- melhorada: híbrido traz 12 candidatos, reranker reordena e só 3 vão ao prompt.

Medir a busca:  python projetos/08-suporte-tecnico/agent.py
"""

import json
from pathlib import Path

from google.adk import Agent

from comum.classificador import cobertura
from comum.executar import versao
from comum.modelo import obter_modelo, roteiro_tool
from comum.recuperacao import BM25, Hibrido, IndiceVetorial, avaliar_busca, fatiar_por_secao, rerank_sobreposicao

DADOS = Path(__file__).parent / "dados"
TRECHOS = fatiar_por_secao((DADOS / "kb.md").read_text(encoding="utf-8"), "kb.md")
CONSULTAS = json.loads((DADOS / "consultas.json").read_text(encoding="utf-8"))
K, CANDIDATOS = 3, 12  # pontos de partida


class ComRerank:
    """Busca ampla + reranker. A interface é a mesma de qualquer buscador: buscar(consulta, k)."""

    def __init__(self, base, candidatos: int = CANDIDATOS):
        self.base, self.candidatos = base, candidatos

    def buscar(self, consulta: str, k: int = K):
        return rerank_sobreposicao(consulta, self.base.buscar(consulta, self.candidatos), k)


def buscadores() -> dict:
    vetorial = IndiceVetorial(TRECHOS)
    hibrido = Hibrido([BM25(TRECHOS), vetorial])
    return {"vetorial": vetorial, "hibrido": hibrido, "hibrido+rerank": ComRerank(hibrido)}


def criar_agente(buscador, nome: str) -> Agent:
    def buscar_suporte(pergunta: str) -> dict:
        """Busca artigos da base de suporte do roteador Aurora R5, inclusive por código de erro (ex.: E-204).

        Args:
            pergunta: a descrição do problema ou o código de erro, como o cliente escreveu.
        """
        return {"artigos": [a.trecho.texto for a in buscador.buscar(pergunta, K)]}

    def responder(r: dict, msg: str) -> str:
        return max(r["artigos"], key=lambda t: cobertura(msg, t))

    return Agent(
        name=nome,
        model=obter_modelo(roteiro_tool("buscar_suporte", responder=responder)),
        instruction="Você é o suporte do roteador Aurora R5. Chame buscar_suporte e responda com o passo a passo do artigo.",
        tools=[buscar_suporte],
    )


VERSOES = {nome: versao(lambda b=b, n=nome: criar_agente(b, n.replace("+", "_"))) for nome, b in buscadores().items()}
VERSOES = {"simples": VERSOES["vetorial"], "hibrido": VERSOES["hibrido"], "melhorada": VERSOES["hibrido+rerank"]}
root_agent = criar_agente(buscadores()["hibrido+rerank"], "suporte")


def medir_busca() -> dict:
    return {nome: avaliar_busca(b, CONSULTAS, K) for nome, b in buscadores().items()}


def recomendar_nivel(medidas: dict, ganho_minimo: float = 0.05) -> str:
    """O nível mais simples cujo MRR fica a menos de `ganho_minimo` do melhor (ponto de partida).

    A ordem de `medidas` vai do mais simples ao mais complexo.
    """
    melhor = max(m["mrr"] for m in medidas.values())
    return next(nome for nome, m in medidas.items() if melhor - m["mrr"] < ganho_minimo)


if __name__ == "__main__":
    for nome, m in medir_busca().items():
        print(f"{nome:<16} " + "  ".join(f"{k}={v:.2f}" for k, v in m.items()))
    print("recomendado:", recomendar_nivel(medir_busca()))
