"""16 · Equipe de pesquisa: coordenador que divide, pesquisadores com contexto próprio, síntese.

Reaproveita o pesquisador do projeto 02 (tools buscar e ler_pagina, limite de passos).

- simples:   um pesquisador recebe a pergunta composta inteira.
- melhorada: Workflow
             START → planejar (LLM: lista de sub-perguntas) → dividir (código)
                   → pesquisador × N em paralelo (parallel_worker, cada um com contexto próprio)
                   → sintetizar (LLM)
"""

import json
import re
from pathlib import Path

from google.adk import Agent, Workflow
from google.adk.workflow import node

from comum.executar import versao
from comum.modelo import obter_modelo, ultima_mensagem
from comum.projeto import carregar_agent

p02 = carregar_agent(Path(__file__).parent.parent / "02-pesquisador-ferramentas")
MAX_SUBPERGUNTAS = 4  # ponto de partida: limita custo e paralelismo


def roteiro_planejador(req):
    """Imita o planejador: separa a pergunta composta nos assuntos que ela lista."""
    pergunta = ultima_mensagem(req).split(":", 1)[-1]
    partes = [p.strip(" ?.") for p in re.split(r",| e (?=a |o |as |os )", pergunta) if len(p.strip()) > 3]
    return json.dumps([f"{p}?" for p in partes][:MAX_SUBPERGUNTAS], ensure_ascii=False)


def dividir(node_input: str) -> list[str]:
    """Valida a saída do planejador em código: lista de strings, sem passar do limite."""
    itens = json.loads(node_input)
    if not isinstance(itens, list) or not all(isinstance(i, str) for i in itens):
        raise ValueError("planejador devolveu formato inválido")
    return itens[:MAX_SUBPERGUNTAS]


def roteiro_sintese(req):
    achados = json.loads(ultima_mensagem(req))
    return "Guia do morador: " + " | ".join(a if isinstance(a, str) else json.dumps(a, ensure_ascii=False) for a in achados)


def criar_simples() -> Agent:
    return p02.criar_melhorada()


def criar_melhorada() -> Workflow:
    planejar = Agent(name="planejar", model=obter_modelo(roteiro_planejador),
                     instruction=f"Divida a pergunta em até {MAX_SUBPERGUNTAS} sub-perguntas independentes. Responda só com uma lista JSON.")
    pesquisadores = node(p02.criar_melhorada(), name="pesquisadores", parallel_worker=True)
    sintetizar = Agent(name="sintetizar", model=obter_modelo(roteiro_sintese),
                       instruction="Una os achados num guia curto, sem inventar nada que não esteja neles.")
    return Workflow(name="equipe_pesquisa", edges=[("START", planejar, dividir, pesquisadores, sintetizar)])


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
