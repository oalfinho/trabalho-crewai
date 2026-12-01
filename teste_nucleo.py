from crew import pesquisar_oportunidades, analisar_curriculo
from resume import ler_curriculo

cargo = input('Cargo: ')
empresa = input('Empresa (opcional): ')
localizacao = input('Localização: ')
caminho = input('Caminho do currículo: ').strip('"')

curriculo = ler_curriculo(caminho)

print('\nPesquisando oportunidades...')

vagas = pesquisar_oportunidades(
    cargo,
    empresa,
    localizacao
)

if not vagas:
    print('Nenhuma vaga encontrada.')
    exit()

for indice, vaga in enumerate(vagas, start=1):
    print(f'\n{indice}. {vaga.titulo}')
    print(vaga.link)

escolha = int(input('\nSelecione uma vaga: '))

if not 1 <= escolha <= len(vagas):
    print('Opção inválida.')
    exit()

vaga = vagas[escolha - 1]

print('\nAnalisando currículo...')

resultado = analisar_curriculo(vaga, curriculo)

print(resultado.model_dump_json(indent=4))