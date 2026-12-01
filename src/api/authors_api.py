import re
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

        # busca os dados do perfil do autor
        dados_autor = self._fazer_requisicao_get(f"/authors/{chave_limpa}.json")
        if not dados_autor or "name" not in dados_autor:
            raise NenhumResultadoException(chave_limpa)

        nome_autor = dados_autor.get("name", "Autor desconhecido")

        # busca as obras associadas a esse autor
        dados_obras = self._fazer_requisicao_get(
            f"/authors/{chave_limpa}/works.json",
            params={"limit": limite_obras},
        )
        entradas = dados_obras.get("entries", [])

        # converte cada obra do endpoint /works.json para um objeto livro
        obras = [
            self._converter_obra_para_livro(entrada, nome_autor, chave_limpa)
            for entrada in entradas
        ]

        return Autor.from_api_dict(dados_autor, obras=obras)

    def _converter_obra_para_livro(self, entrada: dict, nome_autor: str, chave_autor: str) -> Livro:
        """Adapta o dicionário de /authors/{id}/works.json para a classe livro."""
        chave_obra = entrada.get("key", "").replace("/works/", "") or "DESCONHECIDA"
        titulo = entrada.get("title") or "Título desconhecido"
        assuntos = entrada.get("subjects") or []

        # extrai 4 dgitos de ano de strings como "1965" ou "October 1, 1965"
        data_pub = str(entrada.get("first_publish_date") or "")
        match_ano = re.search(r"\b(1\d{3}|20\d{2})\b", data_pub)
        ano = int(match_ano.group(1)) if match_ano else None

        return Livro(
            chave=chave_obra,
            titulo=titulo,
            autores=[nome_autor],
            chaves_autores=[chave_autor],
            ano_publicacao=ano,
            assuntos=assuntos,
        )