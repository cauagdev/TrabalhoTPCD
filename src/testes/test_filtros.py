import pytest
from src.processamento.filtros import ( 
    filtragem_por_periodo,
    filtragem_por_idioma,
    filtragem_por_avaliacao,
    filtragem_por_assunto,
    ordena_livros,)


class Livroteste: #classe criada pra aplicação dos testes
    def __init__(self, titulo, ano, nota, idiomas, assuntos):
        self.titulo = titulo
        self.ano = ano
        self.nota = nota
        self.idiomas = idiomas
        self.assuntos = assuntos

    def get_titulo(self): 
        return self.titulo
    def get_ano_publicacao(self): 
        return self.ano
    def get_avaliacao_media(self): 
        return self.nota
    def get_idiomas(self): 
        return self.idiomas
    def get_assuntos(self): 
        return self.assuntos
    def get_quantidade_edicoes(self): #números fixos, pois não vão ser usados nesse teste
        return 1
    def get_numero_paginas(self): 
        return 100


livros_teste = [
    Livroteste("Livro de Python", 2010, 4.0, ["por"], ["Programação"]),
    Livroteste("Livro de CD", 2020, 4.8, ["eng"], ["Tecnologia", "Ciência"]),
    Livroteste("História", None, 3.5, ["por", "eng"], ["História"]),
] #lista com os objetos criados pros testes 


def test_filtragem_por_periodo():
    resultado = filtragem_por_periodo(livros_teste, 2015, 2025)
    assert len(resultado) == 1 
    assert resultado[0].get_titulo() == "Livro de CD"


def test_filtragem_por_idioma():
    resultado = filtragem_por_idioma(livros_teste, "eng")
    assert len(resultado) == 2


def test_filtragem_por_avaliacao():
    resultado = filtragem_por_avaliacao(livros_teste, 4.5)
    assert len(resultado) == 1


def test_filtragem_por_assunto():
    resultado = filtragem_por_assunto(livros_teste, "ciência")
    assert len(resultado) == 1


def test_ordena_livros():
    resultado = ordena_livros(livros_teste, criterio="ano", decrescente=True)
    assert resultado[0].get_titulo() == "Livro de CD"



def test_filtros_com_texto_vazio_retornam_todos():
    assert len(filtragem_por_idioma(livros_teste, "")) == 3
    assert len(filtragem_por_assunto(livros_teste, "")) == 3


def test_ordena_livros_coloca_none_no_final():
    resultado = ordena_livros(livros_teste, criterio="ano", decrescente=True)
    assert resultado[-1].get_titulo() == "História"


def test_ordena_livros_criterio_invalido():
    with pytest.raises(ValueError):
        ordena_livros(livros_teste, criterio="preco")


def test_filtragem_por_periodo_invalido():
    with pytest.raises(ValueError):
        filtragem_por_periodo(livros_teste, 2025, 2015)


def test_filtragem_por_avaliacao_invalida():
    with pytest.raises(ValueError):
        filtragem_por_avaliacao(livros_teste, 6.0)