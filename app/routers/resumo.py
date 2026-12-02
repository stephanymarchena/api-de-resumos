"""Rotas de geração por texto e por link."""
import logging

import httpx
import requests
from fastapi import APIRouter, Depends, HTTPException, Request
from google.genai import errors
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from app.llm.base import LLMProvider
from app.schemas.resumo import ResumoInput, ResumoLinkInput, ResumoOutput
from app.scraper.ao3_scraper import extrair_capitulo_ao3

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Resumos"])


def get_provider(request: Request) -> LLMProvider:
    return request.app.state.provider


async def gerar_resumo(texto: str, provider: LLMProvider) -> ResumoOutput:
    try:
        resultado = await provider.resumir_capitulo(texto)
    except TimeoutError as exc:
        raise HTTPException(504, "O modelo demorou demais para responder. Tente novamente.") from exc
    except (errors.APIError, httpx.RequestError) as exc:
        logger.warning("Falha na comunicação com Gemini: %s.", type(exc).__name__)
        raise HTTPException(502, "Não foi possível consultar o Gemini. Verifique a configuração e tente novamente.") from exc

    if not resultado:
        raise HTTPException(422, "Não foi possível gerar o resumo. O conteúdo pode ter sido bloqueado ou a resposta foi inválida.")
    try:
        return ResumoOutput.model_validate(resultado)
    except ValidationError as exc:
        raise HTTPException(502, "O modelo retornou um resumo em formato inesperado.") from exc


@router.post("/resumo", response_model=ResumoOutput)
async def criar_resumo(dados: ResumoInput, provider: LLMProvider = Depends(get_provider)):
    return await gerar_resumo(dados.texto, provider)


@router.post("/resumo/link", response_model=ResumoOutput)
async def criar_resumo_via_link(dados: ResumoLinkInput, provider: LLMProvider = Depends(get_provider)):
    try:
        capitulo = await run_in_threadpool(extrair_capitulo_ao3, dados.url)
        texto = ResumoInput(texto=capitulo["texto"]).texto
    except ValueError as exc:
        raise HTTPException(422, "Não foi possível extrair um capítulo com 50 a 200.000 caracteres. Verifique o link e se a obra é pública.") from exc
    except requests.exceptions.RequestException as exc:
        logger.warning("Falha na comunicação com AO3: %s.", type(exc).__name__)
        raise HTTPException(502, "Não foi possível acessar o AO3. Tente novamente mais tarde.") from exc
    return await gerar_resumo(texto, provider)
