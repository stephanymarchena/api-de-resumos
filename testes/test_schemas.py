import pytest

from pydantic import ValidationError
from app.schemas.resumo import ResumoInput, ResumoLinkInput


def test_resumo_input_aceita_texto_valido():
    dados = ResumoInput(texto = "a" * 60)
    assert len(dados.texto) == 60


def test_resumo_input_rejeita_texto_curto():
    with pytest.raises(ValidationError):
        ResumoInput(texto="Texto muito curto")


def test_resumo_link_input_aceita_url():
    dados = ResumoLinkInput(url="https://archiveofourown.org/works/123/chapters/456")
    assert "archiveofourown.org" in dados.url


@pytest.mark.parametrize("texto", [" " * 60, "a" * 200001], ids=["vazio", "longo"])
def test_texto_vazio_ou_longo_e_rejeitado(texto):
    with pytest.raises(ValidationError):
        ResumoInput(texto=texto)


def test_texto_remove_espacos_antes_de_validar():
    assert ResumoInput(texto="  " + "a" * 50 + "  ").texto == "a" * 50
    with pytest.raises(ValidationError):
        ResumoInput(texto=" " * 50 + "curto")


@pytest.mark.parametrize("url", [
    "http://archiveofourown.org/works/123",
    "https://localhost/works/123",
    "https://127.0.0.1/works/123",
    "https://archiveofourown.org.evil.example/works/123",
    "https://archiveofourown.org@evil.example/works/123",
    "https://usuario@archiveofourown.org/works/123",
    "https://archiveofourown.org:443/works/123",
    "https://archiveofourown.org/users/123",
    "https://archiveofourown.org/works/123%2f..%2fusers",
    "https://archiveofourown.org/works/123\n/chapters/456",
    "COLA_AQUI_O_LINK_DO_CAP_DO_AO3",
])
def test_rejeita_url_fora_dos_enderecos_permitidos(url):
    with pytest.raises(ValidationError):
        ResumoLinkInput(url=url)


def test_normaliza_url_sem_permitir_obra_inteira():
    dados = ResumoLinkInput(
        url="https://www.archiveofourown.org/works/123?view_full_work=true#notes"
    )
    assert dados.url == "https://archiveofourown.org/works/123?view_adult=true"
