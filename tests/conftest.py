"""Configuração comum dos testes."""

from __future__ import annotations

import os

import pytest


@pytest.fixture(autouse=True)
def _isolar_variaveis_git(monkeypatch: pytest.MonkeyPatch) -> None:
    """Impede que `GIT_DIR` e similares (ex.: dentro do hook `pre-push`) atinjam o repositório real."""
    for nome in list(os.environ):
        if nome.startswith("GIT_"):
            monkeypatch.delenv(nome, raising=False)
