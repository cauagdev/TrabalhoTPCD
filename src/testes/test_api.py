import pytest

from src.api.open_library import OpenLibraryClient
from src.api.search import SearchAPIClient
from src.api.authors_api import AuthorsAPIClient
from src.api.subjects_api import SubjectsAPIClient
from src.api.excecoes import ErroConexaoAPIException, NenhumResultadoException


def test_erro_conexao_api():
    cliente = OpenLibraryClient(timeout=2)
    cliente.BASE_URL = "http://127.0.0.1:1"  # endereço inválido para forçar erro de rede

    with pytest.raises(ErroConexaoAPIException):
        cliente._fazer_requisicao_get("/search.json")


def test_buscas_vazias():
    with pytest.raises(NenhumResultadoException):
        SearchAPIClient().buscar_livros("")
    with pytest.raises(NenhumResultadoException):
        AuthorsAPIClient().buscar_autor_por_chave("")
    with pytest.raises(NenhumResultadoException):
        SubjectsAPIClient().buscar_por_assunto("")


def test_search_conexao_real():
    livros = SearchAPIClient().buscar_livros("Duna", limite=1)
    assert len(livros) == 1
    assert livros[0].get_titulo() != ""


def test_subjects_conexao_real():
    resultado = SubjectsAPIClient().buscar_por_assunto("fantasy", limite=1)
    assert resultado["slug"] == "fantasy"
    assert len(resultado["livros"]) == 1