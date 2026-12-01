import json
import os
from urllib.parse import urlsplit

import streamlit as st

st.set_page_config(
    page_title='CareerCrew AI', page_icon=':material/work_outline:',
    layout='wide', initial_sidebar_state='expanded'
)

from database import (
    STATUS, inicializar_banco, listar_pesquisas, listar_analises,
    salvar_pesquisa, salvar_analise, recuperar_analise, atualizar_status,
    excluir_analise
)
from dashboard import mostrar_dashboard, formatar_percentual
from export import gerar_pdf, gerar_docx
from models import VagaEncontrada
from resume import extrair_curriculo
from config import obter_chave


PAGINAS = ('Visão geral', 'Buscar vagas', 'Minhas análises', 'Histórico', 'Configurações')
AGENTES = {
    'pesquisador': 'Pesquisador', 'analista': 'Analista de vagas',
    'compatibilidade': 'Compatibilidade', 'especialista': 'Especialista em currículos',
    'consultor': 'Consultor de carreira', 'revisor': 'Revisor'
}


def iniciar_sessao():
    padrao = os.getenv('LLM_MODEL') or 'groq/openai/gpt-oss-120b'
    valores = {
        'pagina': PAGINAS[0], 'vagas': [], 'pesquisa_id': None,
        'criterios': None, 'curriculo_texto': '', 'curriculo_nome': '',
        'analise_id': None, 'modelos': {chave: padrao for chave in AGENTES},
        'documentos': None, 'resultado_pendente': None, 'versao_upload': 0
    }
    for chave, valor in valores.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor


def navegar(pagina):
    st.session_state.pagina = pagina


def link_valido(url):
    try:
        partes = urlsplit(url)
        return partes.scheme in ('https', 'http') and bool(partes.hostname)
    except ValueError:
        return False


def abrir_link(url, rotulo='Abrir anúncio'):
    if link_valido(url):
        st.link_button(rotulo, url)


def cabecalho(rotulo, titulo, descricao):
    st.caption(rotulo.upper())
    st.title(titulo)
    st.write(descricao)


def mostrar_inicio():
    st.markdown('''
        <div class="cc-hero">
            <div class="cc-kicker">CARREIRA / INTELIGÊNCIA ARTIFICIAL</div>
            <div class="cc-title">Sua próxima oportunidade<br>começa aqui.</div>
            <p>Encontre vagas, descubra sua compatibilidade e adapte seu currículo
            com uma equipe de seis agentes especializados.</p>
        </div>
    ''', unsafe_allow_html=True)
    st.button('Buscar oportunidades', type='primary', on_click=navegar,
              args=('Buscar vagas',))
    mostrar_dashboard(listar_analises(), listar_pesquisas())


def mostrar_busca():
    cabecalho('01 / Oportunidades', 'Encontre sua próxima vaga',
              'Defina seus critérios e deixe o agente pesquisador consultar a internet.')
    with st.form('form_pesquisa'):
        cargo = st.text_input('Cargo desejado', placeholder='Ex.: Estágio em Engenharia de Dados')
        c1, c2 = st.columns(2)
        empresa = c1.text_input('Empresa (opcional)', placeholder='Qualquer empresa')
        localizacao = c2.text_input('Localização', placeholder='Ex.: São Paulo')
        buscar = st.form_submit_button('Pesquisar oportunidades', type='primary',
                                        use_container_width=True,
                                        disabled=st.session_state.resultado_pendente is not None)
    if buscar:
        if not cargo.strip() or not localizacao.strip():
            st.warning('Preencha cargo e localização.')
        else:
            try:
                from crew import pesquisar_oportunidades
                with st.spinner('Agente pesquisador consultando e filtrando oportunidades...'):
                    vagas = pesquisar_oportunidades(cargo.strip(), empresa.strip(),
                                                     localizacao.strip(),
                                                     modelo=st.session_state.modelos['pesquisador'])
                    pesquisa_id = salvar_pesquisa(cargo.strip(), empresa.strip(),
                                                  localizacao.strip(), vagas)
                st.session_state.vagas = vagas
                st.session_state.pesquisa_id = pesquisa_id
                st.session_state.criterios = (cargo.strip(), empresa.strip(), localizacao.strip())
            except Exception:
                st.error('Não foi possível concluir a pesquisa. Confira as chaves, a conexão e os limites das APIs.')

    if st.session_state.criterios is None:
        st.info('Os resultados da pesquisa serão exibidos aqui.')
        return

    cargo, empresa, local = st.session_state.criterios
    vagas = st.session_state.vagas
    st.markdown(f'### {len(vagas)} oportunidades encontradas')
    st.text(f'{cargo} • {empresa or "Qualquer empresa"} • {local}')
    st.caption('A disponibilidade das vagas não foi verificada. Consulte o anúncio original.')
    if not vagas:
        st.info('Nenhuma oportunidade selecionada. Experimente outros critérios.')
        return

    for i, vaga in enumerate(vagas):
        with st.container(border=True):
            st.text(f'{i + 1:02d}  |  {vaga.status}')
            st.text(vaga.titulo)
            st.text((vaga.descricao or vaga.conteudo)[:400])
            abrir_link(vaga.link)
            with st.expander('Ver descrição capturada'):
                st.text(vaga.conteudo or vaga.descricao or 'Sem descrição disponível.')

    st.markdown('### Preparar análise')
    indice = st.selectbox('Selecione uma oportunidade', range(len(vagas)),
                          format_func=lambda i: vagas[i].titulo,
                          key=f'vaga_{st.session_state.pesquisa_id}')
    with st.container(border=True):
        arquivo = st.file_uploader('Importe seu currículo (até 10 MB)',
                                    type=['pdf', 'docx', 'txt'],
                                    key=f"arquivo_curriculo_{st.session_state.versao_upload}")
        if arquivo is not None:
            try:
                texto = extrair_curriculo(arquivo.name, arquivo.getvalue())
                st.session_state.curriculo_texto = texto
                st.session_state.curriculo_nome = arquivo.name
            except Exception:
                st.session_state.curriculo_texto = ''
                st.session_state.curriculo_nome = ''
                st.error('Não foi possível extrair o currículo. Confira o formato, tamanho e conteúdo.')
        if st.session_state.curriculo_texto:
            st.success('Currículo carregado: ' + st.session_state.curriculo_nome)
            if st.button('Remover currículo da sessão', key='remover_cv'):
                st.session_state.curriculo_texto = ''
                st.session_state.curriculo_nome = ''
                st.session_state.versao_upload += 1
                st.session_state.pop(f'consentimento_{st.session_state.pesquisa_id}', None)
                st.rerun()
            if st.session_state.curriculo_texto:
                with st.expander('Conferir texto extraído'):
                    st.text(st.session_state.curriculo_texto)
        aceite = st.checkbox('Autorizo enviar o texto do currículo à Groq e armazenar a análise no banco local.',
                             key=f'consentimento_{st.session_state.pesquisa_id}')
        analisar = st.button('Analisar currículo com CrewAI', type='primary',
                             disabled=not (aceite and st.session_state.curriculo_texto)
                             or st.session_state.resultado_pendente is not None,
                             use_container_width=True)
    if analisar:
        try:
            from crew import analisar_curriculo
            with st.spinner('Os cinco agentes de análise estão trabalhando...'):
                resultado = analisar_curriculo(vagas[indice], st.session_state.curriculo_texto,
                                               modelos=st.session_state.modelos)
            st.session_state.resultado_pendente = (resultado, st.session_state.pesquisa_id)
        except Exception:
            st.error('A análise não foi concluída. Confira a conexão, os limites da Groq e o arquivo enviado.')
    tentar_salvar = False
    if st.session_state.resultado_pendente is not None and not analisar:
        st.warning('Há uma análise concluída aguardando registro no banco.')
        tentar_salvar = st.button('Tentar salvar novamente', key='salvar_pendente')
        if st.button('Descartar análise não salva', key='descartar_pendente'):
            st.session_state.resultado_pendente = None
            st.rerun()
    if st.session_state.resultado_pendente is not None and (analisar or tentar_salvar):
        resultado, pesquisa_id = st.session_state.resultado_pendente
        try:
            st.session_state.analise_id = salvar_analise(resultado, pesquisa_id)
            st.session_state.resultado_pendente = None
            st.session_state.documentos = None
            st.session_state.pop('seletor_analise', None)
            st.session_state.pagina_destino = 'Minhas análises'
            st.rerun()
        except Exception:
            st.error('A análise terminou, mas não foi possível salvá-la. Corrija o banco e clique para tentar salvar novamente.')


def mostrar_resultado(resultado, analise_id):
    st.text(resultado.vaga.titulo)
    abrir_link(resultado.vaga.link)
    st.caption('Disponibilidade da vaga não verificada. A pontuação é uma estimativa baseada no currículo e na interpretação dos agentes.')
    itens = resultado.compatibilidade.itens
    atendidos = sum(item.comprovado for item in itens)
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.metric('Compatibilidade', formatar_percentual(resultado.compatibilidade.percentual))
            if resultado.compatibilidade.percentual is not None:
                st.progress(resultado.compatibilidade.percentual / 100)
    with c2:
        with st.container(border=True):
            st.metric('Requisitos com evidência', f'{atendidos}/{len(itens)}')
    with c3:
        with st.container(border=True):
            st.metric('Revisão', 'Aprovada' if resultado.revisao.aprovado else 'Reprovada')
    analise, curriculo, plano = st.tabs(['Análise da vaga', 'Currículo revisado', 'Plano de estudos'])
    with analise:
        st.markdown('#### Resumo da oportunidade')
        st.text(resultado.analise.resumo)
        st.markdown('#### Requisitos e evidências')
        if itens:
            for item in itens:
                with st.container(border=True):
                    st.text(item.requisito.nome)
                    st.caption(('Obrigatório' if item.requisito.tipo == 'obrigatorio' else 'Desejável')
                               + (' • Evidência encontrada' if item.comprovado else ' • Sem evidência'))
                    if item.evidencia:
                        st.text(item.evidencia)
                    with st.expander('Trecho da publicação'):
                        st.text(item.requisito.trecho_fonte)
        else:
            st.info('Não há requisitos com fonte validada.')
        st.markdown('#### Responsabilidades')
        for responsabilidade in resultado.analise.responsabilidades:
            st.text('• ' + responsabilidade)
    with curriculo:
        if resultado.revisao.aprovado:
            st.success('Aprovado pelo agente revisor. Confira o conteúdo antes de enviar a uma empresa.')
        else:
            st.warning('O agente revisor não aprovou o currículo. Exportação bloqueada.')
        st.text(resultado.revisao.curriculo_final)
        with st.expander('Alterações e observações do revisor'):
            for texto in resultado.adaptacao.alteracoes + resultado.revisao.observacoes:
                st.text('• ' + texto)
        if resultado.revisao.aprovado and resultado.revisao.curriculo_final.strip():
            if st.button('Preparar downloads', key=f'preparar_{analise_id}'):
                try:
                    st.session_state.documentos = (analise_id, gerar_pdf(resultado.revisao),
                                                   gerar_docx(resultado.revisao))
                except Exception:
                    st.error('Não foi possível gerar os documentos.')
            documentos = st.session_state.documentos
            if documentos is not None and documentos[0] == analise_id:
                pdf, word = st.columns(2)
                pdf.download_button('Baixar PDF', documentos[1], f'curriculo_{analise_id}.pdf',
                                    'application/pdf', use_container_width=True)
                word.download_button('Baixar Word', documentos[2], f'curriculo_{analise_id}.docx',
                                     'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                                     use_container_width=True)
    with plano:
        st.markdown('#### Recomendações prioritárias')
        for i, texto in enumerate(resultado.consultoria.recomendacoes, 1):
            st.text(f'{i}. {texto}')
        st.markdown('#### Plano de estudos')
        for i, texto in enumerate(resultado.consultoria.plano_estudos, 1):
            with st.container(border=True):
                st.caption(f'ETAPA {i:02d}')
                st.text(texto)


def mostrar_analises():
    cabecalho('02 / Inteligência de carreira', 'Minhas análises',
              'Consulte a compatibilidade, o currículo revisado e seu plano de desenvolvimento.')
    registros = listar_analises()
    if not registros:
        st.info('Nenhuma análise registrada. Comece pela pesquisa de vagas.')
        return
    por_id = {a['id']: a for a in registros}
    ids = list(por_id)
    atual = st.session_state.analise_id
    if atual not in ids:
        atual = ids[0]
    selecionado = st.selectbox('Análise registrada', ids, index=ids.index(atual),
                               format_func=lambda i: f"#{i} — {por_id[i]['titulo']}",
                               key='seletor_analise')
    st.session_state.analise_id = selecionado
    resultado = recuperar_analise(selecionado)
    if resultado is None:
        st.warning('Análise não encontrada.')
        return
    mostrar_resultado(resultado, selecionado)
    st.divider()
    st.markdown('#### Acompanhar candidatura')
    atual_status = por_id[selecionado]['status']
    with st.form(f'status_{selecionado}'):
        status = st.selectbox('Status', STATUS, index=STATUS.index(atual_status))
        if st.form_submit_button('Salvar status'):
            if atualizar_status(selecionado, status):
                st.success('Status atualizado.')
    with st.expander('Excluir análise'):
        confirmar = st.checkbox('Confirmo a exclusão permanente desta análise.', key=f'excluir_{selecionado}')
        if st.button('Excluir do histórico', disabled=not confirmar, key=f'apagar_{selecionado}'):
            excluir_analise(selecionado)
            st.session_state.analise_id = None
            st.session_state.documentos = None
            st.rerun()


def mostrar_historico():
    cabecalho('03 / Organização', 'Histórico', 'Retome pesquisas e acompanhe suas candidaturas salvas.')
    aba_analises, aba_pesquisas = st.tabs(['Candidaturas', 'Pesquisas anteriores'])
    with aba_analises:
        registros = listar_analises()
        filtro = st.selectbox('Filtrar por status', ['Todos', *STATUS])
        ordem = st.radio('Ordenar por', ['Mais recentes', 'Maior compatibilidade'], horizontal=True)
        if filtro != 'Todos':
            registros = [a for a in registros if a['status'] == filtro]
        if ordem == 'Maior compatibilidade':
            registros.sort(key=lambda a: (a['compatibilidade'] is not None,
                                          a['compatibilidade'] or 0), reverse=True)
        if not registros:
            st.info('Nenhuma análise para este filtro.')
        for registro in registros:
            with st.container(border=True):
                st.text(registro['titulo'])
                st.caption(f"{registro['status']} • {formatar_percentual(registro['compatibilidade'])} • {registro['criado_em']} UTC")
                if st.button('Abrir análise', key=f"historico_{registro['id']}"):
                    st.session_state.analise_id = registro['id']
                    st.session_state.pop('seletor_analise', None)
                    st.session_state.pagina_destino = 'Minhas análises'
                    st.rerun()
    with aba_pesquisas:
        pesquisas = listar_pesquisas()
        if not pesquisas:
            st.info('Nenhuma pesquisa registrada.')
        for pesquisa in pesquisas:
            vagas = [VagaEncontrada.model_validate(v) for v in json.loads(pesquisa['vagas_json'])]
            with st.container(border=True):
                st.text(pesquisa['cargo'])
                st.caption(f"{pesquisa['empresa'] or 'Qualquer empresa'} • {pesquisa['localizacao']} • {len(vagas)} resultados • {pesquisa['criado_em']} UTC")
                if st.button('Retomar pesquisa', key=f"pesquisa_{pesquisa['id']}",
                             disabled=st.session_state.resultado_pendente is not None):
                    st.session_state.vagas = vagas
                    st.session_state.pesquisa_id = pesquisa['id']
                    st.session_state.criterios = (pesquisa['cargo'], pesquisa['empresa'], pesquisa['localizacao'])
                    st.session_state.pagina_destino = 'Buscar vagas'
                    st.rerun()


def mostrar_configuracoes():
    cabecalho('04 / Preferências', 'Configurações', 'Escolha os modelos Groq utilizados por cada agente.')
    with st.container(border=True):
        st.markdown('#### Conexões')
        for nome, chave in [('Groq', 'GROQ_API_KEY'), ('Tavily', 'TAVILY_API_KEY')]:
            try:
                obter_chave(chave)
                st.success(f'{nome}: chave configurada (conexão não testada nesta tela).')
            except ValueError:
                st.warning(f'{nome}: configure a chave no arquivo .env.')
    with st.form('modelos'):
        st.markdown('#### Modelos por agente')
        modelos = {chave: st.text_input(rotulo, st.session_state.modelos[chave])
                   for chave, rotulo in AGENTES.items()}
        if st.form_submit_button('Salvar modelos', type='primary'):
            if all(valor.strip().startswith('groq/') and len(valor.strip()) > 5 for valor in modelos.values()):
                st.session_state.modelos = {chave: valor.strip() for chave, valor in modelos.items()}
                st.success('Modelos atualizados nesta sessão.')
            else:
                st.warning('Utilize identificadores de modelos no formato groq/nome-do-modelo.')
    st.caption('A disponibilidade e a compatibilidade dos modelos dependem da Groq. As chaves permanecem no arquivo .env.')
    st.info('Esta versão é local e de usuário único. O SQLite contém dados dos currículos sem criptografia; não publique a pasta data nem exponha a aplicação na internet.')


CSS = '''
<style>
.cc-hero {background: linear-gradient(120deg,#102a43 0%,#164e63 60%,#11665f 100%);
          border-radius: 18px; padding: 38px 42px; margin-bottom: 20px; color:#fff;}
.cc-kicker {font-size: .72rem; letter-spacing: .16em; font-weight: 700; color:#9ce8db;}
.cc-title {font-size: clamp(1.75rem,4vw,2.8rem); font-weight: 800; line-height:1.15; margin:16px 0;}
.cc-hero p {font-size:1rem; max-width:660px; color:#dceef5; margin-bottom:0;}
.cc-brand {font-size:1.55rem; font-weight:800; letter-spacing:-.04em;}
.cc-sub {font-size:.8rem; opacity:.78; margin-bottom:20px;}
</style>
'''


def main():
    iniciar_sessao()
    try:
        inicializar_banco()
    except Exception:
        st.error('Não foi possível abrir o banco de dados local.')
        st.stop()
    st.markdown(CSS, unsafe_allow_html=True)
    if 'pagina_destino' in st.session_state:
        st.session_state.pagina = st.session_state.pop('pagina_destino')
    with st.sidebar:
        st.markdown('<div class="cc-brand">CareerCrew AI</div><div class="cc-sub">Seu copiloto de carreira</div>',
                    unsafe_allow_html=True)
        st.caption('ESPAÇO DE TRABALHO')
        pagina = st.radio('Navegação', PAGINAS, key='pagina', label_visibility='collapsed')
        st.divider()
        st.caption('6 agentes • CrewAI + Groq + Tavily')
        st.caption('Ambiente local • SQLite')
    if pagina == PAGINAS[0]:
        mostrar_inicio()
    elif pagina == PAGINAS[1]:
        mostrar_busca()
    elif pagina == PAGINAS[2]:
        mostrar_analises()
    elif pagina == PAGINAS[3]:
        mostrar_historico()
    else:
        mostrar_configuracoes()


if __name__ == '__main__':
    main()
