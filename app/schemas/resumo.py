from pydantic import BaseModel, Field

class ResumoInput(BaseModel):
    "Aqui entra o que o usuario vai querer resumir"
    texto: str = Field(..., min_length=50, description="Texto do capítulo a ser resumido")


class ResumoOutput(BaseModel):
    "O que a api vai devolver pro usuario"
    titulo: str
    resumo: str
    personagens: list[str]
    eventos_importantes: list[str]
    clima: str

class ResumoLinkInput(BaseModel):
    "Esse schema aqui é pra conversar com o que o usário vai mandar lá do ao3"
    url: str= Field(..., description="URL de um capítulo do Archive of Our Own (AO3)")