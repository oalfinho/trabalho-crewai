from crew import analisar_curriculo
from models import VagaEncontrada

vaga = VagaEncontrada(
    titulo='Estágio em Desenvolvimento de Software',
    link='https://empresa.example/vaga',
    conteudo=(
        'Requisitos obrigatórios: Python e Git. '
        'Requisitos desejáveis: Docker e AWS.'
    )
)

curriculo = '''
Estudante de Engenharia de Inteligência Artificial.

Desenvolvimento de projetos utilizando Python.
Conhecimento em Git.
'''

resultado = analisar_curriculo(vaga, curriculo)

print(resultado.model_dump_json(indent=4))