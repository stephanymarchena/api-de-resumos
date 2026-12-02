from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app import main
from app.config import Settings


@pytest.fixture
def resultado():
    return {
        "titulo": "Uma carta à espera",
        "resumo": "Ana reencontra Bia na biblioteca.",
        "personagens": ["Ana", "Bia"],
        "eventos_importantes": ["Bia entrega uma carta."],
        "clima": "Expectativa",
    }


@pytest.fixture
def provider(resultado):
    return SimpleNamespace(
        resumir_capitulo=AsyncMock(return_value=resultado),
        close=AsyncMock(),
    )


@pytest.fixture
def client(monkeypatch, provider):
    # Nem a chave real, nem o .env, nem os serviços externos são usados nos testes.
    monkeypatch.setattr(main, "get_settings", lambda: Settings(api_key="chave-de-teste"))
    monkeypatch.setattr(main, "GeminiProvider", lambda **kwargs: provider)
    with TestClient(main.app) as cliente:
        yield cliente
    provider.close.assert_awaited_once()
