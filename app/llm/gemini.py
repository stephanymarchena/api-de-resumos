"""Integração assíncrona com Gemini, com orçamento total de tempo."""
import asyncio
import logging

import httpx
from google import genai
from google.genai import errors, types
from pydantic import ValidationError

from app.llm.base import LLMProvider
from app.llm.prompts import PROMPT_RESUMO, SYSTEM_INSTRUCTION
from app.schemas.resumo import ResumoOutput

logger = logging.getLogger(__name__)
RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}


class GeminiProvider(LLMProvider):
    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.6-flash",
        timeout_seconds: float = 30,
    ):
        if timeout_seconds <= 0:
            raise ValueError("O timeout deve ser positivo.")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=max(1, int(timeout_seconds * 1000)),
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )

    async def resumir_capitulo(self, texto: str) -> dict:
        # Inclui chamadas, novas tentativas e intervalos entre elas.
        async with asyncio.timeout(self.timeout_seconds):
            return await self._gerar_resumo(texto)

    async def _gerar_resumo(self, texto: str) -> dict:
        prompt = PROMPT_RESUMO.format(texto=texto)
        for tentativa in range(3):
            try:
                response = await self.client.aio.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        response_mime_type="application/json",
                        response_schema=ResumoOutput,
                        thinking_config=types.ThinkingConfig(
                            thinking_level=types.ThinkingLevel.LOW,
                        ),
                    ),
                )
                if not response.candidates or response.candidates[0].finish_reason == "SAFETY":
                    return {}
                return ResumoOutput.model_validate_json(response.text or "").model_dump()
            except ValidationError:
                logger.warning("Gemini retornou um resumo inválido (tentativa %d/3).", tentativa + 1)
                if tentativa == 2:
                    return {}
            except httpx.TimeoutException as exc:
                raise TimeoutError("Tempo de resposta do Gemini excedido.") from exc
            except errors.APIError as exc:
                if tentativa == 2 or exc.code not in RETRYABLE_STATUS:
                    if exc.code in {408, 504}:
                        raise TimeoutError("Tempo de resposta do Gemini excedido.") from exc
                    raise
            except httpx.TransportError:
                if tentativa == 2:
                    raise
            await asyncio.sleep(1)
        return {}

    async def close(self) -> None:
        try:
            await self.client.aio.aclose()
        finally:
            self.client.close()
