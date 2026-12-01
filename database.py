
    
  
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from models import ResultadoAnalise, VagaEncontrada

BANCO = Path(__file__).resolve().parent / 'data' / 'careercrew.db'
STATUS = ('Não iniciada', 'Enviada', 'Entrevista', 'Aprovada', 'Recusada', 'Desistência')


def conectar(caminho=BANCO):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute('PRAGMA foreign_keys = ON')
    return conexao


def inicializar_banco(caminho=BANCO):
    with closing(conectar(caminho)) as conexao, conexao:
        conexao.executescript('''
            CREATE TABLE IF NOT EXISTS pesquisas (
                id INTEGER PRIMARY KEY,
                cargo TEXT NOT NULL,
                empresa TEXT NOT NULL,
                localizacao TEXT NOT NULL,
                vagas_json TEXT NOT NULL,
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS analises (
                id INTEGER PRIMARY KEY,
                pesquisa_id INTEGER REFERENCES pesquisas(id) ON DELETE SET NULL,
                titulo TEXT NOT NULL,
                link TEXT NOT NULL,
                compatibilidade REAL CHECK (compatibilidade BETWEEN 0 AND 100),
                resultado_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Não iniciada',
                criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        ''')


def salvar_pesquisa(cargo: str, empresa: str, localizacao: str,
                    vagas: list[VagaEncontrada], caminho=BANCO) -> int:
    dados = json.dumps([vaga.model_dump(mode='json') for vaga in vagas],
                       ensure_ascii=False)
    with closing(conectar(caminho)) as conexao, conexao:
        cursor = conexao.execute('''
            INSERT INTO pesquisas (cargo, empresa, localizacao, vagas_json)
            VALUES (?, ?, ?, ?)
        ''', (cargo, empresa, localizacao, dados))
        if cursor.lastrowid is None:
            raise RuntimeError('Não foi possível registrar a pesquisa.')
        return cursor.lastrowid


def listar_pesquisas(caminho=BANCO) -> list[dict]:
    with closing(conectar(caminho)) as conexao:
        linhas = conexao.execute('''
            SELECT * FROM pesquisas ORDER BY id DESC
        ''').fetchall()
    return [dict(linha) for linha in linhas]


def salvar_analise(resultado: ResultadoAnalise, pesquisa_id: int | None = None,
                   caminho=BANCO) -> int:
    with closing(conectar(caminho)) as conexao, conexao:
        cursor = conexao.execute('''
            INSERT INTO analises
                (pesquisa_id, titulo, link, compatibilidade, resultado_json)
            VALUES (?, ?, ?, ?, ?)
        ''', (pesquisa_id, resultado.vaga.titulo, resultado.vaga.link,
              resultado.compatibilidade.percentual, resultado.model_dump_json()))
        if cursor.lastrowid is None:
            raise RuntimeError('Não foi possível registrar a análise.')
        return cursor.lastrowid


def listar_analises(caminho=BANCO) -> list[dict]:
    with closing(conectar(caminho)) as conexao:
        linhas = conexao.execute('''
            SELECT id, pesquisa_id, titulo, link, compatibilidade, status, criado_em
            FROM analises ORDER BY id DESC
        ''').fetchall()
    return [dict(linha) for linha in linhas]


def recuperar_analise(analise_id: int, caminho=BANCO) -> ResultadoAnalise | None:
    with closing(conectar(caminho)) as conexao:
        linha = conexao.execute('''
            SELECT resultado_json FROM analises WHERE id = ?
        ''', (analise_id,)).fetchone()
    if linha is None:
        return None
    return ResultadoAnalise.model_validate_json(linha['resultado_json'])


def atualizar_status(analise_id: int, status: str, caminho=BANCO) -> bool:
    if status not in STATUS:
        raise ValueError('Status de candidatura inválido.')
    with closing(conectar(caminho)) as conexao, conexao:
        cursor = conexao.execute('''
            UPDATE analises SET status = ? WHERE id = ?
        ''', (status, analise_id))
        return cursor.rowcount > 0


def excluir_analise(analise_id: int, caminho=BANCO) -> bool:
    with closing(conectar(caminho)) as conexao, conexao:
        cursor = conexao.execute('DELETE FROM analises WHERE id = ?', (analise_id,))
        return cursor.rowcount > 0


if __name__ == '__main__':
    inicializar_banco()
    print(f'Banco inicializado: {BANCO}')

