import pytest
from pydantic import ValidationError

from app import config


@pytest.fixture(autouse=True)
def ambiente_isolado(monkeypatch):
    monkeypatch.setattr(config, "load_dotenv", lambda *args: None)
    for nome in ("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_TIMEOUT_SECONDS"):
        monkeypatch.delenv(nome, raising=False)
    config.get_settings.cache_clear()
    yield
    config.get_settings.cache_clear()


def test_chave_obrigatoria():
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        config.get_settings()


def test_configuracao_por_ambiente(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "chave-de-teste")
    monkeypatch.setenv("GEMINI_MODEL", "modelo-configurado")
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", "12.5")
    settings = config.get_settings()
    assert settings.model == "modelo-configurado"
    assert settings.timeout_seconds == 12.5
    assert "chave-de-teste" not in repr(settings)


@pytest.mark.parametrize("valor", ["0", "-1", "abc", "301", "nan", "inf"])
def test_timeout_invalido(monkeypatch, valor):
    monkeypatch.setenv("GEMINI_API_KEY", "chave-de-teste")
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", valor)
    with pytest.raises(ValidationError):
        config.get_settings()
