"""Extração de um capítulo público do AO3."""
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from app.ao3 import normalizar_url_ao3

HEADERS = {"User-Agent": "fic-resumo/1.0 (projeto pessoal)"}
MAX_REDIRECTS = 3


def extrair_capitulo_ao3(url: str) -> dict:
    url = normalizar_url_ao3(url)
    for tentativa in range(MAX_REDIRECTS + 1):
        response = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=False)
        response.raise_for_status()
        if response.status_code in {301, 302, 303, 307, 308}:
            destino = response.headers.get("Location")
            if not destino:
                raise ValueError("O AO3 retornou um redirecionamento sem destino.")
            url = normalizar_url_ao3(urljoin(url, destino))
            if tentativa == MAX_REDIRECTS:
                raise requests.exceptions.TooManyRedirects("Limite de redirecionamentos do AO3.")
            continue
        break

    soup = BeautifulSoup(response.text, "html.parser")
    conteudo = soup.find("div", class_="userstuff", attrs={"role": "article"})
    if conteudo is None:
        raise ValueError("Conteúdo do capítulo não encontrado. A obra pode exigir login.")

    paragrafos = [p.get_text(" ", strip=True) for p in conteudo.find_all("p")]
    texto = "\n\n".join(paragrafo for paragrafo in paragrafos if paragrafo)
    if not texto:
        raise ValueError("O capítulo não contém parágrafos de texto.")
    return {"texto": texto}
