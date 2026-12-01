from src.api.open_library import OpenLibraryClient
from src.api.excecoes import NenhumResultadoException
from src.models.livro import Livro


class SearchAPIClient(OpenLibraryClient):
    """Cliente responsável por consultar Search API da Open Library."""

    def buscar_livros(self, termo: str, tipo_busca: str = "geral", limite: int = 20) -> list:
        """Busca livros na Search API e retorna uma lista de objetos Livro."""
        termo_limpo = termo.strip() if termo else ""
        if not termo_limpo:
            raise NenhumResultadoException("(busca vazia)")

        # define qual parametro enviar conforme o critério escolhido na interface
        mapa_parametros = {
            "geral": "q",
            "titulo": "title",
            "autor": "author",
        }
        chave_param = mapa_parametros.get(tipo_busca, "q")

        # só é solicitado apenas os campos que a classe Livro usa (deixa a API mais rápida)
        campos = (
            "key,title,author_name,author_key,first_publish_year,"
            "number_of_pages_median,language,subject,ratings_average,edition_count"
        )

        params = {
            chave_param: termo_limpo,
            "limit": limite,
            "fields": campos,
        }

        dados = self._fazer_requisicao_get("/search.json", params=params)
        documentos = dados.get("docs", [])

        if not documentos:
            raise NenhumResultadoException(termo_limpo)

        # converte cada dicionário JSON em um objeto Livro limpo
        livros = [Livro.from_api_dict(doc) for doc in documentos]
        return livros