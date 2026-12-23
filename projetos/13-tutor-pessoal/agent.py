"""13 · Tutor pessoal: sessão, estado e memória de longo prazo.

Três camadas, cada uma para um tipo de lembrança (veja conceitos/memoria.md):
- estado `user:` (estruturado): erros por tópico e preferências. Vale em todas as sessões do aluno.
- memória de longo prazo (`load_memory`): o que foi conversado em sessões passadas, buscado por relevância.
- sessão: o histórico da conversa atual.

- simples:   tutor sem tools nem memória. Cada sessão começa do zero.
- melhorada: tools que gravam estado `user:` + `load_memory` + sessões salvas na memória ao final.

Nos evals, uma entrada com "\n---\n" vira várias sessões seguidas do mesmo aluno.
"""

import re

from google.adk import Agent
from google.adk.runners import InMemoryRunner
from google.adk.tools import load_memory

from comum.executar import APP, executar_async
from comum.modelo import ChamadaTool, obter_modelo, respostas_de_tools, ultima_mensagem

ALUNO = "aluno-1"


def registrar_resultado(topico: str, acertou: bool, tool_context) -> dict:
    """Registra se o aluno acertou ou errou um exercício de um tópico.

    Args:
        topico: o tópico do exercício, em minúsculas (ex.: "frações").
        acertou: True se acertou, False se errou.
    """
    erros = dict(tool_context.state.get("user:erros", {}))
    erros[topico] = erros.get(topico, 0) + (0 if acertou else 1)
    tool_context.state["user:erros"] = erros
    return {"ok": True, "erros": erros}


def consultar_progresso(tool_context) -> dict:
    """Devolve os tópicos com mais erros do aluno, do maior para o menor."""
    erros = tool_context.state.get("user:erros", {})
    return {"revisar": [t for t, n in sorted(erros.items(), key=lambda x: -x[1]) if n > 0]}


def salvar_preferencia(preferencia: str, tool_context) -> dict:
    """Guarda uma preferência de estudo do aluno (ex.: "exemplos com futebol").

    Args:
        preferencia: a preferência, em poucas palavras.
    """
    tool_context.state["user:preferencia"] = preferencia
    return {"ok": True}


def _textos_memoria(resposta: dict) -> str:
    """load_memory devolve {'result': LoadMemoryResponse}; só os textos do usuário interessam aqui."""
    bruto = resposta.get("result", resposta)
    memorias = bruto.get("memories", []) if isinstance(bruto, dict) else getattr(bruto, "memories", [])
    textos = []
    for m in memorias:
        if getattr(m, "author", "user") == "user" and getattr(m, "content", None):
            textos += [p.text for p in m.content.parts or [] if p.text]
    return " ".join(textos)


def roteiro_tutor(req):
    """Imita um tutor que usa as tools certas para cada tipo de mensagem."""
    msg = ultima_mensagem(req)
    q = msg.lower()
    feitas = respostas_de_tools(req)
    if not feitas:
        if m := re.search(r"(errei|acertei) (?:de novo )?(?:em |o |a )?([\wçãõéíáú]+)", q):
            return ChamadaTool("registrar_resultado", {"topico": m.group(2), "acertou": m.group(1) == "acertei"})
        if m := re.search(r"gosto de exemplos com ([\wçãõéíáú ]+)", q):
            return ChamadaTool("salvar_preferencia", {"preferencia": m.group(1).strip()})
        if "revisar" in q:
            return ChamadaTool("consultar_progresso", {})
        if re.search(r"ontem|semana passada|da última vez", q):
            return ChamadaTool("load_memory", {"query": msg})
        pref = re.search(r"Preferência do aluno: (.+)", ultima_instrucao(req))
        return f"Vamos lá: {msg}" + (f" Vou usar exemplos com {pref.group(1)}." if pref else "")
    r = feitas[-1]
    if r["nome"] == "consultar_progresso":
        revisar = r["resposta"]["revisar"]
        return f"Revise hoje: {', '.join(revisar)}." if revisar else "Você não tem erros registrados."
    if r["nome"] == "load_memory":
        texto = _textos_memoria(r["resposta"])
        return f"Pelo que conversamos antes: {texto[:200]}" if texto else "Não encontrei isso nas nossas conversas."
    return "Anotado."


def ultima_instrucao(req) -> str:
    """O instruction dinâmico vai no conteúdo quando há static_instruction; aqui fica no system."""
    from comum.modelo import instrucao

    return instrucao(req)


def _sem_memoria(req):
    if "revisar" in ultima_mensagem(req).lower():
        return "Não tenho seu histórico. Me diga o que você errou da última vez."
    return f"Vamos lá: {ultima_mensagem(req)}"


def criar_simples() -> Agent:
    return Agent(name="tutor_simples", model=obter_modelo(_sem_memoria), instruction="Você é um tutor de matemática.")


def _instrucao(ctx) -> str:
    pref = ctx.state.get("user:preferencia")
    base = "Você é um tutor de matemática. Registre acertos e erros. Use load_memory para lembrar conversas passadas."
    return base + (f"\nPreferência do aluno: {pref}" if pref else "")


def criar_melhorada() -> Agent:
    return Agent(
        name="tutor_memoria",
        model=obter_modelo(roteiro_tutor),
        instruction=_instrucao,
        tools=[registrar_resultado, consultar_progresso, salvar_preferencia, load_memory],
    )


def _versao(fabrica, com_memoria: bool):
    def criar():
        async def executor(texto: str):
            agente = fabrica()
            runner = InMemoryRunner(agent=agente, app_name=APP)
            res = None
            for trecho in texto.split("\n---\n"):
                sessao = await runner.session_service.create_session(app_name=APP, user_id=ALUNO)
                res = await executar_async(agente, trecho, runner=runner, sessao_id=sessao.id, usuario=ALUNO)
                if com_memoria:
                    completa = await runner.session_service.get_session(app_name=APP, user_id=ALUNO, session_id=sessao.id)
                    await runner.memory_service.add_session_to_memory(completa)
            return res

        return executor

    return criar


VERSOES = {"simples": _versao(criar_simples, False), "melhorada": _versao(criar_melhorada, True)}
root_agent = criar_melhorada()
