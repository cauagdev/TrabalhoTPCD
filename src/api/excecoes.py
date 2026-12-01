class OpenLibraryException(Exception):
    """Exceção base para erros relacionados as APIs da Open Library"""

    def __init__(self, mensagem: str, *args):
        self._mensagem = mensagem
        super().__init__(mensagem, *args)

    def get_mensagem(self) -> str:
        return self._mensagem

class ErroConexaoAPIException(OpenLibraryException):
    """Chamada quando há falha de rede, timeout ou erro http (ex: 500, 429)"""

    def __init__(self, url: str, detalhe: str = "", *args):
        self._url = url
        mensagem = f"Falha ao comunicar com a API ({url}). {detalhe}".strip()
        super().__init__(mensagem, *args)

    def get_url(self) -> str:
        return self._url

class NenhumResultadoException(OpenLibraryException):
    """Chamada quando a busca é válida, mas a API não retorna nenhum registro"""

    def __init__(self, termo_busca: str, *args):
        self._termo_busca = termo_busca
        mensagem = f"Nenhum resultado encontrado para '{termo_busca}'."
        super().__init__(mensagem, *args)

    def get_termo_busca(self) -> str:
        return self._termo_busca