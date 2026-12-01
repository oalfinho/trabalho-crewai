
    
  
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
from docx import Document

from export import gerar_pdf, gerar_docx, exportar_curriculo
from models import Revisao


def testar():
    texto = (
        'CANDIDATO FICTÍCIO\n\n'
        'FORMAÇÃO\nEstudante de Inteligência Artificial.\n\n'
        'COMPETÊNCIAS\nPython, Git e análise de dados.\n'
        'Projeto de pesquisa & desenvolvimento <API>.'
    )
    revisao = Revisao(aprovado=True, curriculo_final=texto, observacoes=[])

    dados_pdf = gerar_pdf(revisao)
    with pymupdf.open(stream=dados_pdf, filetype='pdf') as documento:
        conteudo = ''.join(pagina.get_text(flags=pymupdf.TEXTFLAGS_TEXT & ~pymupdf.TEXT_PRESERVE_LIGATURES) for pagina in documento)
        assert 'Inteligência Artificial' in conteudo
        assert 'pesquisa & desenvolvimento <API>' in conteudo
    print('Geração de PDF e preservação de texto: OK')

    dados_docx = gerar_docx(revisao)
    documento = Document(BytesIO(dados_docx))
    assert '\n'.join(p.text for p in documento.paragraphs) == texto
    print('Geração de Word e preservação de texto: OK')

    longo = Revisao(aprovado=True,
                    curriculo_final='\n'.join(f'Projeto acadêmico {i}' for i in range(200)),
                    observacoes=[])
    with pymupdf.open(stream=gerar_pdf(longo), filetype='pdf') as documento:
        assert len(documento) > 1
        assert 'Projeto acadêmico 199' in documento[-1].get_text()
    print('Paginação automática: OK')

    with TemporaryDirectory() as pasta:
        destino = Path(pasta) / 'exports'
        for extensao in ('.pdf', '.docx'):
            arquivo = exportar_curriculo(revisao, destino / ('curriculo' + extensao))
            assert arquivo.is_file() and arquivo.stat().st_size > 0
        print('Salvamento dos arquivos: OK')

        try:
            exportar_curriculo(revisao, destino / 'curriculo.txt')
        except ValueError:
            pass
        else:
            raise AssertionError('Extensão inválida foi aceita.')
        print('Validação de extensão: OK')

    for invalida in (
        Revisao(aprovado=False, curriculo_final=texto, observacoes=[]),
        Revisao(aprovado=True, curriculo_final='   ', observacoes=[]),
    ):
        for gerar in (gerar_pdf, gerar_docx):
            try:
                gerar(invalida)
            except ValueError:
                pass
            else:
                raise AssertionError('Currículo inválido foi exportado.')
    print('Bloqueio de currículos não aprovados ou vazios: OK')
    print('Todos os testes de exportação passaram.')


if __name__ == '__main__':
    testar()

