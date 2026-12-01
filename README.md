# Gerador de Resumos de Fanfics

Ferramenta full-cycle que gera resumos estruturados de capítulos de fanfics a partir de scraping do AO3 (Archive of Our Own), utilizando a API Gemini para processamento de linguagem natural.

## Sobre o projeto

Como leitora ativa de fanfics, senti a necessidade de uma forma rápida de recuperar o contexto de fics longas ou com atualizações espaçadas, sem precisar reler capítulos inteiros. Esse projeto nasceu dessa necessidade pessoal: uma API que extrai o conteúdo de um capítulo do AO3 e gera um resumo estruturado e legível, com frontend próprio para consulta.

## Stack

- **Python + FastAPI** (API)
- **API Gemini** (geração dos resumos via LLM)
- **Web scraping** (extração de conteúdo do AO3)
- **JavaScript vanilla + Tailwind CSS** (frontend)

## Funcionalidades

- 🔗 Extração de capítulos de fanfics diretamente a partir de um link do AO3
- 🤖 Geração de resumo estruturado via API Gemini
- 🎨 Interface própria com identidade visual inspirada em fichas de biblioteca
- ✅ Validação de configuração na inicialização (a aplicação falha de forma clara caso a `GEMINI_API_KEY` não esteja definida)

## Como rodar localmente

```bash
# clonar o repositório
git clone https://github.com/stephanymarchena/Gerador-de-Resumos-de-Fanfics.git
cd Gerador-de-Resumos-de-Fanfics

# criar e ativar ambiente virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# instalar dependências
pip install -r requirements.txt

# configurar variáveis de ambiente
cp .env.example .env
# preencher .env com sua chave da API Gemini

# rodar a aplicação
uvicorn app.main:app --reload
```

Depois de rodar, o frontend fica disponível em `app/frontend/index.html` (abra diretamente no navegador ou sirva via `python -m http.server` dentro da pasta).

## Estrutura do projeto

```text
app/
├── main.py           # entrada da aplicação
├── config.py         # carregamento e validação de variáveis de ambiente
├── llm/
│   └── gemini.py     # integração com a API Gemini
├── scraper/          # extração de conteúdo do AO3
├── routers/
│   └── resumo.py     # endpoint de geração de resumos
├── schemas/
└── frontend/
    ├── index.html
    ├── script.js
    └── style.css
```

## Nota sobre conteúdo de terceiros

Este projeto realiza scraping de conteúdo publicado no AO3 apenas para uso pessoal e processamento local — nenhum texto de fic extraído é armazenado ou redistribuído no repositório.

## Status

✅ Funcional — ciclo completo de extração, geração de resumo e visualização implementado.
