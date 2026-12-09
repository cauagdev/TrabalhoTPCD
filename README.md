# TrabalhoTPCD
# Cuida Biblioteca

Aplicação em Python com Streamlit para pesquisar e analisar livros, autores e assuntos usando as APIs pedidas  da Open Library (Search API, Authors API e Subjects API).

Projeto desenvolvido para o Trabalho Prático Final (AP3) de Técnicas de Programação para Ciência de Dados (UFC).

## O que o sistema faz

- **Livros (Search API)**: busca por título ou autor, filtros (assunto, idioma e avaliação), métricas, tabela e gráfico por faixa de páginas.
- **Autores (Authors API)**: busca por nome ou chave (ID), perfil do autor, tabela de obras e gráficos de publicações por ano e distribuição de páginas.
- **Assuntos (Subjects API)**: busca por assunto, filtro por período, ordenação, tabela e gráficos de obras por década, top autores e idiomas.

## Estrutura das pastas

Pasta principal (TrabalhoTPCD):

- **app.py** — Interface em Streamlit
- **requirements.txt** — Bibliotecas necessárias
- **LEIAME.md** — Instruções de execução
- **src/** — Pasta com o código do projeto e os testes
  - **api/** — Conexão com as 3 APIs e exceções
  - **models/** — Classes EntidadeOpenLibrary, Livro e Autor
  - **processamento/** — Filtros (filtros.py) e análises (analise.py)
  - **testes/** — Testes automatizados com pytest

## Como executar

## Como executar

1. **Crie o ambiente virtual** na pasta do projeto:
```
python -m venv .venv
```

2. **Ative o ambiente virtual:**
- Windows (PowerShell):
```
.\.venv\Scripts\Activate.ps1
```
- Linux / macOS:
```
source .venv/bin/activate
```

3. **Instale as dependências:**
```
python -m pip install -r requirements.txt
```

4. **Execute a aplicação:**
```
python -m streamlit run app.py
```

## Como rodar os testes

Com a `.venv` ativada e conexão com a internet, execute:
```
python -m pytest -v
```

## Equipe

- RAIMUNDO HELDER NONATO SILVA FILHO
- PEDRO HIGGINS
- CAUA GOMES DE SOUSA CARDOSO