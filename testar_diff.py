import difflib
#usando o capitulo no formato txt | texto solto:


with open("capitulo.txt", "r", encoding="utf-8") as f:
    texto_manual = f.read()


with open("capitulo_via_scraper.txt", "r", encoding ="utf-8") as f:
    texto_scraper = f.read()


diff = difflib.unified_diff(
    texto_manual.splitlines(),
    texto_scraper.splitlines(),
    lineterm="",
    fromfile="manual",
    tofile="scraper"
)

for linha in diff:
    print(linha)