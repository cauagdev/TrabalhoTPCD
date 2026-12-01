from collections import Counter
from functools import reduce


def calcular_media(valores): #função auxiliar 
    """Calcula a média de uma lista de números usando reduce."""
    if not valores:
        return None
    soma = reduce(lambda total, numero: total + numero, valores, 0)
    return round(soma / len(valores), 2)


def resumir_metricas(livros):
    """Calcula e retorna um resumo geral dos livros"""
    if not livros: #trava de segurança
        return {
            "total_livros": 0,
            "media_paginas": None,
            "media_avaliacao": None,
            "media_edicoes": 0.0,
            "ano_mais_antigo": None,
            "ano_mais_recente": None,
        }

    paginas = [l.get_numero_paginas() for l in livros if l.get_numero_paginas() is not None]
    avaliacoes = [l.get_avaliacao_media() for l in livros if l.get_avaliacao_media() is not None]
    edicoes = [l.get_quantidade_edicoes() for l in livros]
    anos = [l.get_ano_publicacao() for l in livros if l.get_ano_publicacao() is not None]

    return { #aqui é a parte que retorna o resumo
        "total_livros": len(livros),
        "media_paginas": calcular_media(paginas),
        "media_avaliacao": calcular_media(avaliacoes),
        "media_edicoes": calcular_media(edicoes) or 0.0,
        "ano_mais_antigo": min(anos) if anos else None,
        "ano_mais_recente": max(anos) if anos else None,
    }


def contar_por_decada(livros):
    """Conta quantos livros foram publicados em cada década."""
    anos = [l.get_ano_publicacao() for l in livros if l.get_ano_publicacao() is not None]
    decadas = list(map(lambda ano: f"{(ano // 10) * 10}s", anos))
    contagem = Counter(decadas) #contagem de livros por década 
    return dict(sorted(contagem.items())) #organiza pela primeira informação(a década) e devolve em dicionário


def contar_idiomas(livros, top=8): # você passa o "top" de idiomas que você quiser
    """Essa função vai retorna os idiomas mais frequentes entre os livros."""
    todos_idiomas = [] #lista pra contagem
    for livro in livros:
        for idioma in livro.get_idiomas():
            todos_idiomas.append(idioma.lower())

    return dict(Counter(todos_idiomas).most_common(top))


def top_autores(livros, top=10):
    """Essa função vai retornar os autores que mais aparecem na lista de livros."""
    autores = [] #lista pra contagem
    for livro in livros:
        for autor in livro.get_autores():
            if autor != "Autor desconhecido":
                autores.append(autor)

    return dict(Counter(autores).most_common(top))


def top_assuntos(livros, top=10):
    """Retorna os assuntos mais frequentes na lista de livros."""
    assuntos = [] #lista pra contagem
    for livro in livros:
        for assunto in livro.get_assuntos():
            assuntos.append(assunto)

    return dict(Counter(assuntos).most_common(top))


def preparar_tabela(livros): 
    """Transforma a lista de objetos Livro em uma lista de dicionários para a montagem da tabela."""
    return list(map(lambda livro: livro.to_dict(), livros))


def analisar_autor(autor):
    """Essa funçaõ vai gerar um resumo da produção de um objeto Autor."""
    obras = autor.get_obras()
    metricas = resumir_metricas(obras)

    return {
        "nome": autor.get_nome(),
        "total_obras": autor.get_total_obras(),
        "ano_primeira_obra": metricas["ano_mais_antigo"],
        "ano_ultima_obra": metricas["ano_mais_recente"],
        "media_paginas": metricas["media_paginas"],
        "media_avaliacao": metricas["media_avaliacao"],
        "obras_por_decada": contar_por_decada(obras),
        "principais_assuntos": top_assuntos(obras, top=5),
    }