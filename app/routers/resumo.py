from fastapi import APIRouter, HTTPException
from http import HTTPStatus
import requests
import time #teste de cronometro 

from app.schemas.resumo import ResumoInput, ResumoLinkInput, ResumoOutput
from app.scraper.ao3_scraper import extrair_capitulo_ao3
from app.config import GEMINI_API_KEY
from app.llm.gemini import GeminiProvider

router = APIRouter()

provider = GeminiProvider(api_key=GEMINI_API_KEY)

@router.post("/resumo", response_model=ResumoOutput)
def criar_resumo(dados: ResumoInput):
    inicio_texto = time.time()
    try:
        resultado = provider.resumir_capitulo(dados.texto)
    except TimeoutError:
        raise HTTPException(
            status_code=HTTPStatus.GATEWAY_TIMEOUT,
            detail="O modelo demorou demais para responder. Isso pode acontecer em horários de "
                   "maior demanda — tente novamente em alguns instantes."
        )

    print(f"⏱️ Gemini levou: {time.time() - inicio_texto:.2f}s")

    if not resultado:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            detail="Não foi possível gerar o resumo. O conteúdo pode ter sido "
                   "bloqueado por filtro de segurança ou o modelo falhou ao formatar a resposta."
        )

    return resultado


@router.post("/resumo/link", response_model=ResumoOutput)
def criar_resumo_via_link(dados: ResumoLinkInput):
    inicio = time.time()
    try:
        capitulo = extrair_capitulo_ao3(dados.url)
    except ValueError:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            detail="Não foi possível encontrar o conteúdo do capítulo nessa URL. "
                   "Verifique se o link é de um capítulo válido do AO3."
        )
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Erro ao acessar o AO3: {e}")
        raise HTTPException(
            status_code=HTTPStatus.BAD_GATEWAY,
            detail="Não foi possível acessar o AO3. O site pode estar fora do ar ou a URL é inválida."
        )

    print(f"⏱️ Scraping levou: {time.time() - inicio:.2f}s")

    inicio_llm = time.time()
    try:
        resultado = provider.resumir_capitulo(capitulo["texto"])
    except TimeoutError:
        raise HTTPException(
            status_code=HTTPStatus.GATEWAY_TIMEOUT,
            detail="O modelo demorou demais para responder. Isso pode acontecer em horários de "
                   "maior demanda — tente novamente em alguns instantes."
        )
    print(f"⏱️ Gemini levou: {time.time() - inicio_llm:.2f}s")

    if not resultado:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            detail="Não foi possível gerar o resumo. O conteúdo pode ter sido "
                   "bloqueado por filtro de segurança ou o modelo falhou ao formatar a resposta."
        )

    return resultado