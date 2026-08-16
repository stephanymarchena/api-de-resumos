from app.scraper.ao3_scraper import extrair_capitulo_ao3

resultado_scraper = extrair_capitulo_ao3("COLA_AQUI_O_LINK_DO_CAP_DO_AO3")

with open("capitulo_via_scraper.txt", "w", encoding="utf-8") as f:
    f.write(resultado_scraper["texto"])

print("Salvo!")