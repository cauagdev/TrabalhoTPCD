from src.models.entidade import EntidadeOpenLibrary
from src.models.autor import Autor


def test_entidade():
    entidade = EntidadeOpenLibrary("OL1A", "Teste")
    assert entidade.get_chave() == "OL1A"
    assert str(entidade) == "[OL1A] Teste"


def test_autor_da_api():
    dados = {"key": "/authors/OL23919A", "name": "J. K. Rowling", "bio": {"value": "Autora"}}
    autor = Autor.from_api_dict(dados)
    autor.adicionar_obra("Harry Potter")

    assert autor.get_chave() == "OL23919A"
    assert autor.get_biografia() == "Autora"
    assert autor.get_total_obras() == 1


def test_autor_dados_ausentes():
    autor = Autor.from_api_dict({})
    assert autor.get_chave() == "Desconhecida"
    assert autor.get_nome() == "Nome desconhecido"
    assert autor.get_data_nascimento() == "Não informada"