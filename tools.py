import json

from crewai.tools import BaseTool
from pydantic import BaseModel, Field, PrivateAttr

from models import VagaEncontrada
from search import buscar_vagas


class EntradaPesquisa(BaseModel):
    confirmar: bool = Field(
        description='Informe True para confirmar a pesquisa.'
    )
   


class FerramentaPesquisa(BaseTool):
    name: str = 'buscar_vagas_reais'
    description: str = 'Pesquisa as vagas conforme os critérios definidos pelo usuário.'
    args_schema: type[BaseModel] = EntradaPesquisa

    cargo: str
    empresa: str
    localizacao: str
    _resultados: list[VagaEncontrada] | None = PrivateAttr(default=None)

    @property
    def resultados(self) -> list[VagaEncontrada] | None:
        return self._resultados

    def _run(self, confirmar: bool) -> str:
        if not confirmar:
            return 'Infome confirmar=True para confirmar a pesquisa.'
        
        if self._resultados is None:
            vagas = buscar_vagas(self.cargo, self.empresa, self.localizacao)
            self._resultados = [VagaEncontrada.model_validate(vaga) for vaga in vagas]

        dados = []
        for indice, vaga in enumerate(self._resultados, start=1):
            dados.append({
                'indice': indice,
                'titulo': vaga.titulo,
                'link': vaga.link,
                'descricao': vaga.descricao[:1500],
                'conteudo': vaga.conteudo[:4000],
            })
        return json.dumps(dados, ensure_ascii=False)
