from crew import pesquisar_oportunidades

vagas = pesquisar_oportunidades(
    cargo='Estágio em Engenharia de Dados',
    empresa='',
    localizacao='São Paulo'
)

print(f'Vagas encontradas: {len(vagas)}')

for indice, vaga in enumerate(vagas, start=1):
    print(f'\nVaga {indice}')
    print(vaga.titulo)
    print(vaga.link)
    print(vaga.status)
    
# Pesquisa mais abrangentes para o teste de compatibilidade e adaptação de currículos.