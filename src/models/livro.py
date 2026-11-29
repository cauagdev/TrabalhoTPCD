from src.models.entidade import EntidadeOpenLibrary

class Livro(EntidadeOpenLibrary):
    """Representa um livro retornado pela Search API, herdando de EntidadeOpenLibrary."""

    def __init__(
        self,
        chave: str,
        titulo: str,
        autores: list = None,
        chaves_autores: list = None,
        ano_publicacao: int = None,
        numero_paginas: int = None,
        idiomas: list = None,
        assuntos: list = None,
        avaliacao_media: float = None,
        quantidade_edicoes: int = 0,
    ):
        # chama o construtor da superclasse 
        super().__init__(chave, titulo)
        self._autores = autores if autores is not None else ["Autor desconhecido"]
        self._chaves_autores = chaves_autores if chaves_autores is not None else []
        self._ano_publicacao = ano_publicacao
        self._numero_paginas = numero_paginas
        self._idiomas = idiomas if idiomas is not None else []
        self._assuntos = assuntos if assuntos is not None else []
        self._avaliacao_media = avaliacao_media
        self._quantidade_edicoes = quantidade_edicoes

    # getters 
    def get_titulo(self) -> str:
        return self.get_nome()

    def get_autores(self) -> list:
        return self._autores

    def get_autor_principal(self) -> str:
        return self._autores[0] if self._autores else "Autor desconhecido"

    def get_chave_autor_principal(self):
        return self._chaves_autores[0] if self._chaves_autores else None

    def get_ano_publicacao(self):
        return self._ano_publicacao

    def get_numero_paginas(self):
        return self._numero_paginas

    def get_idiomas(self) -> list:
        return self._idiomas

    def get_assuntos(self) -> list:
        return self._assuntos

    def get_avaliacao_media(self):
        return self._avaliacao_media

    def get_quantidade_edicoes(self) -> int:
        return self._quantidade_edicoes

    def to_dict(self) -> dict:
        """Converte o objeto para dicionário (facilitando o uso com o pandas)"""
        return {
            "Chave": self.get_chave(),
            "Título": self.get_titulo(),
            "Autor Principal": self.get_autor_principal(),
            "Ano": self._ano_publicacao,
            "Páginas": self._numero_paginas,
            "Edições": self._quantidade_edicoes,
            "Avaliação": round(self._avaliacao_media, 2) if self._avaliacao_media else None,
        }

    @classmethod
    def from_api_dict(cls, dados: dict) -> "Livro":
        """Constrói um objeto Livro limpo a partir do JSON bruto da Search API."""
        chave_bruta = dados.get("key", "")
        chave_limpa = chave_bruta.replace("/works/", "") if chave_bruta else "DESCONHECIDA"
        titulo = dados.get("title") or "Título desconhecido"

        return cls(
            chave=chave_limpa,
            titulo=titulo,
            autores=dados.get("author_name"),
            chaves_autores=dados.get("author_key"),
            ano_publicacao=cls._para_inteiro(dados.get("first_publish_year")),
            numero_paginas=cls._para_inteiro(dados.get("number_of_pages_median")),
            idiomas=dados.get("language"),
            assuntos=dados.get("subject"),
            avaliacao_media=cls._para_float(dados.get("ratings_average")),
            quantidade_edicoes=cls._para_inteiro(dados.get("edition_count")) or 0,
        )

    @staticmethod
    def _para_inteiro(valor):
        try:
            return int(valor) if valor is not None else None
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _para_float(valor):
        try:
            return float(valor) if valor is not None else None
        except (ValueError, TypeError):
            return None