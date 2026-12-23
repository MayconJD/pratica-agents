"""07 · Busca em documentos: RAG básico, chunking e recall.

Acervo: políticas internas da empresa fictícia Nimbus (dados/docs). Busca vetorial local.

- simples:   chunking fixo de 40 palavras, sem sobreposição (corta frases ao meio).
- melhorada: chunking por seção do Markdown (cada trecho é uma ideia completa).

Medir a busca separada da resposta:  python projetos/07-busca-documentos/agent.py
"""

import json
from pathlib import Path

from google.adk import Agent

from comum.classificador import cobertura
from comum.executar import versao
from comum.modelo import obter_modelo, roteiro_tool
from comum.recuperacao import IndiceVetorial, Trecho, avaliar_busca, fatiar, fatiar_por_secao

DADOS = Path(__file__).parent / "dados"
DOCS = {p.name: p.read_text(encoding="utf-8") for p in sorted((DADOS / "docs").glob("*.md"))}
CONSULTAS = json.loads((DADOS / "consultas.json").read_text(encoding="utf-8"))
K = 3  # trechos que vão ao prompt (ponto de partida)


def trechos_fixos(tamanho: int = 40, sobreposicao: int = 0) -> list[Trecho]:
    return [t for nome, texto in DOCS.items() for t in fatiar(texto, nome, tamanho, sobreposicao)]


def trechos_por_secao() -> list[Trecho]:
    return [t for nome, texto in DOCS.items() for t in fatiar_por_secao(texto, nome)]


def criar_tool(indice):
    def buscar_documentos(pergunta: str) -> dict:
        """Busca nas políticas internas os trechos mais relevantes para a pergunta.

        Args:
            pergunta: a pergunta do colaborador.
        """
        return {"trechos": [{"fonte": a.trecho.fonte, "texto": a.trecho.texto} for a in indice.buscar(pergunta, K)]}

    return buscar_documentos


def _responder(resultado: dict, msg: str) -> str:
    """Imita um modelo que lê os K trechos e usa o que mais cobre a pergunta."""
    t = max(resultado["trechos"], key=lambda t: cobertura(msg, t["texto"]))
    return f"{t['texto']} (fonte: {t['fonte']})"


INSTRUCAO = """Você responde dúvidas de colaboradores sobre as políticas internas.
Sempre chame buscar_documentos. Responda só com base nos trechos e cite a fonte entre parênteses."""


def criar_agente(trechos: list[Trecho], nome: str) -> Agent:
    return Agent(
        name=nome,
        model=obter_modelo(roteiro_tool("buscar_documentos", responder=_responder)),
        instruction=INSTRUCAO,
        tools=[criar_tool(IndiceVetorial(trechos))],
    )


VERSOES = {
    "simples": versao(lambda: criar_agente(trechos_fixos(), "rag_fixo")),
    "melhorada": versao(lambda: criar_agente(trechos_por_secao(), "rag_secao")),
}
root_agent = criar_agente(trechos_por_secao(), "rag_secao")


def medir_busca() -> dict[str, dict[str, float]]:
    return {
        "fixo-40": avaliar_busca(IndiceVetorial(trechos_fixos()), CONSULTAS, K),
        "fixo-40-sobrep-10": avaliar_busca(IndiceVetorial(trechos_fixos(40, 10)), CONSULTAS, K),
        "secao": avaliar_busca(IndiceVetorial(trechos_por_secao()), CONSULTAS, K),
    }


if __name__ == "__main__":
    for nome, m in medir_busca().items():
        print(f"{nome:<20} " + "  ".join(f"{k}={v:.2f}" for k, v in m.items()))
