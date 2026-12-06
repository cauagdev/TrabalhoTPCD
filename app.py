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
)
from src.processamento.filtros import(
    filtragem_por_assunto,
    filtragem_por_idioma,
    filtragem_por_avaliacao,
)
@st.cache_data(show_spinner=False)
def buscar_livros_cache(termo: str, limite: int) -> list:
    cliente = SearchAPIClient()
    return cliente.buscar_livros(termo=termo, tipo_busca="geral", limite=limite)

@st.cache_data(show_spinner=False)
def buscar_autor_cache(chave_autor: str, limite_obras: int):
    cliente = AuthorsAPIClient()
    return cliente.buscar_autor_por_chave(chave_autor=chave_autor, limite_obras=limite_obras)

@st.cache_data(show_spinner=False)
def buscar_assunto_cache(assunto: str, limite: int) -> dict:
    """Cacheia a consulta por assunto para evitar chamadas repetidas à API."""
    cliente = SubjectsAPIClient()
    return cliente.buscar_por_assunto(assunto=assunto, limite=limite)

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
            termo = st.text_input("Pesquisar livro ou autor:", value="Duna")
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


        except NenhumResultadoException as erro:
            st.warning(erro.get_mensagem())
        except ErroConexaoAPIException as erro:
            st.error(erro.get_mensagem())

    with aba_autores:
        st.subheader("Consulta de autores: Perfil e Produções Bibliográficas")
        chave_padrao = "OL23919A"
        col_chave,col_limite=st.columns([3,1])
        with col_chave:
            chave_autor = st.text_input(
                'Inserir Chave do Autor',
                value=chave_padrao,
                help= "Exemplo: OL23919A : J. K. Rowling,",
            )
        with col_limite:
            limite_obras = st.number_input(
                'Limite de resultados',
                min_value=5,
                max_value=40,
                step=5,
                value=15,

            )
        try:
            with st.spinner("Buscando perfil na Open Library..."):
                autor = buscar_autor_cache(chave_autor,limite_obras)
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
                      st.plotly_chart(fig_autor, use_container_width=True)

                    df_obras = pd.DataFrame(preparar_tabela(obras))
                    st.subheader('Obras do Autor')
                    st.dataframe(df_obras, use_container_width=True, hide_index=True)
        except NenhumResultadoException as erro:
            st.warning(erro.get_mensagem())
        except ErroConexaoAPIException as erro:
            st.error(erro.get_mensagem())
    with aba_assuntos:
        st.info("ainda esta em produção tbm!!!!!!!!!!!!!")


if __name__ == "__main__":
    main()