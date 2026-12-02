# Gerador de Resumos de Fanfics

API e interface web para gerar resumos estruturados de capítulos de fanfics com o Gemini. Você pode colar o texto de um capítulo ou informar um link público do Archive of Our Own (AO3).

## Sobre o projeto

Como leitora ativa de fanfics, senti a necessidade de recuperar o contexto de fics longas ou com atualizações espaçadas sem precisar reler capítulos inteiros. O projeto nasceu dessa necessidade pessoal e organiza a leitura em título, resumo, personagens, eventos importantes e clima do capítulo.

O prompt pede um resumo de duas a três frases sem spoilers pesados. A seção **eventos importantes pode conter spoilers**, e o conteúdo gerado deve ser conferido pelo leitor.

## Funcionalidades

- Resumo por texto, com entrada entre 50 e 200.000 caracteres após remover espaços das extremidades.
- Resumo por link HTTPS de obra ou capítulo público do AO3.
- Validação do domínio, caminho e destinos de redirecionamento antes do scraping.
- Resposta estruturada e validada com Pydantic.
- Até três tentativas para erros transitórios ou respostas inválidas do modelo, dentro de um orçamento total de tempo.
- Interface com abas, indicador de processamento e mensagens de erro.
- Frontend servido pelo próprio FastAPI, usando a mesma origem da API.

## Tecnologias e arquitetura

| Componente | Tecnologia e responsabilidade |
| --- | --- |
| API | FastAPI e Uvicorn; endpoints HTTP e documentação OpenAPI |
| Contratos | Pydantic; validação das entradas e do resumo gerado |
| Extração | Requests e Beautiful Soup; leitura dos parágrafos do AO3 |
| Geração | SDK `google-genai`; chamadas assíncronas ao Gemini |
| Configuração | `python-dotenv` e variáveis de ambiente |
| Interface | HTML, JavaScript sem framework, CSS próprio e Tailwind via CDN |
| Verificação | pytest, testes JavaScript com Node.js e GitHub Actions |

```mermaid
flowchart TD
    A[Interface web ou cliente HTTP] --> B[FastAPI e schemas Pydantic]
    B -->|POST /resumo: texto| E[GeminiProvider]
    B -->|POST /resumo/link: URL validada| C[Scraper do AO3]
    C --> D[Texto extraído e validado]
    D --> E
    E --> F[Gemini API]
    F --> G[JSON validado como ResumoOutput]
    G --> A
```

As rotas são assíncronas. O scraping usa Requests em uma thread para não bloquear o loop de eventos; a geração usa o cliente assíncrono do Gemini. O provedor é criado na inicialização e seus clientes são fechados no encerramento da aplicação.

`LLMProvider` define o contrato abstrato dos provedores. Os prompts ficam em `app/llm/prompts.py`; o nome do modelo e o limite total de geração são configuráveis pelo ambiente.

## Executar localmente

O ambiente verificado e o workflow de CI usam **Python 3.12**.

### 1. Clonar e criar o ambiente virtual

```bash
git clone https://github.com/stephanymarchena/api-de-resumos.git
cd api-de-resumos
python -m venv .venv
```

Ative no PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Ou no Linux/macOS:

```bash
source .venv/bin/activate
```

### 2. Instalar dependências

```bash
python -m pip install -r requirements.txt
```

FastAPI, Uvicorn e as dependências de execução estão nesse arquivo. Para desenvolver e executar os testes Python, use `requirements-dev.txt`, que inclui as dependências de execução e pytest:

```bash
python -m pip install -r requirements-dev.txt
```

### 3. Configurar o ambiente

Copie `.env.example` para `.env`. No PowerShell:

```powershell
Copy-Item .env.example .env
```

No Linux/macOS:

```bash
cp .env.example .env
```

Preencha sua chave e ajuste as opções se necessário:

```dotenv
GEMINI_API_KEY=sua_chave_aqui
GEMINI_MODEL=gemini-3.6-flash
GEMINI_TIMEOUT_SECONDS=30
```

| Variável | Obrigatória | Comportamento |
| --- | --- | --- |
| `GEMINI_API_KEY` | Sim | Chave de acesso à API do Gemini |
| `GEMINI_MODEL` | Não | Padrão: `gemini-3.6-flash`; escolha um modelo compatível com saída estruturada e `thinking_level="low"`, disponível para sua chave |
| `GEMINI_TIMEOUT_SECONDS` | Não | Padrão: 30; valor positivo de até 300 segundos, incluindo tentativas e pausas da geração |

A aplicação lê o `.env` da raiz do projeto e preserva variáveis já definidas no ambiente. A chave é validada na inicialização; sem ela, o servidor não inicia. Isso verifica a configuração local, sem comprovar a validade da chave ou o acesso ao modelo.

### 4. Iniciar a aplicação

Com o ambiente ativado, execute na raiz do projeto:

```bash
python -m uvicorn app.main:app --reload
```

Todos os endereços abaixo usam o mesmo servidor. `127.0.0.1` aponta para o próprio computador e `8000` é a porta padrão usada pelo Uvicorn.

| Endereço | Para que serve |
| --- | --- |
| [Interface de leitura](http://127.0.0.1:8000/ler/) | Página para colar o capítulo ou link e visualizar o resumo. É o endereço para usar o projeto no dia a dia. |
| [Status da API](http://127.0.0.1:8000/) | Retorna um JSON indicando que o servidor está respondendo; não testa AO3 ou Gemini. |
| [Swagger UI](http://127.0.0.1:8000/docs) | Documentação interativa: mostra as rotas, os campos e permite enviar requisições pelo navegador usando “Try it out”. |
| [ReDoc](http://127.0.0.1:8000/redoc) | Outra apresentação da documentação, voltada à leitura dos contratos de entrada e saída. |
| [OpenAPI](http://127.0.0.1:8000/openapi.json) | Especificação da API em JSON, gerada pelo FastAPI e usada pelas páginas de documentação e ferramentas de integração. |

O endereço antigo `/frontend/` redireciona para `/ler/`. A pasta do código da interface continua sendo `app/frontend/`; o nome da pasta não precisa coincidir com a URL pública.

O HTML já carrega `style.css` e `script.js`. Não é necessário iniciar um servidor separado para a interface nem abrir o HTML diretamente. O JavaScript usa a origem da página para chamar a API, inclusive se você mudar a porta do Uvicorn.

## API

| Método | Rota | Entrada | Sucesso |
| --- | --- | --- | --- |
| GET | `/` | Sem corpo | HTTP 200 com `{"message": "Api no ar :D"}` |
| POST | `/resumo` | JSON com `texto` | HTTP 200 com o resumo estruturado |
| POST | `/resumo/link` | JSON com `url` | HTTP 200 com o resumo estruturado |

A rota de status não consulta AO3 ou Gemini. Você pode experimentar as requisições pelo Swagger UI.

### Por texto

Corpo de uma requisição a `POST /resumo`:

```json
{
  "texto": "Ana voltou à biblioteca depois de muitos anos e encontrou Bia esperando com uma carta que nenhuma das duas tinha coragem de abrir."
}
```

### Por link

Corpo ilustrativo para `POST /resumo/link`; substitua os números por uma obra ou capítulo acessível:

```json
{
  "url": "https://archiveofourown.org/works/123/chapters/456"
}
```

São aceitos links HTTPS de `archiveofourown.org` ou `www.archiveofourown.org`, nos caminhos `/works/ID`, `/works/ID/chapters/ID` e `/chapters/ID`. Não são aceitos credenciais ou portas explícitas na URL.

Os links são normalizados para o domínio principal, com `view_adult=true`; outros parâmetros e fragmentos são descartados, inclusive `view_full_work`. Links de obras usam o capítulo exibido na página, sem percorrer a obra inteira. O texto extraído também deve ter entre 50 e 200.000 caracteres.

### Resposta

Exemplo ilustrativo de saída das duas rotas:

```json
{
  "titulo": "Uma carta à espera",
  "resumo": "Um reencontro na biblioteca traz lembranças e assuntos pendentes. A expectativa em torno de uma carta aproxima duas antigas amigas.",
  "personagens": ["Ana", "Bia"],
  "eventos_importantes": [
    "Ana retorna à biblioteca.",
    "Bia espera por ela com uma carta fechada."
  ],
  "clima": "Expectativa nostálgica"
}
```

Todos os campos são obrigatórios. `personagens` e `eventos_importantes` são listas de strings; os demais campos são strings não vazias. O título é gerado pelo modelo, sem extração do título original da página.

O schema valida a estrutura. As orientações de tamanho do resumo, seleção de personagens e quantidade de palavras em `clima` são instruções do prompt e dependem da geração.

### Erros tratados

| HTTP | Situação |
| --- | --- |
| 422 | Entrada inválida, URL não permitida, capítulo ausente/fora dos limites ou geração sem resultado utilizável |
| 502 | Falha de comunicação com AO3 ou Gemini, ou resposta do provedor incompatível com o contrato |
| 504 | Orçamento total da geração esgotado ou timeout reportado pelo Gemini |

As respostas de erro usam o campo `detail`. Erros de validação de entrada retornam uma lista de detalhes; erros tratados pela aplicação retornam uma mensagem.

O timeout configurado cobre **a etapa de geração**, incluindo chamadas, tentativas e intervalos. O scraping ocorre antes dela, com timeout de rede de 10 segundos por requisição e até três redirecionamentos validados; portanto, o tempo total do fluxo por link pode ser maior.

## Estrutura

```text
app/
|-- main.py                   # FastAPI, ciclo de vida e frontend estático
|-- config.py                 # configuração e validação de ambiente
|-- ao3.py                    # validação e normalização de URLs do AO3
|-- routers/resumo.py         # coordenação das rotas e tratamento de erros
|-- schemas/resumo.py         # contratos Pydantic
|-- scraper/ao3_scraper.py     # extração de um capítulo público
|-- llm/
|   |-- base.py               # contrato abstrato assíncrono
|   |-- gemini.py             # integração, timeout e novas tentativas
|   `-- prompts.py            # instruções do modelo
`-- frontend/
    |-- index.html
    |-- script.js
    `-- style.css
testes/                       # testes Python e JavaScript
.github/workflows/tests.yml   # verificações em pushes e pull requests
.env.example                  # configuração de exemplo, sem chave
pytest.ini                    # descoberta de testes restrita a testes/
requirements.txt              # dependências de execução
requirements-dev.txt          # dependências de desenvolvimento
```

Os scripts `teste_prompt.py` e `testar_*.py` na raiz são experimentos manuais. Alguns exigem substituir uma URL de exemplo e fornecer `capitulo.txt` ou `capitulo_via_scraper.txt`; podem acessar serviços externos e gravar texto localmente. Apesar do nome, `testar_api.py` compara textos e não testa os endpoints HTTP.

## Testes

Após instalar `requirements-dev.txt`:

```bash
python -m pytest
python -m pip check
```

Os testes Python cobrem configuração, schemas, rotas, extração, redirecionamentos, respostas inválidas, tentativas, timeout e liberação dos clientes. Usam serviços simulados e não precisam de uma chave real nem acessam AO3 ou Gemini.

Para testar o JavaScript, com Node.js 22 ou superior:

```bash
node --test testes/frontend.test.cjs
```

Esses testes usam uma simulação do DOM para conferir troca de abas, envio das requisições, mensagens de erro e renderização de texto gerado sem interpretá-lo como HTML. Não substituem uma verificação visual no navegador.

O workflow do GitHub Actions instala as dependências e executa os testes Python e JavaScript em pushes e pull requests. A integração real com os serviços depende de rede, acesso à obra, chave e disponibilidade do modelo.

## Conteúdo, privacidade e limites

O texto colado ou extraído do AO3 é enviado à **API externa do Gemini**. O processamento não é inteiramente local. A aplicação não implementa armazenamento de capítulos ou resumos, banco de dados, histórico ou cache.

A interface renderiza o conteúdo gerado como texto. A API e o frontend usam a mesma origem, sem uma política CORS que libere acesso de qualquer site.

- O scraper depende do HTML do AO3 e não implementa login; obras restritas podem não ser acessíveis.
- Resumos podem omitir informações ou conter imprecisões; eventos importantes podem revelar spoilers.
- A interface depende de Tailwind e fontes carregados de serviços externos.
- O projeto é voltado ao uso pessoal/local. Não implementa autenticação ou controle de consumo; uma hospedagem pública exige esses controles.

Mantenha a chave fora do versionamento e use conteúdo que você tenha autorização para processar. O `.gitignore` exclui `.env`, ambientes virtuais, caches e arquivos de capítulos usados nos experimentos.
