from urllib.parse import urlsplit

from config import obter_chave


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

    termos = [cargo, empresa, localizacao, modalidade, 'vagas careers jobs']
    consulta = ' '.join(termo.strip() for termo in termos if termo.strip())

    if cliente is None:
        from tavily import TavilyClient

        cliente = TavilyClient(api_key=obter_chave('TAVILY_API_KEY'))

    resposta = cliente.search(
        query=consulta,
        search_depth='basic',
        max_results=limite,
        include_raw_content='text',
    )

    resultados = []
    links = set()
    for item in resposta.get('results', []):
        link = item.get('url') or ''
        endereco = urlsplit(link)
        if endereco.scheme not in {'http', 'https'} or not endereco.hostname:
            continue
        chave = endereco._replace(fragment='').geturl()
        if chave in links:
            continue
        links.add(chave)
        resultados.append({
            'titulo': item.get('title') or '',
            'link': link,
            'descricao': item.get('content') or '',
            'conteudo': item.get('raw_content') or item.get('content') or '',
            'status': 'Não verificado',
        })
    return resultados


if __name__ == '__main__':
    cargo = input('Cargo: ')
    empresa = input('Empresa (opcional): ')
    local = input('Localização (opcional): ')
    modalidade = input('Modalidade (opcional): ')

    for vaga in buscar_vagas(cargo, empresa, local, modalidade):
        print(f"\n{vaga['titulo']}\n{vaga['link']}\n{vaga['descricao']}")
        print(f"Status: {vaga['status']}")
