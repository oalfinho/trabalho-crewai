from collections import Counter
from statistics import mean

import streamlit as st

from database import STATUS


def formatar_percentual(valor):
    if valor is None:
        return 'Não calculada'
    return f'{valor:.1f}%'.replace('.', ',')


def mostrar_dashboard(analises, pesquisas):
    notas = [a['compatibilidade'] for a in analises
             if a['compatibilidade'] is not None]
    contagem = Counter(a['status'] for a in analises)
    em_andamento = contagem['Enviada'] + contagem['Entrevista']

    st.markdown('### Visão geral')
    colunas = st.columns(4)
    indicadores = [
        ('Pesquisas', len(pesquisas)),
        ('Vagas analisadas', len(analises)),
        ('Compatibilidade média', formatar_percentual(mean(notas)) if notas else '—'),
        ('Em andamento', em_andamento),
    ]
    for coluna, (rotulo, valor) in zip(colunas, indicadores):
        with coluna:
            with st.container(border=True):
                st.metric(rotulo, valor)

    esquerda, direita = st.columns([1, 1.2])
    with esquerda:
        with st.container(border=True):
            st.markdown('#### Etapas das candidaturas')
            if analises:
                for status in STATUS:
                    a, b = st.columns([4, 1])
                    a.write(status)
                    b.write(str(contagem[status]))
                    st.progress(contagem[status] / len(analises))
            else:
                st.info('Nenhuma candidatura registrada ainda.')
    with direita:
        with st.container(border=True):
            st.markdown('#### Melhores compatibilidades')
            melhores = sorted(
                (a for a in analises if a['compatibilidade'] is not None),
                key=lambda a: a['compatibilidade'], reverse=True
            )[:5]
            if melhores:
                for analise in melhores:
                    st.text(analise['titulo'])
                    st.caption(formatar_percentual(analise['compatibilidade']))
                    st.progress(analise['compatibilidade'] / 100)
            else:
                st.info('Analise uma oportunidade para acompanhar seus resultados.')

    st.markdown('### Atividade recente')
    if analises:
        st.dataframe([
            {'Oportunidade': a['titulo'],
             'Compatibilidade': formatar_percentual(a['compatibilidade']),
             'Candidatura': a['status'], 'Registro (UTC)': a['criado_em']}
            for a in analises[:8]
        ], hide_index=True, use_container_width=True)
    else:
        st.caption('As análises realizadas aparecerão aqui.')
