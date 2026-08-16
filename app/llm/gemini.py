import json
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturoTimeoutError

from google import genai
from google.genai import types

from app.llm.base import LLMProvider
from app.llm.prompts import SYSTEM_INSTRUCTION, PROMPT_RESUMO


class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gemini-3.6-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def _chamar_gemini(self, prompt: str, thinking_level: str):
        return self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                thinking_config=types.ThinkingConfig(thinking_level=thinking_level)
            )
        )

    def resumir_capitulo(
        self,
        texto: str,
        thinking_level: str = "low",
        tentativas_formato: int = 3,
        tentativas_seguranca: int = 1,
        timeout_segundos: int = 30,
    ) -> dict:
        prompt = PROMPT_RESUMO.format(texto=texto)

        for tentativa in range(tentativas_formato):
            try:
                with ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(self._chamar_gemini, prompt, thinking_level)
                    response = future.result(timeout=timeout_segundos)

                if not response.candidates or response.candidates[0].finish_reason == "SAFETY":
                    print(f"⚠️ [Tentativa {tentativa + 1}] Conteúdo retido pelo filtro de segurança.")
                    if tentativa < tentativas_seguranca:
                        time.sleep(5)
                        continue
                    return {}

                return json.loads(response.text)

            except FuturoTimeoutError:
                print(f"⚠️ [Tentativa {tentativa + 1}] Gemini não respondeu em {timeout_segundos}s.")
                if tentativa < tentativas_formato - 1:
                    continue
                raise TimeoutError(f"O modelo não respondeu em {timeout_segundos} segundos.")

            except json.JSONDecodeError:
                print(f"⚠️ [Tentativa {tentativa + 1}/{tentativas_formato}] JSON inválido, tentando de novo.")
                if tentativa < tentativas_formato - 1:
                    time.sleep(5)
                    continue
                return {}

            except Exception as e:
                print(f"⚠️ Tentativa {tentativa + 1} falhou por erro de sistema/rede: {e}")
                if tentativa < tentativas_formato - 1:
                    time.sleep(5)
                else:
                    raise

        return {}