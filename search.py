from urllib.parse import urlsplit, parse_qs

from config import obter_chave


def pagina_de_listagem(titulo: str, link: str) -> bool:
    endereco = urlsplit(link)
    dominio = (endereco.hostname or '').lower()
    caminho = endereco.path.lower().rstrip('/')
    parametros = parse_qs(endereco.query)
    titulo = titulo.casefold().strip()

    if caminho == '':
        return True

    if dominio == 'indeed.com' or dominio.endswith('.indeed.com'):
        if caminho.startswith('/q-'):
            return True

        if caminho == '/jobs' and not parametros.get('jk'):
            return True

    if dominio == 'linkedin.com' or dominio.endswith('.linkedin.com'):
        if caminho == '/jobs':
            return True

        if caminho.startswith('/jobs/') and not caminho.startswith('/jobs/view/'):
            return True

    if dominio == 'vagas.com.br' or dominio.endswith('.vagas.com.br'):
        if caminho.startswith('/vagas-de-') or caminho == '/vagas':
            return True

    if dominio in ('glassdoor.com', 'glassdoor.com.br') or dominio.endswith(('.glassdoor.com', '.glassdoor.com.br')):
        if '-srch_' in caminho:
            return True

        if caminho in ('/job/jobs.htm', '/vaga/jobs.htm'):
            if not parametros.get('jobListingId'):
                return True

    if dominio == 'catho.com.br' or dominio.endswith('.catho.com.br'):
        if caminho == '/vagas':
            return True

        if caminho.startswith('/vagas/'):
            if not caminho.split('/')[-1].isdigit():
                return True

    if dominio == 'bebee.com' or dominio.endswith('.bebee.com'):
        if '/jobs/role/' in caminho or '/jobs/location/' in caminho:
            return True

        if caminho in ('/br/jobs', '/jobs'):
            return True

        if '/companies/' in caminho and caminho.endswith('/jobs'):
            return True

    if dominio == 'infojobs.com.br' or dominio.endswith('.infojobs.com.br'):
        if caminho.startswith('/vagas-de-'):
            return True

        if caminho in ('/vagas', '/empregos'):
            return True

    return titulo.startswith((
        'vagas de ',
        'vagas:',
        'jobs in ',
        'job openings in '
    ))

def buscar_vagas(
    cargo: str,
    empresa: str = '',
    localizacao: str = '',
    modalidade: str = '',
    limite: int = 5,
    *,
    cliente=None,
) -> list[dict]:

    if not cargo.strip():
        raise ValueError('Informe o cargo desejado.')

    if not 1 <= limite <= 10:
        raise ValueError('Informe um limite entre 1 e 10.')

    termos = [
        cargo,
        empresa,
        localizacao,
        modalidade,
        'vaga de emprego oportunidade candidatura'
    ]

    consulta = ' '.join(
        termo.strip()
        for termo in termos
        if termo.strip()
    )

    if cliente is None:
        from tavily import TavilyClient

        cliente = TavilyClient(
            api_key=obter_chave('TAVILY_API_KEY')
        )

    resposta = cliente.search(
        query=consulta,
        search_depth='basic',
        max_results=min(limite * 2, 10),
        include_raw_content='text',
    )

    resultados = []
    links = set()

    for item in resposta.get('results', []):
        link = item.get('url') or ''
        titulo = item.get('title') or ''
        endereco = urlsplit(link)

        if endereco.scheme not in {'http', 'https'} or not endereco.hostname:
            continue

        if pagina_de_listagem(titulo, link):
            continue

        chave = endereco._replace(fragment='').geturl()

        if chave in links:
            continue

        links.add(chave)

        resultados.append({
            'titulo': titulo,
            'link': link,
            'descricao': item.get('content') or '',
            'conteudo': item.get('raw_content') or item.get('content') or '',
            'status': 'Não verificado',
        })

        if len(resultados) >= limite:
            break

    return resultados


if __name__ == '__main__':
    cargo = input('Cargo: ')
    empresa = input('Empresa (opcional): ')
    local = input('Localização (opcional): ')
    modalidade = input('Modalidade (opcional): ')

    for vaga in buscar_vagas(cargo, empresa, local, modalidade):
        print(f"\n{vaga['titulo']}\n{vaga['link']}")
        print(vaga['descricao'])
        print(f"Status: {vaga['status']}")