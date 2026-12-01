def filtragem_por_periodo(livros, ano_inicio, ano_fim = None):#ano_fim = None, pois permite o usuário passar apenas o ano inical
    """Essa função vai retornar livros publicados filtrados no período especificado pelo usuário"""
    if ano_inicio is not None and ano_fim is not None and ano_inicio > ano_fim: # trava de segurança 
        raise ValueError("O ano inicial não pode ser maior que o ano final.")

    def esta_no_periodo(livro): # função interna pra analisar livro por livro
        ano = livro.get_ano_publicacao()
        if ano is None:
            return False
        if ano_inicio is not None and ano < ano_inicio:
            return False
        if ano_fim is not None and ano > ano_fim:
            return False
        return True

    return list(filter(esta_no_periodo, livros))


def filtragem_por_idioma(livros, idioma):
    """ Essa função vai retornar livros de acordo com o idioma especificado pelo usuário."""
    if not idioma: # trava de segurança 
        return list(livros) # vai devolver toda a lista de volta, se não tiver idioma

    idioma_buscado = idioma.strip().lower()

    def tem_idioma(livro): # função interna pra analisar livro por livro
        idiomas_do_livro = [i.lower() for i in livro.get_idiomas()]
        return idioma_buscado in idiomas_do_livro

    return list(filter(tem_idioma, livros))


def filtragem_por_avaliacao(livros, nota_minima):
    """essa função vai retornar apenas os livros com avaliação maior ou igual à nota mínima."""
    if nota_minima < 0 or nota_minima > 5: # trava de segurança 
        raise ValueError("A nota mínima deve estar entre 0 e 5.")

    def atinge_nota(livro): # função interna pra analisar livro por livro
        nota = livro.get_avaliacao_media()
        return nota is not None and nota >= nota_minima

    return list(filter(atinge_nota, livros))


def filtragem_por_assunto(livros, assunto):
    """essa função vai retornar apenas os livros que contêm o texto buscado nos assuntos."""
    if not assunto: # trava de segurança 
        return list(livros)

    termo = assunto.strip().lower() 

    def tem_assunto(livro): # função interna pra analisar livro por livro
        for item in livro.get_assuntos():
            if termo in item.lower():
                return True
        return False

    return list(filter(tem_assunto, livros))


def ordena_livros(livros, criterio="ano", decrescente=True): #ano fica como critério padrão
    """Essa função vai ordenar os livros por ano, avaliacao, edicoes, paginas ou titulo."""
    opcoes = { #aqui temos as funções inline para pegar as informações com bases nas opções 
        "ano": lambda livro: livro.get_ano_publicacao(),
        "avaliacao": lambda livro: livro.get_avaliacao_media(),
        "edicoes": lambda livro: livro.get_quantidade_edicoes(),
        "paginas": lambda livro: livro.get_numero_paginas(),
        "titulo": lambda livro: livro.get_titulo().lower(),
    }

    if criterio not in opcoes:  # trava de segurança 
        raise ValueError("Critério inválido.")

    pegar_valor = opcoes[criterio]

    # Separa livros que têm o dado dos que estão vazios (None) para não dar erro ao ordenar
    com_valor = [livro for livro in livros if pegar_valor(livro) is not None]
    sem_valor = [livro for livro in livros if pegar_valor(livro) is None]

    ordenados = sorted(com_valor, key=pegar_valor, reverse=decrescente)
    return ordenados + sem_valor