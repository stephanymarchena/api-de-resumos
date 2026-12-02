import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import httpx
import pytest
from google.genai.errors import APIError

from app.llm import gemini
from app.llm.base import LLMProvider

real_sleep = asyncio.sleep


@pytest.fixture
def provider(monkeypatch):
    cliente = Mock()
    cliente.aio.models.generate_content = AsyncMock()
    cliente.aio.aclose = AsyncMock()
    constructor = Mock(return_value=cliente)
    monkeypatch.setattr(gemini.genai, "Client", constructor)
    monkeypatch.setattr(gemini.asyncio, "sleep", AsyncMock())
    retorno = gemini.GeminiProvider("chave-de-teste")
    assert constructor.call_args.kwargs["http_options"].retry_options.attempts == 1
    return retorno


def resposta(texto, motivo="STOP"):
    return SimpleNamespace(text=texto, candidates=[SimpleNamespace(finish_reason=motivo)])


def test_contrato_e_abstrato():
    with pytest.raises(TypeError):
        LLMProvider()


def test_resposta_estruturada(provider, resultado):
    provider.client.aio.models.generate_content.return_value = resposta(json.dumps(resultado))
    assert asyncio.run(provider.resumir_capitulo("a" * 60)) == resultado
    chamada = provider.client.aio.models.generate_content.call_args
    assert chamada.kwargs["config"].response_schema is gemini.ResumoOutput
    assert chamada.kwargs["config"].thinking_config.thinking_level is gemini.types.ThinkingLevel.LOW


@pytest.mark.parametrize("texto", ["não é JSON", '{"titulo": "faltam campos"}', ""])
def test_repete_resposta_invalida_ate_o_limite(provider, texto):
    provider.client.aio.models.generate_content.return_value = resposta(texto)
    assert asyncio.run(provider.resumir_capitulo("a" * 60)) == {}
    assert provider.client.aio.models.generate_content.await_count == 3


def test_recupera_apos_formato_invalido(provider, resultado):
    provider.client.aio.models.generate_content.side_effect = [
        resposta("inválido"), resposta(json.dumps(resultado)),
    ]
    assert asyncio.run(provider.resumir_capitulo("a" * 60)) == resultado


@pytest.mark.parametrize("retorno", [
    SimpleNamespace(candidates=[]),
    resposta("", motivo="SAFETY"),
])
def test_nao_repete_conteudo_bloqueado(provider, retorno):
    provider.client.aio.models.generate_content.return_value = retorno
    assert asyncio.run(provider.resumir_capitulo("a" * 60)) == {}
    provider.client.aio.models.generate_content.assert_awaited_once()


def test_recupera_erro_transitorio(provider, resultado):
    provider.client.aio.models.generate_content.side_effect = [
        APIError(503, {}), resposta(json.dumps(resultado)),
    ]
    assert asyncio.run(provider.resumir_capitulo("a" * 60)) == resultado


def test_nao_repete_erro_de_configuracao(provider):
    provider.client.aio.models.generate_content.side_effect = APIError(403, {})
    with pytest.raises(APIError):
        asyncio.run(provider.resumir_capitulo("a" * 60))
    provider.client.aio.models.generate_content.assert_awaited_once()


def test_limita_tentativas_de_rede(provider):
    provider.client.aio.models.generate_content.side_effect = httpx.ConnectError("offline")
    with pytest.raises(httpx.ConnectError):
        asyncio.run(provider.resumir_capitulo("a" * 60))
    assert provider.client.aio.models.generate_content.await_count == 3


def test_timeout_http_e_convertido(provider):
    provider.client.aio.models.generate_content.side_effect = httpx.ReadTimeout("timeout")
    with pytest.raises(TimeoutError):
        asyncio.run(provider.resumir_capitulo("a" * 60))


def test_timeout_total_cancela_chamada_em_andamento(provider):
    cancelada = []
    async def demorar(**kwargs):
        try:
            await real_sleep(10)
        finally:
            cancelada.append(True)
    provider.timeout_seconds = 0.02
    provider.client.aio.models.generate_content.side_effect = demorar
    with pytest.raises(TimeoutError):
        asyncio.run(provider.resumir_capitulo("a" * 60))
    assert cancelada == [True]


def test_timeout_total_inclui_intervalo_entre_tentativas(provider, monkeypatch):
    monkeypatch.setattr(gemini.asyncio, "sleep", real_sleep)
    provider.timeout_seconds = 0.02
    provider.client.aio.models.generate_content.return_value = resposta("inválido")
    with pytest.raises(TimeoutError):
        asyncio.run(provider.resumir_capitulo("a" * 60))
    provider.client.aio.models.generate_content.assert_awaited_once()


def test_fecha_clientes(provider):
    asyncio.run(provider.close())
    provider.client.aio.aclose.assert_awaited_once()
    provider.client.close.assert_called_once()


def test_fecha_cliente_sincrono_mesmo_se_encerramento_async_falhar(provider):
    provider.client.aio.aclose.side_effect = httpx.CloseError("falha ao encerrar")
    with pytest.raises(httpx.CloseError):
        asyncio.run(provider.close())
    provider.client.close.assert_called_once()
