import requests
from src.api.excecoes import ErroConexaoAPIException


class OpenLibraryClient:
    """Superclasse base para os clientes das APIs da Open Library."""
    BASE_URL = "https://openlibrary.org"

    def __init__(self, timeout: int = 10):
        self._timeout = timeout
        self._headers = {
            "User-Agent": "TrabalhoTPCD-UFC/1.0 (projeto academico ciencia de dados)"
        }

    def _fazer_requisicao_get(self, endpoint: str, params: dict = None) -> dict:
        """ Executa uma requisição GET e retorna o JSON convertido em dicionário."""
        url = f"{self.BASE_URL}{endpoint}"

        try:
            resposta = requests.get(
                url,
                params=params,
                headers=self._headers,
                timeout=self._timeout,
            )
            resposta.raise_for_status()
            return resposta.json()

        except requests.exceptions.Timeout:
            raise ErroConexaoAPIException(url, "Tempo limite de conexão esgotado.")
        except requests.exceptions.HTTPError as erro:
            status = erro.response.status_code if erro.response is not None else "desconhecido"
            raise ErroConexaoAPIException(url, f"Erro HTTP {status}.")
        except requests.exceptions.RequestException:
            raise ErroConexaoAPIException(url, "Erro de rede ao tentar acessar o servidor.")
        except ValueError:
            raise ErroConexaoAPIException(url, "A resposta da API não é um JSON válido.")