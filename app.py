import pandas as pd
import streamlit as st
import plotly.express as px
from src.api import (
    SearchAPIClient,
    ErroConexaoAPIException,
    NenhumResultadoException,
    AuthorsAPIClient,
    SubjectsAPIClient,
)
from src.processamento.analise import (
    resumir_metricas,
    preparar_tabela,
    top_assuntos,
    top_autores,
    contar_idiomas,
    contar_por_decada,
    )
from src.processamento.filtros import(
    filtragem_por_assunto,
    filtragem_por_idioma,
    filtragem_por_avaliacao,
    filtragem_por_periodo,
    ordena_livros,
)
from collections import Counter

@st.cache_data(show_spinner=False)
def buscar_livros_cache(termo: str, limite: int) -> list:
    cliente = SearchAPIClient()
    return cliente.buscar_livros(termo=termo, tipo_busca="geral", limite=limite)

@st.cache_data(show_spinner=False)
def buscar_autor_cache(chave_autor: str, limite_obras: int):
    cliente = AuthorsAPIClient()
    return cliente.buscar_autor_por_chave(chave_autor=chave_autor, limite_obras=limite_obras)

@st.cache_data(show_spinner=False)
def buscar_autores_nome_cache(nome: str, limite: int = 10) -> list:
    cliente = AuthorsAPIClient()
    return cliente.buscar_autores_por_nome(nome=nome, limite=limite)

@st.cache_data(show_spinner=False)
def buscar_assunto_cache(assunto: str, limite: int) -> dict:
    """Cacheia a consulta por assunto para evitar chamadas repetidas à API."""
    cliente = SubjectsAPIClient()
    return cliente.buscar_por_assunto(assunto=assunto, limite=limite)

@st.cache_data(show_spinner=False)
def _carregar_avaliacoes_assunto(chaves_obras: tuple[str, ...]) -> dict[str, float | None]:
    """Cacheia as avaliações por chave de obra para evitar requisições repetidas."""
    cliente_assuntos = SubjectsAPIClient()
    avaliacoes: dict[str, float | None] = {}
    for chave in chaves_obras:
        avaliacoes[chave] = cliente_assuntos.obter_avaliacao_obra(chave)
    return avaliacoes

def _enriquecer_avaliacoes_livros(livros: list) -> list:
    """Preenche _avaliacao_media nos objetos Livro a partir do cache."""
    chaves = tuple(
        livro.get_chave()
        for livro in livros
        if livro.get_chave() and livro.get_chave() != "Desconhecida"
    )
    if not chaves:
        return livros

    mapa_avaliacoes = _carregar_avaliacoes_assunto(chaves)
    for livro in livros:
        chave = livro.get_chave()
        if chave in mapa_avaliacoes:
            livro._avaliacao_media = mapa_avaliacoes[chave]
    return livros

@st.cache_data(show_spinner=False)
def _carregar_idiomas_assunto(chaves_obras: tuple[str, ...]) -> dict[str, list[str]]:
    """Cacheia os idiomas encontrados nas edições de cada obra pela chave."""
    cliente_assuntos = SubjectsAPIClient()
    idiomas_por_chave: dict[str, list[str]] = {}
    for chave in chaves_obras:
        idiomas_por_chave[chave] = cliente_assuntos.obter_idiomas_obra(chave)
    return idiomas_por_chave

def _enriquecer_idiomas_livros(livros: list) -> list:
    """Preenche _idiomas nos objetos Livro quando estiverem vazios."""
    chaves = tuple(
        livro.get_chave()
        for livro in livros
        if livro.get_chave() and livro.get_chave() != "Desconhecida"
    )
    if not chaves:
        return livros

    mapa_idiomas = _carregar_idiomas_assunto(chaves)
    for livro in livros:
        chave = livro.get_chave()
        if chave in mapa_idiomas and mapa_idiomas[chave]:
            livro._idiomas = mapa_idiomas[chave]
    return livros


def main() -> None:
    st.set_page_config(page_title="Explorador Open Library", layout="wide")

    st.title("Cuida Biblioteca")
    st.write("Visualização prévia  — Pesquisa e análise de livros.")

    # futuras abas principais 
    aba_livros, aba_autores, aba_assuntos = st.tabs(
        ["Livros (Search API)", "Autores (Authors API)", "Assuntos (Subjects API)"]
    )

    with aba_livros:
        col1, col2 = st.columns([3, 1])
        with col1:
            termo = st.text_input(
                "Pesquisar livro ou autor:", 
                 value="Duna",
                 help="Digite o título do livro ou o nome do autor(ex: Harry Potter; J. K. Rowling)",
                 key="input_termo",)
        with col2:
            limite = st.number_input("Limite de resultados:", min_value=5, max_value=40, value=15, step=5)

        try:
            with st.spinner("Buscando na Open Library..."):
                livros = buscar_livros_cache(termo, int(limite))

            idiomas_disponiveis = sorted(
                {
                    idioma
                    for livro in livros
                    for idioma in (livro.get_idiomas() or [])
                    if idioma
                }
            )
            
            f1, f2, f3 = st.columns(3)
            with f1:
              assuntos_frequentes = list(top_assuntos(livros, top=10).keys())  
              opcoes_assunto = ['Todos'] + assuntos_frequentes
              selecao_assunto = st.selectbox("Filtrar por assunto:",
                                         options=opcoes_assunto,
                                          index=0, )
            with f2:
                selecao_idioma = st.selectbox(
                    'Filtrar por idioma:',
                    options= ['Todos'] + idiomas_disponiveis,
                    index=0,
                )
            with f3:
                avaliacao_min,avaliacao_max = st.slider(
                    'Filtrar por avaliação mínima:',
                    min_value=0.0,
                    max_value=5.0,
                    value=(0.0,5.0),
                    step=0.1,
                )
                avaliacao_min=round(avaliacao_min,1)
                avaliacao_max=round(avaliacao_max,1)
                st.caption(f'Faixa selecionada **{avaliacao_min}** a **{avaliacao_max}**.')
            livros_filtrados = livros
            if selecao_assunto != 'Todos':
                livros_filtrados = filtragem_por_assunto(livros_filtrados,selecao_assunto)
            if selecao_idioma != 'Todos':
                livros_filtrados = filtragem_por_idioma(livros_filtrados,selecao_idioma)
            if avaliacao_min > 0.0:
                livros_filtrados = filtragem_por_avaliacao(livros_filtrados,avaliacao_min)
            if avaliacao_max < 5.0:

              filtrados_ate_max = [
                     livro
                     for livro in livros_filtrados
                       if (
                           livro.get_avaliacao_media() is not None
                                and round(float(livro.get_avaliacao_media()), 1) <= avaliacao_max
                         )
                ]
              livros_filtrados = filtrados_ate_max
            # indicadores 
            metricas = resumir_metricas(livros_filtrados)
            m1, m2, m3 = st.columns(3)
            m1.metric("Total de Livros", metricas["total_livros"])
            m2.metric("Média de Páginas", metricas["media_paginas"] or "N/D")
            m3.metric("Avaliação Média", metricas["media_avaliacao"] or "N/D")


            # tabela para visualização
            st.subheader("Resultados Encontrados")
            df_livros = pd.DataFrame(preparar_tabela(livros_filtrados))
            st.dataframe(df_livros, use_container_width=True, hide_index=True)

            gl1 = st.columns(1)[0]
            with gl1:
                paginas_validas = [{"Título": livro.get_titulo(),
                                    "Páginas": livro.get_numero_paginas()}
                                    for livro in livros_filtrados
                                    if livro.get_numero_paginas() is not None and livro.get_numero_paginas() > 0
                                ]

                if paginas_validas:
                 df_paginas = pd.DataFrame(paginas_validas)
                 df_paginas["Faixa de Páginas"] = pd.cut(
                            df_paginas["Páginas"],
                            bins=[0, 150, 300, 500, float("inf")],
                            labels=["Até 150", "151-300", "301-500", "500+"],
                            include_lowest=True,
                            )

                 contagem_faixas = (
                       df_paginas["Faixa de Páginas"]
                       .value_counts(sort=False)
                       .reset_index(name="Quantidade de Livros")
                           )

                 fig_barras_paginas = px.bar(
                     contagem_faixas,
                     x="Faixa de Páginas",
                     y="Quantidade de Livros",
                     title="Quantidade de Livros por Faixa de Páginas",
                     color_discrete_sequence=["#4c78a8"],
                         )
                 st.plotly_chart(fig_barras_paginas, use_container_width=True,key='barras_paginas')
                else:
                  st.caption("Sem dados de número de páginas suficientes para exibir o gráfico.")


            


        except NenhumResultadoException as erro:
            st.warning(erro.get_mensagem())
        except ErroConexaoAPIException as erro:
            st.error(erro.get_mensagem())

    with aba_autores:
        st.subheader("Consulta de autores: Perfil e Produções Bibliográficas")

        modo_busca = st.radio(
            "Modo de consulta:",
            options=["Buscar por Nome", "Buscar por Chave (ID)"],
            horizontal=True,
        )

        col_entrada, col_limite = st.columns([3, 1])
        with col_limite:
            limite_obras = st.number_input(
                "Limite de resultados",
                min_value=5,
                max_value=40,
                step=5,
                value=15,
            )

        try:
            if modo_busca == "Buscar por Nome":
                with col_entrada:
                    nome_busca = st.text_input(
                        "Pesquisar Autor por Nome",
                        value="J. K. Rowling",
                        help="Exemplo: J. K. Rowling, Tolkien, Machado de Assis",
                        key="input_nome_autor",
                    )
                with st.spinner("Buscando autores..."):
                    candidatos = buscar_autores_nome_cache(nome_busca, limite=10)

                opcoes_autores = {
                    f"{cand.get_nome()} ({cand.get_chave()})": cand.get_chave()
                    for cand in candidatos
                }
                selecao = st.selectbox("Selecione o autor:", options=list(opcoes_autores.keys()))
                chave_autor = opcoes_autores[selecao]
            else:
                with col_entrada:
                    chave_autor = st.text_input(
                        "Inserir Chave do Autor",
                        value="OL23919A",
                        help="Exemplo: OL23919A (J. K. Rowling)",
                        key="input_chave_autor",
                    )

            with st.spinner("Buscando perfil na Open Library..."):
                autor = buscar_autor_cache(chave_autor, limite_obras)
                st.markdown(f'**Nome do Autor:** {autor.get_nome()}')
                st.caption(f'**Chave do Autor:** {autor.get_chave()}')

                ma1,ma2,ma3 = st.columns(3)

                ma1.metric("Nascimento:", autor.get_data_nascimento() or "N/D")
                ma2.metric("Falecimento:", autor.get_data_falecimento() or "N/D")
                ma3.metric("Total de Obras:", autor.get_total_obras() or "N/D")

                st.write("**Biografia**")
                st.write(autor.get_biografia() or "Biografia não disponível na Open Library.")

                obras = autor.get_obras()
                if not obras:
                    st.warning("Nenhuma obra encontrada para este autor.")
                else:
                    anos_validos=[
                        obra.get_ano_publicacao()
                        for obra in obras
                        if obra.get_ano_publicacao() is not None
                        ]
                    if obras:
                         primeira = obras[0]
                         st.caption(
                                 f"Debug -> tipo: {type(primeira).__name__} | "
                                 f"ano: {primeira.get_ano_publicacao() if hasattr(primeira, 'get_ano_publicacao') else 'sem método'}"
                                 )
                    if anos_validos:
                      df_anos = pd.DataFrame({"Ano de Publicação": anos_validos})
                      contagem_anos = (
                        df_anos.value_counts("Ano de Publicação")
                        .reset_index(name="Quantidade de Obras")
                        .sort_values("Ano de Publicação")
                        )
                      fig_autor = px.bar(contagem_anos,
                        x="Ano de Publicação",
                        y="Quantidade de Obras",
                        title=f"Distribuição de Obras por Ano de Publicação - {autor.get_nome()}",
                        color_discrete_sequence=["#412A08"],
                        )
                      st.plotly_chart(fig_autor, use_container_width=True,key='obras_ano')
                    paginas_autor = [{
                        "Título": obra.get_titulo(),
                            "Páginas": obra.get_numero_paginas(),}
                        for obra in obras
                        if obra.get_numero_paginas() is not None and obra.get_numero_paginas() > 0
                        ]

                    if paginas_autor:
                        df_paginas_autor = pd.DataFrame(paginas_autor)
                        fig_hist_paginas_autor = px.histogram(
                            df_paginas_autor,
                            x="Páginas",
                            nbins=20,
                            hover_data=["Título"],
                            labels={
                                "Páginas": "Número de Páginas",
                                "count": "Quantidade de Obras",
                                "Título": "Título da Obra",
                            },
                            title=f"Distribuição do Número de Páginas - {autor.get_nome()}",
                            )
                        st.plotly_chart(
                            fig_hist_paginas_autor,
                            use_container_width=True,
                            key="autor_hist_paginas",
                            )
                    else:
                        st.caption(
                            "Sem dados de número de páginas suficientes para o histograma deste autor."
                            )

                    df_obras = pd.DataFrame(preparar_tabela(obras))
                    st.subheader('Obras do Autor')
                    st.dataframe(df_obras, use_container_width=True, hide_index=True)
        except NenhumResultadoException as erro:
            st.warning(erro.get_mensagem())
        except ErroConexaoAPIException as erro:
            st.error(erro.get_mensagem())
    with aba_assuntos:
        st.subheader("Consulta de Assuntos: Obras Relacionadas")
        col_assunto, col_limite_as = st.columns([3,1])
        with col_assunto:
            assunto_input = st.text_input(
                'Digite o assunto para pesquisar:',
                value='fantasy',
                help="Exemplo: fantasy, science fiction",
                key="input_assunto",
            )
        with col_limite_as:
            limite_assunto = st.number_input(
                "Limite de resultados:", 
                min_value=5, 
                max_value=40, 
                value=15, 
                step=5,
                key='input_limite_assunto',)
        try:
            with st.spinner('Buscando obras relacionadas ao assunto na Open Library...'):
                resultado_assunto = buscar_assunto_cache(assunto_input,limite_assunto)
            livros_assunto = resultado_assunto.get('livros',[])
            
            with st.spinner("Carregando idiomas das edições..."):
                livros_assunto = _enriquecer_idiomas_livros(livros_assunto)
            metricas_assunto = resumir_metricas(livros_assunto)
            idiomas_top = contar_idiomas(livros_assunto, top=5)
            idioma_principal = next(iter(idiomas_top.keys())).upper() if idiomas_top else "N/D"

            #card com informações
            ms1,ms2,ms3,ms4 = st.columns(4)
            ms1.metric("Total de Livros", metricas_assunto['total_livros'])
            ms2.metric("Total Estimado na Base",
                f"{resultado_assunto['total_estimado']:,}".replace(",", ".")
                if isinstance(resultado_assunto.get("total_estimado"), int)
                else "N/D",
            )
            ms3.metric('Idioma mais frequente',idioma_principal)
            ms4.metric("Período (Anos)",
                f"{metricas_assunto['ano_mais_antigo']} - {metricas_assunto['ano_mais_recente']}"
                if metricas_assunto["ano_mais_antigo"] and metricas_assunto["ano_mais_recente"]
                else "N/D",
                )
            #criação de intervalo de anos
            anos_com_valor = [
                l.get_ano_publicacao() for l in livros_assunto if l.get_ano_publicacao() is not None
            ]
            livros_exibicao = livros_assunto

            f_esq_as,f_dir_as = st.columns([2,1])
            with f_esq_as:
             if anos_com_valor:
                ano_min,ano_max = min(anos_com_valor),max(anos_com_valor)
                if ano_min<ano_max:
                    st.caption(f'Filtre pelo período de publicação:')
                    ano_selecao = st.slider(
                        'Filtrar por período de publicação:',
                        min_value=ano_min,
                        max_value=ano_max,
                        value=(ano_min,ano_max),
                        step=1,
                    )
                    livros_exibicao = filtragem_por_periodo(livros_assunto,ano_selecao[0],ano_selecao[1])
                else:
                    st.caption(f'Apenas um ano encontrado: {ano_min}.')
             else:
                st.caption('Nenhum ano de publicação numérico disponível para filtragem.')
            with f_dir_as:
                criterio_ordem = st.selectbox(
                    'Ordenar por:',
                    options=['ano','edicoes','titulo'],
                    format_func=lambda x:{'ano':'Ano de Publicação',
                                          'edicoes':'Número de Edições',
                                          'titulo':'Título',
                                          }[x],
                    key='criterio_ordem_assunto',
                )
                livros_exibicao = ordena_livros(
                    livros_exibicao,
                    criterio=criterio_ordem,
                    decrescente=(criterio_ordem != "titulo"),
                )

            with st.spinner('Carregando a avaliação média das obras...'):
                livros_exibicao = _enriquecer_avaliacoes_livros(livros_exibicao)
            gas1,gas2 = st.columns(2)
            with gas1:
                decadas = contar_por_decada(livros_exibicao)
                if decadas:
                    df_decadas = pd.DataFrame({'Década': list(decadas.keys()), 'Número': list(decadas.values())})
                    
                    fig_decadas = px.bar(
                        df_decadas,
                        x="Década",
                        y="Número",
                        title=f"Obras por Década — {resultado_assunto['nome']}",
                        color_discrete_sequence=["#1f77b4"],
                    )
                    st.plotly_chart(fig_decadas, use_container_width=True,key='obras_assunto_decada')
                else:
                    st.caption('Sem dados o suficiente para exibir o gráfico por década.')
            with gas2:
                top_autores_assunto = top_autores(livros_exibicao, top=5)
                if top_autores_assunto:
                    df_top_autores = pd.DataFrame({'Autor': list(top_autores_assunto.keys()),
                                                    'Número de Obras do Assunto': list(top_autores_assunto.values())
                                                })
                    fig_top_autores = px.bar(
                        df_top_autores,
                        x='Autor',
                        y='Número de Obras do Assunto',
                        title = f'Top 5 Autores Com Obras Relacionadas ao Assunto - {resultado_assunto['nome']}',
                        color_discrete_sequence=["#2e8b57"],
                    )
                    st.plotly_chart(fig_top_autores, use_container_width=True,key='top_autores_assunto')
                else:
                    st.caption("Sem dados o suficiente para exibir o gráfico de top autores.")
            idiomas_todos = contar_idiomas(livros_assunto, top=50)  
            if idiomas_todos:
                    itens = list(idiomas_todos.items())
                    principais = dict(itens[:5])
                    resto = sum(qtd for _, qtd in itens[5:])

                    if resto > 0:
                     principais["Outros"] = resto
                    df_idiomas_top6 = pd.DataFrame({'Idioma': list(principais.keys()),
                                               'Quantidade de Livros': list(principais.values())
                                               })
                    fig_idiomas_top = px.pie(
                     df_idiomas_top6,
                     names='Idioma',
                     values='Quantidade de Livros',
                     title='Distribuição dos 5 Idiomas mais frequentes + Outros.',
                     hole= 0.2,
                     )
                    st.plotly_chart(fig_idiomas_top, use_container_width=True,key='idiomas_top_setores')
            st.subheader(f"Livros em '{resultado_assunto['nome']}'")
            if livros_exibicao:
                df_assunto = pd.DataFrame(preparar_tabela(livros_exibicao))
                idiomas_formatados = [
                    ", ".join(cod.upper() for cod in (livro.get_idiomas() or [])) or "N/D"
                    for livro in livros_exibicao
                ]
                if "Páginas" in df_assunto.columns:
                    idx_paginas = list(df_assunto.columns).index("Páginas")
                    df_assunto.drop(columns=["Páginas"], inplace=True)
                    df_assunto.insert(idx_paginas, "Idioma", idiomas_formatados)
                else:
                    df_assunto["Idioma"] = idiomas_formatados
                st.dataframe(df_assunto, use_container_width=True, hide_index=True)
            else:
                st.info("Nenhum livro restante após aplicar o filtro selecionado.")
        except NenhumResultadoException as erro:
            st.warning(erro.get_mensagem())
        except ErroConexaoAPIException as erro:
            st.error(erro.get_mensagem())



            



if __name__ == "__main__":
    main()