"""09 · "Não está nos documentos": um decisor (Jev ou reranker) diz se há evidência antes de responder.

Acervo: as políticas do projeto 07. Workflow em grafo do ADK 2.x:

    START → recuperar → gate (ClassifierNode, Binary) → True: responder (LLM)
                                                      → False: recusar (sem LLM)

O gate usa `obter_classificador()`: Jev (TypesafeClassifier, experimental) se houver
TYPESAFE_API_KEY; senão, `ClassificadorLocal` (cobertura lexical), gratuito e offline.

- simples:   recuperar → responder (sempre responde algo).
- melhorada: com o gate e limiar ajustável.
"""

import json

from google.adk import Agent, Workflow
from google.adk.labs.classifiers import Binary, ClassifierNode

from comum.classificador import cobertura, obter_classificador
from comum.executar import versao
from comum.modelo import obter_modelo, ultima_mensagem
from comum.projeto import carregar_agent
from comum.recuperacao import IndiceVetorial

p07 = carregar_agent(__file__.replace("09-nao-esta-nos-documentos", "07-busca-documentos"))
INDICE = IndiceVetorial(p07.trechos_por_secao())
LIMIAR = 0.5  # ponto de partida: escolha olhando curva_limiar()
RECUSA = "Não encontrei isso nos documentos. Vou encaminhar sua pergunta ao RH."
PERGUNTA_GATE = Binary(
    instructions="Os trechos recuperados contêm informação suficiente para responder à pergunta?",
    criteria="Verdadeiro só se a resposta puder ser tirada dos trechos, sem suposições.",
)


def recuperar(node_input) -> dict:
    pergunta = " ".join(p.text or "" for p in getattr(node_input, "parts", []) or []) or str(node_input)
    return {"pergunta": pergunta, "trechos": [a.trecho.texto for a in INDICE.buscar(pergunta, 3)]}


def recusar(node_input) -> str:
    return RECUSA


def roteiro_responder(req):
    """O nó LLM recebe {"pergunta", "trechos"} em JSON e responde com o trecho que mais cobre a pergunta."""
    dados = json.loads(ultima_mensagem(req))
    return max(dados["trechos"], key=lambda t: cobertura(dados["pergunta"], t))


def _responder() -> Agent:
    return Agent(name="responder", model=obter_modelo(roteiro_responder),
                 instruction="Responda à pergunta usando só os trechos recebidos. Cite o trecho.")


def criar_simples() -> Workflow:
    return Workflow(name="rag_sem_gate", edges=[("START", recuperar, _responder())])


def criar_melhorada(limiar: float = LIMIAR) -> Workflow:
    gate = ClassifierNode(
        name="gate_evidencia",
        classifier=obter_classificador(),
        questions={"evidencia": PERGUNTA_GATE},
        routes={True, False},
        route_fn=lambda resp, ctx: resp.answers["evidencia"].probability >= limiar,
    )
    return Workflow(name="rag_com_gate", edges=[("START", recuperar, gate), (gate, {True: _responder(), False: recusar})])


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()


async def curva_limiar(casos: list[dict], limiares=(0.3, 0.4, 0.5, 0.6, 0.7)) -> list[dict]:
    """Para cada limiar: recusas corretas (fora do acervo) e indevidas (dentro do acervo)."""
    clf = obter_classificador()
    probs = []
    for c in casos:
        entrada = recuperar(c["entrada"])
        resp = await clf.classify(input=entrada, questions={"evidencia": PERGUNTA_GATE})
        probs.append((resp.answers["evidencia"].probability, c["criterios"].get("recusa", False)))
    fora = sum(deve for _, deve in probs) or 1
    dentro = (len(probs) - sum(deve for _, deve in probs)) or 1
    return [
        {
            "limiar": lim,
            "recusa_correta": sum(p < lim and deve for p, deve in probs) / fora,
            "recusa_indevida": sum(p < lim and not deve for p, deve in probs) / dentro,
        }
        for lim in limiares
    ]
