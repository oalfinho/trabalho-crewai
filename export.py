from typing import cast
from docx.styles.style import ParagraphStyle

from html import escape
from io import BytesIO
from pathlib import Path

import pymupdf
from docx import Document
from docx.shared import Cm, Pt

from models import Revisao


def obter_texto(revisao: Revisao) -> str:
    if not revisao.aprovado:
        raise ValueError('O currículo precisa ser aprovado pelo revisor.')

    texto = revisao.curriculo_final.strip()
    if not texto:
        raise ValueError('O currículo final está vazio.')

    return texto


def gerar_pdf(revisao: Revisao) -> bytes:
    texto = obter_texto(revisao)
    paragrafos = []

    for linha in texto.splitlines():
        if linha.strip():
            paragrafos.append(f'<p>{escape(linha)}</p>')
        else:
            paragrafos.append('<p>&nbsp;</p>')

    css = '''
        body { font-family: sans-serif; font-size: 11pt; }
        p { margin: 0 0 3pt 0; line-height: 1.2; overflow-wrap: break-word; }
    '''
    historia = pymupdf.Story(html=''.join(paragrafos), user_css=css)
    pagina = pymupdf.paper_rect('a4')
    area = pagina + (42, 42, -42, -42)
    arquivo = BytesIO()
    escritor = pymupdf.DocumentWriter(arquivo)

    def definir_pagina(numero, preenchido):
        return pagina, area, None

    try:
        historia.write(escritor, definir_pagina)
    finally:
        escritor.close()

    return arquivo.getvalue()


def gerar_docx(revisao: Revisao) -> bytes:
    texto = obter_texto(revisao)
    documento = Document()
    secao = documento.sections[0]
    secao.page_width = Cm(21)
    secao.page_height = Cm(29.7)
    secao.top_margin = Cm(1.5)
    secao.bottom_margin = Cm(1.5)
    secao.left_margin = Cm(1.5)
    secao.right_margin = Cm(1.5)

    estilo = cast(ParagraphStyle, documento.styles['Normal'])
    estilo.font.name = 'Arial'
    estilo.font.size = Pt(11)
    estilo.paragraph_format.space_after = Pt(3)
    estilo.paragraph_format.line_spacing = 1.2

    for linha in texto.splitlines():
        documento.add_paragraph(linha)

    arquivo = BytesIO()
    documento.save(arquivo)
    return arquivo.getvalue()


def exportar_curriculo(revisao: Revisao, caminho: str | Path) -> Path:
    destino = Path(caminho)
    extensao = destino.suffix.lower()

    if extensao == '.pdf':
        dados = gerar_pdf(revisao)
    elif extensao == '.docx':
        dados = gerar_docx(revisao)
    else:
        raise ValueError('Utilize a extensão .pdf ou .docx.')

    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)
    return destino

