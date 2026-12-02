from unittest.mock import Mock

import pytest
import requests

from app.scraper.ao3_scraper import extrair_capitulo_ao3

URL = "https://archiveofourown.org/works/123/chapters/456"


def resposta(html="", status=200, destino=None):
    retorno = Mock(status_code=status, text=html)
    retorno.headers = {"Location": destino} if destino else {}
    return retorno


def test_extrai_paragrafos_sem_notas_e_preserva_espaco(monkeypatch):
    html = """<div class="notes"><p>Nota da autora</p></div>
    <div class="userstuff" role="article">
      <p>Ana <em>voltou</em> para casa.</p><p></p><p>Bia a esperava.</p>
    </div>"""
    get = Mock(return_value=resposta(html))
    monkeypatch.setattr("app.scraper.ao3_scraper.requests.get", get)
    assert extrair_capitulo_ao3(URL)["texto"] == "Ana voltou para casa.\n\nBia a esperava."
    assert get.call_args.args[0] == URL + "?view_adult=true"
    assert get.call_args.kwargs["allow_redirects"] is False
    assert get.call_args.kwargs["timeout"] == 10


@pytest.mark.parametrize("html", [
    "<html>login necessário</html>",
    '<div class="userstuff" role="article"><p> </p></div>',
])
def test_rejeita_conteudo_ausente_ou_vazio(monkeypatch, html):
    monkeypatch.setattr("app.scraper.ao3_scraper.requests.get", Mock(return_value=resposta(html)))
    with pytest.raises(ValueError):
        extrair_capitulo_ao3(URL)


def test_bloqueia_redirecionamento_externo_antes_de_acessar(monkeypatch):
    get = Mock(return_value=resposta(status=302, destino="https://127.0.0.1/works/1"))
    monkeypatch.setattr("app.scraper.ao3_scraper.requests.get", get)
    with pytest.raises(ValueError):
        extrair_capitulo_ao3(URL)
    assert get.call_count == 1


def test_aceita_redirecionamento_relativo_para_capitulo(monkeypatch):
    get = Mock(side_effect=[
        resposta(status=302, destino="/works/123/chapters/789"),
        resposta('<div class="userstuff" role="article"><p>Capítulo</p></div>'),
    ])
    monkeypatch.setattr("app.scraper.ao3_scraper.requests.get", get)
    assert extrair_capitulo_ao3(URL)["texto"] == "Capítulo"
    assert get.call_args.args[0].endswith("/chapters/789?view_adult=true")


def test_limita_redirecionamentos(monkeypatch):
    get = Mock(return_value=resposta(status=302, destino=URL))
    monkeypatch.setattr("app.scraper.ao3_scraper.requests.get", get)
    with pytest.raises(requests.exceptions.TooManyRedirects):
        extrair_capitulo_ao3(URL)
    assert get.call_count == 4


def test_propaga_falha_http(monkeypatch):
    retorno = resposta(status=404)
    retorno.raise_for_status.side_effect = requests.exceptions.HTTPError()
    monkeypatch.setattr("app.scraper.ao3_scraper.requests.get", Mock(return_value=retorno))
    with pytest.raises(requests.exceptions.HTTPError):
        extrair_capitulo_ao3(URL)
