"""Blocos de recuperação compartilhados pelos projetos de RAG (07 a 12 e 20).

Tudo é local e gratuito. Os embeddings padrão ("hash") são lexicais e servem para testes
e para ensinar o pipeline; para semântica real use EMBEDDINGS=sentence-transformers
(pip install sentence-transformers). Para persistir, troque `IndiceVetorial` por
Chroma ou LanceDB: a interface `buscar(consulta, k)` é a mesma.
"""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Protocol

from comum import config
from comum.evals import normalizar

PALAVRAS_VAZIAS = set(
    "a o as os de da do das dos e é em um uma para por com que no na nos nas se ao à como mais "
    "ou seu sua ser foi são há qual quais quando onde meu minha eu você isso este esta".split()
)


@dataclass
class Trecho:
    id: str
    texto: str
    fonte: str = ""
    meta: dict = field(default_factory=dict)


@dataclass
class Achado:
    trecho: Trecho
    score: float


def _radical(token: str) -> str:
    """Stemming mínimo: tira o plural ("senhas" -> "senha"). Suficiente para o exemplo; troque por um stemmer real."""
    return token[:-1] if len(token) > 4 and token.endswith("s") else token


def tokenizar(texto: str) -> list[str]:
    return [_radical(t) for t in re.findall(r"\w+", normalizar(texto)) if t not in PALAVRAS_VAZIAS and len(t) > 1]


def fatiar(texto: str, fonte: str, tamanho: int = 80, sobreposicao: int = 20) -> list[Trecho]:
    """Chunking por palavras com sobreposição. `tamanho` em palavras (ponto de partida, ajuste medindo)."""
    palavras = texto.split()
    passo = max(1, tamanho - sobreposicao)
    trechos = []
    for i in range(0, max(1, len(palavras)), passo):
        pedaco = palavras[i : i + tamanho]
        if not pedaco:
            break
        trechos.append(Trecho(f"{fonte}#{len(trechos)}", " ".join(pedaco), fonte))
        if i + tamanho >= len(palavras):
            break
    return trechos


def fatiar_por_secao(texto: str, fonte: str) -> list[Trecho]:
    """Chunking estrutural: um trecho por seção Markdown (## título)."""
    partes = re.split(r"\n(?=#{1,3} )", texto.strip())
    return [Trecho(f"{fonte}#{i}", p.strip(), fonte) for i, p in enumerate(partes) if p.strip()]


class Buscador(Protocol):
    def buscar(self, consulta: str, k: int = 5) -> list[Achado]: ...


class BM25:
    """Busca lexical clássica. Boa para códigos, nomes e termos exatos."""

    def __init__(self, trechos: list[Trecho], k1: float = 1.5, b: float = 0.75):
        self.trechos = trechos
        self.docs = [Counter(tokenizar(t.texto)) for t in trechos]
        self.tam = [sum(d.values()) for d in self.docs]
        self.media = sum(self.tam) / max(1, len(self.tam))
        self.k1, self.b = k1, b
        df = Counter(termo for d in self.docs for termo in d)
        n = len(trechos)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def buscar(self, consulta: str, k: int = 5) -> list[Achado]:
        termos = tokenizar(consulta)
        achados = []
        for trecho, doc, tam in zip(self.trechos, self.docs, self.tam, strict=False):
            score = 0.0
            for t in termos:
                if t in doc:
                    tf = doc[t]
                    score += self.idf[t] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * tam / self.media))
            if score > 0:
                achados.append(Achado(trecho, score))
        return sorted(achados, key=lambda a: a.score, reverse=True)[:k]


def embedding_hash(texto: str, dim: int = 512) -> list[float]:
    """Feature hashing de palavras e trigramas. Determinístico, sem download, sem semântica real."""
    vetor = [0.0] * dim
    for tok in tokenizar(texto):
        feats = [tok] + [tok[i : i + 3] for i in range(max(1, len(tok) - 2))]
        for f in feats:
            h = int(hashlib.md5(f.encode()).hexdigest(), 16)
            vetor[h % dim] += 1.0 if (h >> 9) % 2 else -1.0
    norma = math.sqrt(sum(v * v for v in vetor)) or 1.0
    return [v / norma for v in vetor]


def obter_embedder() -> Callable[[str], list[float]]:
    tipo = config.carregar().embeddings
    if tipo == "hash":
        return embedding_hash
    from sentence_transformers import SentenceTransformer  # opcional

    modelo = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    return lambda texto: modelo.encode(texto, normalize_embeddings=True).tolist()


class IndiceVetorial:
    """Índice vetorial em memória (similaridade de cosseno)."""

    def __init__(self, trechos: list[Trecho], embedder: Callable[[str], list[float]] | None = None):
        self.embedder = embedder or obter_embedder()
        self.trechos = trechos
        self.vetores = [self.embedder(t.texto) for t in trechos]

    def buscar(self, consulta: str, k: int = 5) -> list[Achado]:
        q = self.embedder(consulta)
        achados = [Achado(t, sum(a * b for a, b in zip(q, v, strict=False))) for t, v in zip(self.trechos, self.vetores, strict=False)]
        return sorted(achados, key=lambda a: a.score, reverse=True)[:k]


class Hibrido:
    """Funde lexical e vetorial por Reciprocal Rank Fusion (k=60, valor usual da literatura)."""

    def __init__(self, buscadores: Iterable[Buscador], k_rrf: int = 60):
        self.buscadores = list(buscadores)
        self.k_rrf = k_rrf

    def buscar(self, consulta: str, k: int = 5) -> list[Achado]:
        pontos: dict[str, float] = {}
        por_id: dict[str, Trecho] = {}
        for b in self.buscadores:
            for pos, achado in enumerate(b.buscar(consulta, k * 4)):
                pontos[achado.trecho.id] = pontos.get(achado.trecho.id, 0) + 1 / (self.k_rrf + pos + 1)
                por_id[achado.trecho.id] = achado.trecho
        ordem = sorted(pontos, key=pontos.get, reverse=True)[:k]
        return [Achado(por_id[i], pontos[i]) for i in ordem]


def rerank_sobreposicao(consulta: str, achados: list[Achado], k: int = 5) -> list[Achado]:
    """Reranker local simples: fração dos termos da consulta cobertos + bônus para termos raros juntos.

    Substitua por um cross-encoder (sentence-transformers CrossEncoder) quando medir que a ordem é o gargalo.
    """
    termos = set(tokenizar(consulta))
    if not termos:
        return achados[:k]
    novos = []
    for a in achados:
        doc = set(tokenizar(a.trecho.texto))
        cobertura = len(termos & doc) / len(termos)
        novos.append(Achado(a.trecho, cobertura + 0.01 * a.score))
    return sorted(novos, key=lambda a: a.score, reverse=True)[:k]


def recall_em_k(achados: list[Achado], relevantes: set[str], k: int) -> float:
    if not relevantes:
        return 0.0
    ids = {a.trecho.id for a in achados[:k]} | {a.trecho.fonte for a in achados[:k]}
    return len(ids & relevantes) / len(relevantes)


def mrr(achados: list[Achado], relevantes: set[str]) -> float:
    for pos, a in enumerate(achados, start=1):
        if a.trecho.id in relevantes or a.trecho.fonte in relevantes:
            return 1 / pos
    return 0.0


def _relevante(achado: Achado, caso: dict) -> bool:
    if "evidencia" in caso:  # o trecho precisa conter a frase inteira (chunking que corta a frase falha)
        return normalizar(caso["evidencia"]) in normalizar(achado.trecho.texto)
    rel = set(caso.get("relevantes", []))
    return achado.trecho.id in rel or achado.trecho.fonte in rel


def avaliar_busca(buscador: Buscador, consultas: list[dict], k: int = 5) -> dict[str, float]:
    """`consultas`: [{"pergunta": ..., "relevantes": [ids ou fontes]} ou {"pergunta": ..., "evidencia": "frase"}].

    Com "evidencia", recall@k = a frase inteira apareceu em algum dos k primeiros trechos.
    """
    recalls, mrrs = [], []
    for c in consultas:
        achados = buscador.buscar(c["pergunta"], k)
        posicoes = [i for i, a in enumerate(achados, start=1) if _relevante(a, c)]
        if "evidencia" in c:
            recalls.append(1.0 if posicoes else 0.0)
        else:
            recalls.append(recall_em_k(achados, set(c["relevantes"]), k))
        mrrs.append(1 / posicoes[0] if posicoes else 0.0)
    n = len(consultas) or 1
    return {f"recall@{k}": sum(recalls) / n, "mrr": sum(mrrs) / n}


def carregar_pasta(pasta, padrao: str = "*.md", por_secao: bool = True) -> list[Trecho]:
    from pathlib import Path

    trechos: list[Trecho] = []
    for arq in sorted(Path(pasta).glob(padrao)):
        texto = arq.read_text(encoding="utf-8")
        trechos += fatiar_por_secao(texto, arq.name) if por_secao else fatiar(texto, arq.name)
    return trechos
