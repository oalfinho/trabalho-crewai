from io import BytesIO
from pathlib import Path

import pymupdf
from docx import Document


def extrair_curriculo(nome: str, conteudo: bytes) -> str:
    extensao = Path(nome).suffix.lower()

    if extensao not in {'.pdf', '.docx', '.txt'}:
        raise ValueError('Formato não suportado. Use PDF, DOCX ou TXT.')
    if not conteudo or len(conteudo) > 10 * 1024 * 1024:
        raise ValueError('Envie um arquivo não vazio de até 10 MB.')

    if extensao == '.pdf':
        with pymupdf.open(stream=conteudo, filetype='pdf') as documento:
            if documento.needs_pass:
                raise ValueError('O PDF está protegido por senha.')
            texto = '\n'.join(pagina.get_text(sort=True) for pagina in documento)
    elif extensao == '.docx':
        documento = Document(BytesIO(conteudo))
        partes = [paragrafo.text for paragrafo in documento.paragraphs]
        for tabela in documento.tables:
            for linha in tabela.rows:
                partes.append(' | '.join(celula.text for celula in linha.cells))
        texto = '\n'.join(partes)
    else:
        texto = conteudo.decode('utf-8-sig', errors='strict')

    if not texto.strip():
        raise ValueError('Nenhum texto encontrado. PDFs digitalizados exigem OCR.')
    return texto.strip()


def ler_curriculo(caminho: str) -> str:
    arquivo = Path(caminho)
    return extrair_curriculo(arquivo.name, arquivo.read_bytes())


if __name__ == '__main__':
    caminho = input('Caminho do currículo: ').strip().strip('"')
    print(ler_curriculo(caminho))
