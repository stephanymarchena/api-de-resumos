"""Contratos de entrada e saída da API."""
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.ao3 import normalizar_url_ao3

MIN_TEXT_LENGTH = 50
MAX_TEXT_LENGTH = 200_000


class ResumoInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    texto: str = Field(
        min_length=MIN_TEXT_LENGTH,
        max_length=MAX_TEXT_LENGTH,
        description="Texto do capítulo a ser resumido",
    )


class ResumoOutput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    titulo: str = Field(min_length=1)
    resumo: str = Field(min_length=1)
    personagens: list[str]
    eventos_importantes: list[str]
    clima: str = Field(min_length=1)


class ResumoLinkInput(BaseModel):
    url: str = Field(max_length=2048, description="Link HTTPS de uma obra ou capítulo do AO3")

    @field_validator("url")
    @classmethod
    def validar_url(cls, url: str) -> str:
        return normalizar_url_ao3(url)
