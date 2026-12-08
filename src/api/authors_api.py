from src.api.open_library import OpenLibraryClient
from src.api.excecoes import NenhumResultadoException
from src.models.autor import Autor
from src.models.livro import Livro


class AuthorsAPIClient(OpenLibraryClient):
    """Cliente responsável por consultar a Authors API da Open Library."""

    def buscar_autor_por_chave(self, chave_autor: str, limite_obras: int = 30) -> Autor:
        """Consulta os dados biográficos e as obras de um autor pelo seu id."""
        chave_limpa = chave_autor.replace("/authors/", "").strip() if chave_autor else ""
        if not chave_limpa:
            raise NenhumResultadoException("(chave de autor vazia)")

        # Busca os dados do perfil do autor
        dados_autor = self._fazer_requisicao_get(f"/authors/{chave_limpa}.json")
        if not dados_autor or "name" not in dados_autor:
            raise NenhumResultadoException(chave_limpa)

        # Busca as obras do autor via /search.json para obter ano, páginas, edições e nota
        dados_busca = self._fazer_requisicao_get(
            "/search.json",
            params={
                "author_key": chave_limpa,
                "limit": limite_obras,
                "fields": (
                "key,title,author_name,author_key,"
                    "first_publish_year,number_of_pages_median,"
                    "language,subject,ratings_average,edition_count"
                ),
            },
        )
        obras = [Livro.from_api_dict(doc) for doc in dados_busca.get("docs", [])]

        return Autor.from_api_dict(dados_autor, obras=obras)

    def buscar_autores_por_nome(self, nome: str, limite: int = 10) -> list[Autor]:
        """Busca autores pelo nome e retorna uma lista de objetos Autor."""
        nome_limpo = nome.strip() if nome else ""
        if not nome_limpo:
            raise NenhumResultadoException("(nome de autor vazio)")

        dados = self._fazer_requisicao_get(
            "/search/authors.json",
            params={"q": nome_limpo, "limit": limite},
        )
        documentos = dados.get("docs") or []
        if not documentos:
            raise NenhumResultadoException(nome_limpo)

        return [Autor.from_api_dict(doc) for doc in documentos]