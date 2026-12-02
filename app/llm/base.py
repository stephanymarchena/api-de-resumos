"""Contrato compartilhado pelos provedores de resumo."""
from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    async def resumir_capitulo(self, texto: str) -> dict:
        """Retorna o resumo estruturado ou {} se não houver resultado utilizável."""
        ...

    async def close(self) -> None:
        """Libera recursos do provedor, quando houver."""
