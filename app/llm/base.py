from abc import ABC, abstractmethod

class LLMProvider(ABC):
    '''
    Classe abstrata para funcionar como um contrato, caso eu troque a llm um dia. 
    '''


@abstractmethod 
def resumir_capitulo(self, texto:str) -> dict:
    """Recebe o texto de um capítulo, devolve um dict estruturado
           com: titulo, resumo, personagens, eventos_importantes, clima.
   
           Levanta uma exceção se o provider falhar após tentativas de retry,
           ou devolve {} se o conteúdo for bloqueado por filtro de segurança.
           """ 

    ...