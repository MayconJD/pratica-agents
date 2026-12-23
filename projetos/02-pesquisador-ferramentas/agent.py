"""02 · Pesquisador com ferramentas: o loop planeja → age → observa → reavalia, com limite de passos.

A "web" é um corpus local (dados/web.json) para os testes rodarem offline. Para web real,
troque `buscar` pela tool google_search do ADK (só com modelos Gemini).

- simples:   agente com as tools e nenhum limite além do padrão do ADK.
- melhorada: mesmo agente + limite de 4 passos + regra de parada na instrução.
"""

import json
import re
from pathlib import Path

from google.adk import Agent

from comum.executar import versao
from comum.limites import limitar_passos
from comum.modelo import ChamadaTool, obter_modelo, respostas_de_tools, ultima_mensagem
from comum.recuperacao import BM25, Trecho, tokenizar

PAGINAS = {p["url"]: p for p in json.loads((Path(__file__).parent / "dados" / "web.json").read_text(encoding="utf-8"))}
INDICE = BM25([Trecho(u, f"{p['titulo']} {p['texto']}") for u, p in PAGINAS.items()])
MAX_PASSOS = 4  # ponto de partida: buscar + ler + responder + 1 de folga
SCORE_MINIMO = 2.5  # ponto de partida, calibrado nos casos do evals.json
NAO_ACHEI = "Não encontrei essa informação nas fontes disponíveis."


def buscar(consulta: str) -> dict:
    """Busca páginas pelo assunto. Devolve até 3 resultados com url, título e início do texto.

    Args:
        consulta: palavras-chave do que procurar.
    """
    achados = [a for a in INDICE.buscar(consulta, k=3) if a.score > SCORE_MINIMO]
    return {"resultados": [{"url": a.trecho.id, "titulo": PAGINAS[a.trecho.id]["titulo"], "inicio": PAGINAS[a.trecho.id]["texto"][:80]} for a in achados]}


def ler_pagina(url: str) -> dict:
    """Lê o texto completo de uma página devolvida por `buscar`.

    Args:
        url: a url exatamente como veio em `buscar`.
    """
    pagina = PAGINAS.get(url)
    return {"texto": pagina["texto"]} if pagina else {"erro": f"página {url} não existe"}


def melhor_frase(texto: str, pergunta: str) -> str:
    frases = re.split(r"(?<=\.)\s", texto)
    termos = set(tokenizar(pergunta))
    return max(frases, key=lambda f: len(termos & set(tokenizar(f))))


def roteiro_pesquisador(req):
    """Imita um modelo disciplinado: busca, lê o primeiro resultado e responde com a frase mais relevante."""
    feitas = respostas_de_tools(req)
    pergunta = ultima_mensagem(req)
    if not feitas:
        return ChamadaTool("buscar", {"consulta": pergunta})
    ultima = feitas[-1]
    if ultima["nome"] == "buscar":
        resultados = ultima["resposta"].get("resultados", [])
        return ChamadaTool("ler_pagina", {"url": resultados[0]["url"]}) if resultados else NAO_ACHEI
    return "Segundo a página: " + ultima["resposta"].get("texto", NAO_ACHEI)


INSTRUCAO = "Você pesquisa informações da cidade de Vale Azul. Use buscar e depois ler_pagina. Responda em 1 frase."
INSTRUCAO_MELHORADA = INSTRUCAO + f"""
Plano: 1) buscar; 2) ler o resultado mais promissor; 3) responder citando o dado.
Se após {MAX_PASSOS - 1} passos não houver resposta, diga: "{NAO_ACHEI}" Não repita a mesma busca."""


def criar_simples(roteiro=roteiro_pesquisador) -> Agent:
    return Agent(name="pesquisador", model=obter_modelo(roteiro), instruction=INSTRUCAO, tools=[buscar, ler_pagina])


def criar_melhorada(roteiro=roteiro_pesquisador) -> Agent:
    return Agent(
        name="pesquisador_limitado",
        model=obter_modelo(roteiro),
        instruction=INSTRUCAO_MELHORADA,
        tools=[buscar, ler_pagina],
        before_model_callback=limitar_passos(MAX_PASSOS),
    )


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
