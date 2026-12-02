from src.processamento.analise import (
    calcular_media,
    resumir_metricas,
    contar_por_decada,
    contar_idiomas,
    top_autores,
    top_assuntos,
    preparar_tabela,
    analisar_autor,
)


class Livroteste:
    def __init__(self, titulo, ano, nota, paginas, edicoes, idiomas, autores, assuntos):
        self.titulo = titulo
        self.ano = ano
        self.nota = nota
        self.paginas = paginas
        self.edicoes = edicoes
        self.idiomas = idiomas
        self.autores = autores
        self.assuntos = assuntos

     # getters 
    def get_titulo(self): 
        return self.titulo
    def get_ano_publicacao(self): 
        return self.ano
    def get_avaliacao_media(self): 
        return self.nota
    def get_numero_paginas(self): 
        return self.paginas
    def get_quantidade_edicoes(self): 
        return self.edicoes
    def get_idiomas(self): 
        return self.idiomas
    def get_autores(self): 
        return self.autores
    def get_assuntos(self): 
        return self.assuntos
    def to_dict(self): 
        return {"Título": self.titulo, "Ano": self.ano}


class Autorteste:
    def __init__(self, nome, obras):
        self.nome = nome
        self.obras = obras

    def get_nome(self): 
        return self.nome
    def get_obras(self): 
        return self.obras
    def get_total_obras(self): 
        return len(self.obras)


livros_teste = [
    Livroteste("A Guerra dos Tronos", 1996, 5.0, 600, 10, ["eng", "POR"], ["George R. R. Martin"], ["Fantasia", "Aventura"]),
    Livroteste("A Dança dos Dragões", 2011, 4.0, 800, 20, ["eng"], ["George R. R. Martin"], ["Fantasia"]),
    Livroteste("Misterioso", None, None, None, 0, [], ["Autor desconhecido"], ["Mistério"]),
]


def test_calcular_media():
    assert calcular_media([4.0, 5.0, 3.0]) == 4.0
    assert calcular_media([]) is None


def test_resumir_metricas():
    resultado = resumir_metricas(livros_teste)
    assert resultado["total_livros"] == 3
    assert resultado["media_paginas"] == 700.0
    assert resultado["media_avaliacao"] == 4.5
    assert resultado["media_edicoes"] == 10.0
    assert resultado["ano_mais_antigo"] == 1996
    assert resultado["ano_mais_recente"] == 2011


def test_resumir_metricas_lista_vazia():
    resultado = resumir_metricas([])
    assert resultado["total_livros"] == 0
    assert resultado["media_paginas"] is None
    assert resultado["ano_mais_antigo"] is None


def test_contar_por_decada():
    resultado = contar_por_decada(livros_teste)
    assert resultado == {"1990s": 1, "2010s": 1}


def test_contar_idiomas():
    resultado = contar_idiomas(livros_teste)
    assert resultado == {"eng": 2, "por": 1}


def test_top_autores():
    resultado = top_autores(livros_teste)
    assert resultado == {"George R. R. Martin": 2}
    assert "Autor desconhecido" not in resultado


def test_top_assuntos():
    resultado = top_assuntos(livros_teste)
    assert resultado["Fantasia"] == 2
    assert resultado["Aventura"] == 1


def test_preparar_tabela():
    resultado = preparar_tabela(livros_teste)
    assert len(resultado) == 3
    assert resultado[0] == {"Título": "A Guerra dos Tronos", "Ano": 1996}


def test_analisar_autor():
    autor = Autorteste("George R. R. Martin", [livros_teste[0], livros_teste[1]])
    resultado = analisar_autor(autor)
    assert resultado["nome"] == "George R. R. Martin"
    assert resultado["total_obras"] == 2
    assert resultado["ano_primeira_obra"] == 1996
    assert resultado["ano_ultima_obra"] == 2011
    assert resultado["media_paginas"] == 700.0
    assert resultado["obras_por_decada"] == {"1990s": 1, "2010s": 1}
    assert resultado["principais_assuntos"]["Fantasia"] == 2