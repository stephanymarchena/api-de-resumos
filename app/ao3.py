"""Validação compartilhada para os endereços aceitos pelo scraper."""
import re
from urllib.parse import urlsplit, urlunsplit

AO3_HOSTS = {"archiveofourown.org", "www.archiveofourown.org"}
CHAPTER_PATH = re.compile(r"/(?:works/[0-9]+(?:/chapters/[0-9]+)?|chapters/[0-9]+)/?")


def normalizar_url_ao3(url: str) -> str:
    """Aceita somente obras/capítulos via HTTPS, sem credenciais ou porta."""
    url = url.strip()
    if any(ord(caractere) < 32 or caractere == "\\" for caractere in url):
        raise ValueError("O link contém caracteres inválidos.")
    try:
        partes = urlsplit(url)
        valido = (
            partes.scheme == "https"
            and partes.netloc.lower() in AO3_HOSTS
            and CHAPTER_PATH.fullmatch(partes.path) is not None
        )
    except ValueError as exc:
        raise ValueError("Informe um link HTTPS válido de uma obra ou capítulo do AO3.") from exc
    if not valido:
        raise ValueError("Informe um link HTTPS de uma obra ou capítulo de archiveofourown.org.")
    # Não aceitar view_full_work: cada requisição deve extrair somente um capítulo.
    return urlunsplit(("https", "archiveofourown.org", partes.path, "view_adult=true", ""))
