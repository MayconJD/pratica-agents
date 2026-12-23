"""12 · Roteador de conhecimento: RAG agêntico que escolhe entre SQL, RAG, CAG e KAG.

Reaproveita os especialistas dos projetos 06 (CAG), 07 (RAG), 10 (KAG) e 11 (SQL).

- simples:   um agente roteador (LLM) que transfere a pergunta para um dos 4 especialistas
             (sub_agents). Cada pergunta custa a chamada do roteador + as do especialista.
             Não usamos AgentTool aqui porque ele roda o especialista num runner interno e os
             tokens dele não aparecem nos eventos: a conta ficaria subestimada.
- melhorada: Workflow com ClassifierNode (Choice) escolhendo a rota, sem LLM no roteamento.
             Jev se houver TYPESAFE_API_KEY; senão, o classificador local.
"""

from pathlib import Path

from google.adk import Agent, Workflow
from google.adk.labs.classifiers import Choice, ClassifierNode

from comum.classificador import obter_classificador
from comum.executar import versao
from comum.modelo import ChamadaTool, obter_modelo, ultima_mensagem
from comum.projeto import carregar_agent

PROJETOS = Path(__file__).parent.parent
p06 = carregar_agent(PROJETOS / "06-manual-produto")
p07 = carregar_agent(PROJETOS / "07-busca-documentos")
p10 = carregar_agent(PROJETOS / "10-consulta-normas")
p11 = carregar_agent(PROJETOS / "11-analista-vendas")

ROTAS = {
    "vendas": "números de vendas: total vendido, soma, ticket médio, região que mais vendeu, produto mais vendido em unidades",
    "politicas": "políticas internas de RH: férias, reembolso de viagem, benefícios, auxílio home office, senha",
    "manual": "manual da cafeteira CX-200: preparo, jarra, luz laranja, descalcificação, garantia do produto",
    "normas": "normas do laboratório NIL: EPI, solventes, horário de acesso, trabalhar sozinho, técnico T2",
}


def especialistas() -> dict[str, Agent]:
    """Instâncias novas a cada chamada: um agente do ADK só pode ter um pai."""
    return {
        "vendas": p11.criar_melhorada(),
        "politicas": p07.criar_agente(p07.trechos_por_secao(), "rag_secao"),
        "manual": p06.criar_melhorada().root_agent,
        "normas": p10.criar_agente(p10.kag, "normas_kag"),
    }


def escolher_rota_simulada(pergunta: str) -> str:
    """Imita a escolha do LLM roteador lendo as descrições das rotas (sobreposição de palavras)."""
    from comum.classificador import cobertura

    return max(ROTAS, key=lambda r: cobertura(ROTAS[r], pergunta) + cobertura(pergunta, ROTAS[r]))


def criar_simples() -> Agent:
    agentes = especialistas()
    nome_tool = {rota: ag.name for rota, ag in agentes.items()}

    def roteiro(req):
        rota = escolher_rota_simulada(ultima_mensagem(req))
        return ChamadaTool("transfer_to_agent", {"agent_name": nome_tool[rota]})

    for rota, ag in agentes.items():
        ag.description = ROTAS[rota]
    return Agent(
        name="roteador_llm",
        model=obter_modelo(roteiro),
        instruction="Transfira a pergunta para o especialista certo, pela descrição de cada um.",
        sub_agents=list(agentes.values()),
    )


def criar_melhorada() -> Workflow:
    agentes = especialistas()
    roteador = ClassifierNode(
        name="roteador",
        classifier=obter_classificador(),
        questions={"fonte": Choice(instructions="Que fonte de conhecimento responde a pergunta?", criteria=ROTAS)},
        routes=set(ROTAS),
        route_fn=lambda resp, ctx: resp.answers["fonte"].choice,
    )
    return Workflow(name="roteador_classificador", edges=[("START", roteador), (roteador, agentes)])


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
