from crewai import Agent

from config import criar_llm
from tools import FerramentaPesquisa


def criar_agente(papel, objetivo, contexto, modelo=None, ferramentas=None):
    return Agent(
        role=papel,
        goal=objetivo,
        backstory=contexto,
        llm=criar_llm(modelo),
        tools=ferramentas or [],
        allow_delegation=False,
        max_iter=4,
        verbose=False,
    )


def criar_pesquisador(ferramenta: FerramentaPesquisa, modelo=None):
    return criar_agente(
        'Pesquisador de vagas',
        'Encontrar páginas de oportunidades compatíveis com os critérios informados.',
        'Especialista em pesquisa de empregos. Prioriza fontes oficiais e não inventa vagas.',
        modelo,
        [ferramenta],
    )


def criar_agentes_analise(modelos=None):
    modelos = modelos or {}
    perfis = {
        'analista': (
            'Analista de vagas',
            'Extrair requisitos e responsabilidades presentes na publicação.',
            'Especialista em recrutamento que fundamenta cada requisito na fonte.',
        ),
        'compatibilidade': (
            'Analista de compatibilidade',
            'Relacionar requisitos a evidências explícitas no currículo original.',
            'Avalia competências sem presumir conhecimentos ou experiências.',
        ),
        'especialista': (
            'Especialista em currículos',
            'Adaptar o currículo sem modificar os fatos do candidato.',
            'Redator profissional que valoriza competências comprovadas e clareza.',
        ),
        'consultor': (
            'Consultor de carreira',
            'Sugerir conhecimentos a desenvolver e um plano de estudos.',
            'Orienta o desenvolvimento profissional sem tratar lacunas como experiências reais.',
        ),
        'revisor': (
            'Revisor de currículos',
            'Revisar a adaptação e rejeitar informações não sustentadas pelo original.',
            'Auditor de conteúdo que verifica fidelidade, clareza e consistência.',
        ),
    }
    return {
        nome: criar_agente(*perfil, modelo=modelos.get(nome))
        for nome, perfil in perfis.items()
    }
