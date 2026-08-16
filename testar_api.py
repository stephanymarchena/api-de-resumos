with open("capitulo.txt", "r", encoding="utf-8") as f:
    texto_manual = f.read()

from app.scraper.ao3_scraper import extrair_capitulo_ao3
resultado_scraper = extrair_capitulo_ao3("COLA_AQUI_O_LINK_DO_CAP_DO_AO3")
texto_scraper = resultado_scraper["texto"]

print(f"Tamanho manual: {len(texto_manual)}")
print(f"Tamanho scraper: {len(texto_scraper)}")
print(f"São idênticos? {texto_manual == texto_scraper}")