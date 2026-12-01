import pandas as pd
import streamlit as st

from src.api import (
    SearchAPIClient,
    ErroConexaoAPIException,
    NenhumResultadoException,
)
from src.processamento.analise import (
    resumir_metricas,
    preparar_tabela,
)

@st.cache_data(show_spinner=False)
def buscar_livros_cache(termo: str, limite: int) -> list:
    cliente = SearchAPIClient()
    return cliente.buscar_livros(termo=termo, tipo_busca="geral", limite=limite)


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

            # indicadores (usando analise.py do seu amigo)
            metricas = resumir_metricas(livros)
            m1, m2, m3 = st.columns(3)
            m1.metric("Total de Livros", metricas["total_livros"])
            m2.metric("Média de Páginas", metricas["media_paginas"] or "N/D")
            m3.metric("Avaliação Média", metricas["media_avaliacao"] or "N/D")

            # tabela par visualização
            st.subheader("Resultados Encontrados")
            df_livros = pd.DataFrame(preparar_tabela(livros))
            st.dataframe(df_livros, use_container_width=True, hide_index=True)


        except NenhumResultadoException as erro:
            st.warning(erro.get_mensagem())
        except ErroConexaoAPIException as erro:
            st.error(erro.get_mensagem())

    with aba_autores:
        st.info("ainda em produção!!!!!!!!!")

    with aba_assuntos:
        st.info("ainda esta em produção tbm!!!!!!!!!!!!!")


if __name__ == "__main__":
    main()