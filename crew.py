import json
import re

from crewai import Crew, Process

from agents import criar_agentes_analise, criar_pesquisador
from models import (
    Pesquisa,
    ResultadoAnalise,
    VagaEncontrada,
    calcular_compatibilidade,
    AnaliseVaga,
    Compatibilidade,
    Adaptacao,
    Consultoria,
    Revisao
)
from tasks import criar_tarefas, tarefa_pesquisa
from tools import FerramentaPesquisa


def obter_saida(tarefa, modelo):
    if tarefa.output is None:
        raise RuntimeError('A tarefa não retornou uma resposta.')

    if tarefa.output.pydantic is not None:
        return modelo.model_validate(
            tarefa.output.pydantic.model_dump()
        )

    return modelo.model_validate_json(tarefa.output.raw)


def pesquisar_oportunidades(cargo: str, empresa: str, localizacao: str,
                            modelo=None) -> list[VagaEncontrada]:

    if not all(campo.strip() for campo in (cargo, localizacao)):
        raise ValueError('Informe cargo e localização.')

    ferramenta = FerramentaPesquisa(
        cargo=cargo,
        empresa=empresa,
        localizacao=localizacao
    )

    pesquisador = criar_pesquisador(ferramenta, modelo)
    tarefa = tarefa_pesquisa(pesquisador)

    equipe = Crew(
        agents=[pesquisador],
        tasks=[tarefa],
        process=Process.sequential,
        verbose=False,
        memory=False,
        cache=False
    )

    equipe.kickoff(inputs={
        'cargo': cargo,
        'empresa': empresa or 'Qualquer empresa',
        'localizacao': localizacao
    })

    if ferramenta.resultados is None:
        raise RuntimeError(
            'O agente não conseguiu consultar a ferramenta de pesquisa.'
        )

    if tarefa.output is None:
        raise RuntimeError('O pesquisador não retornou uma resposta.')

    resposta = tarefa.output.raw.strip()

    if resposta.upper() == 'NENHUM':
        return []

    if not re.fullmatch(r'\d+(?:\s*,\s*\d+)*', resposta):
        raise ValueError(f'Resposta inválida do pesquisador: {resposta}')

    pesquisa = Pesquisa(
        indices=[
            int(numero.strip())
            for numero in resposta.split(',')
        ]
    )

    vagas = ferramenta.resultados
    indices = dict.fromkeys(pesquisa.indices)

    return [
        vagas[i - 1]
        for i in indices
        if 1 <= i <= len(vagas)
    ]


def analisar_curriculo(vaga: VagaEncontrada, curriculo: str,
                       modelos=None) -> ResultadoAnalise:

    if not curriculo.strip():
        raise ValueError('Informe um currículo com conteúdo.')

    fonte = vaga.conteudo or vaga.descricao

    if not fonte.strip():
        raise ValueError('A vaga não possui descrição disponível para análise.')

    if len(curriculo) > 20000:
        raise ValueError('O currículo excede o limite de 20 mil caracteres.')

    fonte = fonte[:18000]

    dados_vaga = json.dumps(
        {
            'titulo': vaga.titulo,
            'link': vaga.link,
            'conteudo': fonte
        },
        ensure_ascii=False
    )

    agentes = criar_agentes_analise(modelos)
    tarefas = criar_tarefas(agentes)

    equipe = Crew(
        agents=list(agentes.values()),
        tasks=tarefas,
        process=Process.sequential,
        verbose=False,
        memory=False,
        cache=False
    )

    formatos = [
        AnaliseVaga,
        Compatibilidade,
        Adaptacao,
        Consultoria,
        Revisao
    ]

    entradas = {
        'vaga': dados_vaga,
        'curriculo': curriculo
    }

    for formato in formatos:
        entradas[f'esquema_{formato.__name__}'] = json.dumps(
            formato.model_json_schema(),
            ensure_ascii=False
        )

    equipe.kickoff(inputs=entradas)

    analise, avaliacao, adaptacao, consultoria, revisao = [
        obter_saida(tarefa, formato)
        for tarefa, formato in zip(tarefas, formatos)
    ]

    pontuacao = calcular_compatibilidade(
        analise,
        avaliacao,
        curriculo,
        fonte
    )

    if not revisao.curriculo_final.strip():
        revisao.aprovado = False

    return ResultadoAnalise(
        vaga=vaga,
        analise=analise,
        compatibilidade=pontuacao,
        adaptacao=adaptacao,
        consultoria=consultoria,
        revisao=revisao
    )