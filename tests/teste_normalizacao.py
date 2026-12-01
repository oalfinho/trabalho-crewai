from models import normalizar

testes = [
    ('Vivência', 'Vivencia'),
    ('PROGRAMAÇÃO', 'programacao'),
    ('Inteligência Artificial', 'inteligencia artificial'),
    ('Análise   de dados', 'analise de dados'),
    ('Python', 'Java'),
    ('Docker', 'AWS')
]

for original, comparacao in testes:
    resultado = normalizar(original) == normalizar(comparacao)

    print(f'{original} == {comparacao}: {resultado}')
