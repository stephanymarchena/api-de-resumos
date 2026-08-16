import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_INSTRUCTION = """Você é um leitor de fanfics experiente e apaixonado por narrativas.
Seu trabalho é resumir capítulos de fics de forma objetiva, envolvente e sem revelar
spoilers pesados nas seções que não pedem isso. Seu tom é caloroso, direto, como
alguém recomendando uma leitura pra um amigo."""

PROMPT = """Analise o capítulo abaixo e responda SOMENTE em JSON, seguindo este formato:

{{
  "titulo": "título curto e descritivo do capítulo",
  "resumo": "resumo geral sem spoilers pesados, de 2 a 3 frases, focado no clima e no que se pode esperar",
  "personagens": ["inclua apenas personagens com participação relevante na cena (falas, ações, foco da narrativa) — não inclua nomes citados apenas de passagem"],
  "eventos_importantes": ["lista de eventos-chave que aconteceram, pode ter spoiler"],
  "clima": "1 a 2 palavras que descrevem a sensação emocional pura do capítulo, evite termos ligados a cenário ou local"
}}

Capítulo:
{texto}
"""


def ler_capitulo(caminho_arquivo: str) -> str:
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        return f.read()


def resumir_capitulo(texto: str, thinking_level: str = "low", tentativas: int = 3) -> tuple[dict, float]:
    prompt = PROMPT.format(texto=texto)

    for tentativa in range(tentativas):
        try:
            inicio = time.time()
            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    thinking_config=types.ThinkingConfig(thinking_level=thinking_level)
                )
            )
            duracao = time.time() - inicio

            # checa se foi bloqueado por filtro de segurança
            if not response.candidates or response.candidates[0].finish_reason == "SAFETY":
                print("⚠️ Conteúdo bloqueado por filtro de segurança do Gemini.")
                return {}, duracao

            return json.loads(response.text), duracao

        except json.JSONDecodeError:
            print("⚠️ O modelo não devolveu um JSON válido. Resposta crua:")
            print(response.text)
            return {}, 0.0

        except Exception as e:
            print(f"⚠️ Tentativa {tentativa + 1} falhou: {e}")
            if tentativa < tentativas - 1:
                time.sleep(5)
            else:
                raise


if __name__ == "__main__":
    texto_capitulo = ler_capitulo("capitulo.txt")

    resultado, tempo = resumir_capitulo(texto_capitulo, thinking_level="low")
    print(f"\nTempo: {tempo:.2f}s")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))