from src.api.open_library import OpenLibraryClient
from src.api.excecoes import NenhumResultadoException
from src.models.livro import Livro

class SubjectsAPIClient(OpenLibraryClient):
    """Cliente responsável por consultar a Subjects API da Open Library."""

    def buscar_por_assunto(self,assunto:str,limite:int=20)->dict:
        """Consulta obras relacionadas a um assunto e retorna metdados e lista de Livro."""
        # Remove espaços extras nas pontas antes de validar e formatar
        termo_limpo = assunto.strip() if assunto else ''
        if not termo_limpo:
            raise NenhumResultadoException('(assunto vazio)')
        # Converte o texto para o formato esperado na URL (/subjects/{slug}.json)
        slug = self._normalizar_slug(termo_limpo)
        dados = self._fazer_requisicao_get(f'/subjects/{slug}.json', params={'limit':limite})
        # Garante uma lista mesmo se 'works' vier ausente ou None no JSON
        obras_brutas = dados.get('works') or []
        if not obras_brutas:
            raise NenhumResultadoException(termo_limpo)
        # Usa o nome oficial retornado pela API ou o termo digitado
        nome_assunto = dados.get('name') or termo_limpo
        livros = [
            self._converter_work_para_livro(work,nome_assunto)
            for work in obras_brutas
        ]
        return{
            'nome':nome_assunto,
            'slug':slug,
            'total_estimado':dados.get('work_count',0),
            'livros':livros,
        }
    
    def obter_avaliacao_obra(self, chave_obra: str) -> float | None:
            """Busca a avaliação média de uma obra em /works/{chave}/ratings.json."""
            if not chave_obra or chave_obra == "Desconhecida":
                return None
    
            chave_limpa = chave_obra.replace("/works/", "").strip("/")
            if not chave_limpa:
                return None
    
            try:
                dados = self._fazer_requisicao_get(f"/works/{chave_limpa}/ratings.json")
            except Exception:
                return None
    
            if not isinstance(dados, dict):
                return None
    
            resumo = dados.get("summary")
            if not isinstance(resumo, dict):
                return None
    
            media = resumo.get("average")
            if media is None:
                return None
    
            try:
                return round(float(media), 2)
            except (TypeError, ValueError):
                return None
    def obter_idiomas_obra(self, chave_obra: str, limite_edicoes: int = 20) -> list[str]:
        """Busca idiomas catalogados nas edições de uma obra a partir da chave."""
        if not chave_obra or chave_obra == "Desconhecida":
            return []

        chave_limpa = chave_obra.replace("/works/", "").strip("/")
        if not chave_limpa:
            return []

        try:
            dados = self._fazer_requisicao_get(
                f"/works/{chave_limpa}/editions.json",
                params={"limit": limite_edicoes},
            )
        except Exception:
            return []

        if not isinstance(dados, dict):
            return []

        entries = dados.get("entries") or []
        idiomas: list[str] = []

        for edicao in entries:
            if not isinstance(edicao, dict):
                continue
            for lang in edicao.get("languages") or []:
                if isinstance(lang, dict) and lang.get("key"):
                    codigo = str(lang["key"]).replace("/languages/", "").strip()
                    if codigo and codigo not in idiomas:
                        idiomas.append(codigo)

        return idiomas
        
    @staticmethod
    def _normalizar_slug(assunto:str)->str:
        """Normaliza o texto do assunto para o padrão de slug usado na Subjects API."""
        limpo = assunto.strip().lower()
        # Remove prefixo e sufixo
        if limpo.startswith('/subjects/'):
            limpo = limpo.replace('/subjects/','',1)
        if limpo.endswith('.json'):
            limpo = limpo[:-5]
        # Troca hífens por espaços, junta palavras com underline
        return "_".join(limpo.replace("-", " ").split())
    @staticmethod
    def _converter_work_para_livro(work: dict, assunto_padrao: str) -> Livro:
        """Converte um item de 'works' de /subjects/{slug}.json para a classe Livro."""
        chave_bruta = work.get("key", "")
        chave_limpa = chave_bruta.replace("/works/", "") if chave_bruta else "Desconhecida"
        titulo = work.get("title", "Sem título")

        autores_bruto = work.get("authors") or []
        nome_autores = [
            autor.get("name")
            for autor in autores_bruto
            if isinstance(autor, dict) and autor.get("name")
        ]
        chave_autores = [
            autor.get("key").replace("/authors/", "")
            for autor in autores_bruto
            if isinstance(autor, dict) and autor.get("key")
        ]

        idiomas_bruto = work.get("language") or []
        idiomas_limpos = []
        for item in idiomas_bruto:
            if not item:
                continue
            if isinstance(item, dict):
                codigo = str(item.get("key", "")).replace("/languages/", "").strip()
            else:
                codigo = str(item).strip()
            if codigo:
                idiomas_limpos.append(codigo)

        ano = Livro._para_inteiro(work.get("first_publish_year"))
        edicoes = Livro._para_inteiro(work.get("edition_count")) or 0
        assuntos = work.get("subject") or ([assunto_padrao] if assunto_padrao else [])

        return Livro(
            chave=chave_limpa,
            titulo=titulo,
            autores=nome_autores or None,
            chaves_autores=chave_autores or None,
            ano_publicacao=ano,
            idiomas=idiomas_limpos or None,
            assuntos=assuntos,
            quantidade_edicoes=edicoes,
        )

    