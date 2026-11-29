class EntidadeOpenLibrary:
    """Superclasse que representa qualquer registro da api open library"""

    def __init__(self, chave: str, nome:str):
        self._chave = chave
        self._nome = nome

    def get_chave(self) -> str:
        return self._chave

    def get_nome(self) -> str:
        return self._nome

    def __str__(self) -> str:
        return f"[{self._chave}] {self._nome}"