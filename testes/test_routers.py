import httpx
import pytest
import requests
from bs4 import BeautifulSoup
from google.genai.errors import APIError

from app.routers import resumo

URL = "https://archiveofourown.org/works/123/chapters/456"


def test_status_e_documentacao(client):
    assert client.get("/").json() == {"message": "Api no ar :D"}
    assert client.get("/docs").status_code == 200
    assert "/resumo/link" in client.get("/openapi.json").json()["paths"]


def test_frontend_e_arquivos_locais_sao_servidos(client):
    pagina = client.get("/ler/")
    assert pagina.status_code == 200
    html = BeautifulSoup(pagina.text, "html.parser")
    assert html.find("link", href="style.css")
    assert html.find("script", src="script.js").has_attr("defer")
    assert html.find(id="url").has_attr("disabled")
    assert client.get("/ler/style.css").status_code == 200
    assert client.get("/ler/script.js").status_code == 200
    assert client.get("/ler/.env").status_code == 404


@pytest.mark.parametrize("endereco", ["/frontend", "/frontend/"])
def test_endereco_antigo_redireciona_para_interface(client, endereco):
    resposta = client.get(endereco, follow_redirects=False)
    assert resposta.status_code == 307
    assert resposta.headers["location"] == "/ler/"
    assert client.get(endereco).status_code == 200


def test_resumo_por_texto(client, provider, resultado):
    resposta = client.post("/resumo", json={"texto": " " + "a" * 50 + " "})
    assert resposta.status_code == 200
    assert resposta.json() == resultado
    provider.resumir_capitulo.assert_awaited_once_with("a" * 50)


@pytest.mark.parametrize("corpo", [{}, {"texto": "curto"}, {"texto": " " * 60}])
def test_texto_invalido_nao_chama_gemini(client, provider, corpo):
    assert client.post("/resumo", json=corpo).status_code == 422
    provider.resumir_capitulo.assert_not_awaited()


def test_resumo_por_link(client, provider, resultado, monkeypatch):
    monkeypatch.setattr(resumo, "extrair_capitulo_ao3", lambda url: {"texto": "a" * 60})
    resposta = client.post("/resumo/link", json={"url": URL})
    assert resposta.status_code == 200
    assert resposta.json() == resultado
    provider.resumir_capitulo.assert_awaited_once_with("a" * 60)


def test_link_externo_nao_chama_scraper(client, provider, monkeypatch):
    def proibido(url):
        pytest.fail("Uma URL externa não pode chegar ao scraper.")
    monkeypatch.setattr(resumo, "extrair_capitulo_ao3", proibido)
    assert client.post("/resumo/link", json={"url": "https://localhost/works/1"}).status_code == 422
    provider.resumir_capitulo.assert_not_awaited()


def test_texto_extraido_curto_nao_chama_gemini(client, provider, monkeypatch):
    monkeypatch.setattr(resumo, "extrair_capitulo_ao3", lambda url: {"texto": "curto"})
    assert client.post("/resumo/link", json={"url": URL}).status_code == 422
    provider.resumir_capitulo.assert_not_awaited()


@pytest.mark.parametrize("erro,status", [
    (ValueError("sem capítulo"), 422),
    (requests.exceptions.Timeout(), 502),
    (requests.exceptions.HTTPError(), 502),
])
def test_falha_de_extracao(client, provider, monkeypatch, erro, status):
    def falhar(url):
        raise erro
    monkeypatch.setattr(resumo, "extrair_capitulo_ao3", falhar)
    resposta = client.post("/resumo/link", json={"url": URL})
    assert resposta.status_code == status
    assert isinstance(resposta.json()["detail"], str)
    provider.resumir_capitulo.assert_not_awaited()


@pytest.mark.parametrize("rota", ["/resumo", "/resumo/link"])
@pytest.mark.parametrize("erro,status", [
    (TimeoutError(), 504),
    (httpx.ConnectError("rede indisponível"), 502),
    (APIError(403, {"error": {"message": "detalhe privado"}}), 502),
])
def test_falha_do_gemini(client, provider, monkeypatch, rota, erro, status):
    monkeypatch.setattr(resumo, "extrair_capitulo_ao3", lambda url: {"texto": "a" * 60})
    provider.resumir_capitulo.side_effect = erro
    corpo = {"texto": "a" * 60} if rota == "/resumo" else {"url": URL}
    resposta = client.post(rota, json=corpo)
    assert resposta.status_code == status
    assert "detalhe privado" not in resposta.text


@pytest.mark.parametrize("retorno,status", [({}, 422), ({"titulo": "incompleto"}, 502)])
def test_resposta_inutilizavel_do_modelo(client, provider, retorno, status):
    provider.resumir_capitulo.return_value = retorno
    assert client.post("/resumo", json={"texto": "a" * 60}).status_code == status


def test_origem_externa_nao_recebe_permissao_cors(client):
    resposta = client.options("/resumo", headers={
        "Origin": "https://outro.example",
        "Access-Control-Request-Method": "POST",
    })
    assert "access-control-allow-origin" not in resposta.headers
