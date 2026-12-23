"""Confere se os links externos do repositório respondem. Precisa de rede; por isso não roda no CI.

- YouTube: consulta o oEmbed, que devolve o título real (e 404 para vídeo inexistente ou privado).
- Outros: GET com redirecionamento. 403/429 contam como "bloqueia robôs" (aviso), não como erro.

Uso: python scripts/verificar_fontes.py
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
IGNORAR = {".venv", ".git", "build", "node_modules"}
GERADOS = {"FONTES.md", "INDICE.md", "llms.txt"}  # repetem links de outros arquivos
AGENTE = {"User-Agent": "Mozilla/5.0 (verificador de links do estudos-llm)"}


def coletar() -> dict[str, set[str]]:
    """url -> arquivos onde aparece."""
    achados: dict[str, set[str]] = {}
    arquivos = [p for p in RAIZ.rglob("*") if p.suffix in {".md", ".yaml"} and not IGNORAR & set(p.relative_to(RAIZ).parts)]
    for arq in arquivos:
        if arq.name in GERADOS:
            continue
        for url in re.findall(r"https?://[^\s)\"'<>|`]+", arq.read_text(encoding="utf-8")):
            url = url.rstrip(".,;:")
            if "localhost" in url or "<" in url or "exemplo" in url:
                continue
            achados.setdefault(url, set()).add(arq.relative_to(RAIZ).as_posix())
    return achados


def checar(url: str) -> tuple[str, str]:
    try:
        if "youtube.com/" in url or "youtu.be/" in url:
            alvo = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe="")
            with urllib.request.urlopen(urllib.request.Request(alvo, headers=AGENTE), timeout=20) as r:
                return "ok", json.load(r)["title"]
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=20) as r:
            return "ok", str(r.status)
    except urllib.error.HTTPError as exc:
        return ("aviso" if exc.code in {401, 403, 429} else "erro"), f"HTTP {exc.code}"
    except Exception as exc:  # timeout, DNS, TLS
        return "erro", type(exc).__name__


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    urls = coletar()
    with ThreadPoolExecutor(max_workers=8) as pool:
        resultados = dict(zip(urls, pool.map(checar, urls), strict=True))
    erros = 0
    for url, (estado, detalhe) in sorted(resultados.items(), key=lambda x: x[1][0]):
        if estado != "ok":
            erros += estado == "erro"
            print(f"{estado.upper():<6} {detalhe:<14} {url}  ({', '.join(sorted(urls[url]))})")
    print(f"{len(urls)} links conferidos, {erros} com erro.")
    sys.exit(1 if erros else 0)
