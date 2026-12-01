from crewai import TaskOutput
from tasks import validar_resposta
from models import AnaliseVaga

validador = validar_resposta(AnaliseVaga)

saida_valida = TaskOutput(
    description='Teste de resposta válida',
    agent='Analista',
    raw='{"resumo": "Teste", "requisitos": [], "responsabilidades": []}'
)

saida_invalida = TaskOutput(
    description='Teste de resposta inválida',
    agent='Analista',
    raw='Resposta fora do formato JSON.'
)

print('Resposta válida:', validador(saida_valida))
print('Resposta inválida:', validador(saida_invalida))