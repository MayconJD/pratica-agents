"""Carrega o agent.py de um projeto sem depender do nome da pasta (que começa com número)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def carregar_agent(pasta: str | Path) -> ModuleType:
    pasta = Path(pasta).resolve()
    if pasta.is_file():
        pasta = pasta.parent
    return carregar_modulo(pasta / "agent.py")


def carregar_modulo(arquivo: str | Path) -> ModuleType:
    """Importa um .py de um projeto com nome único (projeto_<pasta>_<arquivo>)."""
    arquivo = Path(arquivo).resolve()
    nome = "projeto_" + arquivo.parent.name.replace("-", "_")
    if arquivo.stem != "agent":
        nome += "_" + arquivo.stem
    if nome in sys.modules:
        return sys.modules[nome]
    spec = importlib.util.spec_from_file_location(nome, arquivo)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo
