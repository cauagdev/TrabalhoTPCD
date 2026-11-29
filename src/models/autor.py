from src.models.entidade import EntidadeOpenLibrary

class Autor(EntidadeOpenLibrary):
    """Representa um autor retornado pela Authors API, herdando de EntidadeOpenLibrary."""

    def __init__(
        self,
        chave: str,
        nome: str,
        data_nascimento: str = None,
        data_falecimento: str = None,
        biografia: str = None,
        obras: list = None,
    ):
        super().__init__(chave, nome)
        self._data_nascimento = data_nascimento or "Não informada"
        self._data_falecimento = data_falecimento or "Vivo / Não informada"
        self._biografia = biografia or "Biografia não disponível na Open Library."
        self._obras = obras if obras is not None else []

    # getters 
    def get_data_nascimento(self) -> str:
        return self._data_nascimento

    def get_data_falecimento(self) -> str:
        return self._data_falecimento

    def get_biografia(self) -> str:
        return self._biografia

    def get_obras(self) -> list:
        return self._obras

    def get_total_obras(self) -> int:
        return len(self._obras)

    def adicionar_obra(self, livro) -> None:
        """Adiciona um objeto Livro a produção bibliográfica do autor."""
        self._obras.append(livro)

    def to_dict(self) -> dict:
        """Converte os dados principais do autor para dicionário."""
        return {
            "Chave": self.get_chave(),
            "Nome": self.get_nome(),
            "Nascimento": self._data_nascimento,
            "Falecimento": self._data_falecimento,
            "Obras totais": self.get_total_obras(),
        }

    @classmethod
    def from_api_dict(cls, dados: dict, obras: list = None) -> "Autor":
        """Constroi um objeto Autor limpo a partir do JSON bruto da Authors API."""
        chave_bruta = dados.get("key", "")
        chave_limpa = chave_bruta.replace("/authors/", "") if chave_bruta else "Desconhecida"
        nome = dados.get("name") or "Nome desconhecido"

        # A open library manda "bio" às vezes como str e às vezes como dict {'value': '...'}
        bio_bruta = dados.get("bio")
        if isinstance(bio_bruta, dict):
            bio_limpa = bio_bruta.get("value")
        elif isinstance(bio_bruta, str):
            bio_limpa = bio_bruta
        else:
            bio_limpa = None

        return cls(
            chave=chave_limpa,
            nome=nome,
            data_nascimento=dados.get("birth_date"),
            data_falecimento=dados.get("death_date"),
            biografia=bio_limpa,
            obras=obras,
        )