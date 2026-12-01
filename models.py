from typing import Literal

from pydantic import BaseModel, Field

import unicodedata


class VagaEncontrada(BaseModel):
    titulo: str
    link: str
    descricao: str = ''
    conteudo: str = ''
    status: str = 'Não verificado'


class Pesquisa(BaseModel):
    indices: list[int] = Field(description='Índices das páginas relevantes, começando em 1')
    observacao: str = ''


class Requisito(BaseModel):
    nome: str
    tipo: Literal['obrigatorio', 'desejavel']
    trecho_fonte: str


class AnaliseVaga(BaseModel):
    resumo: str
    requisitos: list[Requisito]
    responsabilidades: list[str] = Field(default_factory=list)


class Evidencia(BaseModel):
    indice: int = Field(ge=1)
    trecho_curriculo: str = ''
    justificativa: str = ''


class Compatibilidade(BaseModel):
    evidencias: list[Evidencia]


class ItemCompatibilidade(BaseModel):
    requisito: Requisito
    comprovado: bool
    evidencia: str = ''


class Pontuacao(BaseModel):
    percentual: float | None = None
    itens: list[ItemCompatibilidade]


class Adaptacao(BaseModel):
    curriculo: str = Field(min_length=1)
    alteracoes: list[str]


class Consultoria(BaseModel):
    recomendacoes: list[str]
    plano_estudos: list[str]


class Revisao(BaseModel):
    aprovado: bool
    curriculo_final: str
    observacoes: list[str]


class ResultadoAnalise(BaseModel):
    vaga: VagaEncontrada
    analise: AnaliseVaga
    compatibilidade: Pontuacao
    adaptacao: Adaptacao
    consultoria: Consultoria
    revisao: Revisao


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize('NFD', texto)

    texto = ''.join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )

    return ' '.join(texto.casefold().split())


def calcular_compatibilidade(analise: AnaliseVaga, avaliacao: Compatibilidade,
                             curriculo: str, fonte: str) -> Pontuacao:
    texto_original = normalizar(curriculo)
    texto_fonte = normalizar(fonte)
    itens = []
    total = 0
    atendidos = 0
    vistos = set()

    for indice, requisito in enumerate(analise.requisitos, start=1):
        trecho = normalizar(requisito.trecho_fonte)
        nome = normalizar(requisito.nome)
        if not nome or nome in vistos or not trecho or trecho not in texto_fonte:
            continue
        vistos.add(nome)
        peso = 2 if requisito.tipo == 'obrigatorio' else 1
        total += peso
        evidencia = ''
        for item in avaliacao.evidencias:
            citacao = normalizar(item.trecho_curriculo)
            if item.indice == indice and citacao and citacao in texto_original:
                evidencia = item.trecho_curriculo
                break
        if evidencia:
            atendidos += peso
        itens.append(ItemCompatibilidade(requisito=requisito,
                                         comprovado=bool(evidencia), evidencia=evidencia))

    percentual = round(atendidos / total * 100, 1) if total else None
    return Pontuacao(percentual=percentual, itens=itens)
