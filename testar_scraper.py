from app.scraper.ao3_scraper import extrair_capitulo_ao3

url = "COLA_AQUI_O_LINK_DO_CAP_DO_AO3"

resultado = extrair_capitulo_ao3(url)

print(f"Tamanho do texto extraído: {len(resultado['texto'])} caracteres")
print("\n--- Primeiros 500 caracteres: ---\n")
print(resultado["texto"][:500])