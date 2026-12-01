
    
  
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from database import (
    inicializar_banco, salvar_pesquisa, listar_pesquisas,
    salvar_analise, listar_analises, recuperar_analise,
    atualizar_status, excluir_analise,
)
from models import ResultadoAnalise


def testar():
    resultado = ResultadoAnalise.model_validate({
        'vaga': {'titulo': 'Estágio em Python', 'link': 'https://empresa.example/vaga'},
        'analise': {'resumo': 'Vaga fictícia', 'requisitos': []},
        'compatibilidade': {'percentual': None, 'itens': []},
        'adaptacao': {'curriculo': 'Estudante de tecnologia.', 'alteracoes': []},
        'consultoria': {'recomendacoes': [], 'plano_estudos': []},
        'revisao': {'aprovado': True, 'curriculo_final': 'Estudante de tecnologia.',
                    'observacoes': []},
    })

    with TemporaryDirectory() as pasta:
        banco = Path(pasta) / 'teste.db'
        inicializar_banco(banco)
        inicializar_banco(banco)
        assert banco.exists()
        print('Criação do banco: OK')

        pesquisa_id = salvar_pesquisa('Estágio', '', 'São Paulo', [resultado.vaga], banco)
        pesquisas = listar_pesquisas(banco)
        assert pesquisas[0]['id'] == pesquisa_id
        assert json.loads(pesquisas[0]['vagas_json'])[0]['titulo'] == resultado.vaga.titulo
        print('Histórico de pesquisas: OK')

        analise_id = salvar_analise(resultado, pesquisa_id, banco)
        analises = listar_analises(banco)
        assert analises[0]['pesquisa_id'] == pesquisa_id
        assert analises[0]['status'] == 'Não iniciada'
        assert analises[0]['compatibilidade'] is None
        assert recuperar_analise(analise_id, banco) == resultado
        print('Armazenamento e recuperação da análise: OK')

        assert atualizar_status(analise_id, 'Enviada', banco)
        assert listar_analises(banco)[0]['status'] == 'Enviada'
        try:
            atualizar_status(analise_id, 'Inválido', banco)
        except ValueError:
            pass
        else:
            raise AssertionError('Status inválido foi aceito.')
        print('Atualização e validação do status: OK')

        try:
            salvar_analise(resultado, pesquisa_id + 100, banco)
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError('Pesquisa inexistente foi aceita.')
        print('Integridade entre tabelas: OK')

        assert excluir_analise(analise_id, banco)
        assert recuperar_analise(analise_id, banco) is None
        assert listar_analises(banco) == []
        assert len(listar_pesquisas(banco)) == 1
        print('Exclusão da análise: OK')

    print('Todos os testes do banco passaram.')


if __name__ == '__main__':
    testar()

