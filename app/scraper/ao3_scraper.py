import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatível; projeto-pessoal-fic-resumo/1.0)"
}

def extrair_capitulo_ao3(url: str) -> dict:
    # garante que o parâmetro de conteúdo adulto está presente
    if "view_adult=true" not in url:
        separador = "&" if "?" in url else "?"
        url = f"{url}{separador}view_adult=true"

    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()  # levanta erro se vier 404, 500, etc

    soup = BeautifulSoup(response.text, "html.parser")

    # a área de conteúdo do capítulo
    conteudo = soup.find("div", class_="userstuff", attrs={"role": "article"})
    
    if conteudo is None:
        raise ValueError("Não foi possível encontrar o conteúdo do capítulo. A estrutura da página pode ter mudado.")

    # extrai só o texto dos parágrafos, ignorando tags HTML
    paragrafos = conteudo.find_all("p")
    texto = "\n\n".join(p.get_text(strip=True) for p in paragrafos)

    return {"texto": texto}