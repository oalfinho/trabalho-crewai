from crew import pesquisar_oportunidades, analisar_curriculo
from resume import ler_curriculo
from database import (
    inicializar_banco,
    salvar_pesquisa,
    salvar_analise
)
from export import exportar_curriculo


inicializar_banco()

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

pesquisa_id = salvar_pesquisa(
    cargo,
    empresa,
    localizacao,
    vagas
)

print(f'Pesquisa registrada no banco: {pesquisa_id}')

if not vagas:
    print('Nenhuma vaga encontrada.')
    exit()

for indice, vaga in enumerate(vagas, start=1):
    print(f'\n{indice}. {vaga.titulo}')
    print(vaga.link)

try:
    escolha = int(input('\nSelecione uma vaga: '))
except ValueError:
    print('Informe um número válido.')
    exit()

if not 1 <= escolha <= len(vagas):
    print('Opção inválida.')
    exit()

vaga = vagas[escolha - 1]

print('\nAnalisando currículo...')

resultado = analisar_curriculo(vaga, curriculo)

analise_id = salvar_analise(resultado, pesquisa_id)

print(f'Análise registrada no banco: {analise_id}')
print(f'Compatibilidade: {resultado.compatibilidade.percentual}%')

if resultado.revisao.aprovado:
    pdf = exportar_curriculo(
        resultado.revisao,
        f'exports/curriculo_{analise_id}.pdf'
    )

    docx = exportar_curriculo(
        resultado.revisao,
        f'exports/curriculo_{analise_id}.docx'
    )

    print('\nCurrículos exportados com sucesso.')
    print(f'PDF: {pdf}')
    print(f'Word: {docx}')

else:
    print('Currículo não aprovado pelo revisor.')

print('\nExecução finalizada.')