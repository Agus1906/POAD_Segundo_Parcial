import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

RUTA_FINAL = Path(__file__).resolve().parent
RUTA_PDF = RUTA_FINAL / 'output/pdf/Guia_Defensa_Final_POAD.pdf'


def generar_guia():
    contenido_guia = json.loads((RUTA_FINAL / 'guia_defensa.json').read_text(encoding='utf-8'))
    RUTA_PDF.parent.mkdir(parents=True, exist_ok=True)
    pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
    pdfmetrics.registerFont(TTFont('ArialBold', 'C:/Windows/Fonts/arialbd.ttf'))
    pdfmetrics.registerFontFamily('Arial', normal='Arial', bold='ArialBold')
    estilo_cuerpo = ParagraphStyle('Cuerpo', fontName='Arial', fontSize=10, leading=15, spaceAfter=11, textColor=colors.HexColor('#292929'))
    estilo_titulo = ParagraphStyle('Titulo', fontName='ArialBold', fontSize=21, leading=27, spaceAfter=20, textColor=colors.HexColor('#573b3e'))
    estilo_subtitulo = ParagraphStyle('Subtitulo', fontName='ArialBold', fontSize=12, leading=17, spaceBefore=8, spaceAfter=9)
    estilo_tabla = ParagraphStyle('Tabla', parent=estilo_cuerpo, fontSize=9, leading=12, spaceAfter=0)
    estilo_codigo = ParagraphStyle('Codigo', fontName='Courier', fontSize=8, leading=12, backColor=colors.HexColor('#f3f2ef'), borderPadding=8, spaceAfter=14)
    elementos_guia = []

    for numero_pagina, pagina_guia in enumerate(contenido_guia['paginas']):
        if numero_pagina:
            elementos_guia.append(PageBreak())
        elementos_guia.append(Paragraph(escape(pagina_guia['titulo']), estilo_titulo))
        for tipo_bloque, contenido_bloque in pagina_guia['bloques']:
            if tipo_bloque == 'tabla':
                filas_guia = [[Paragraph(escape(celda_guia), estilo_tabla) for celda_guia in fila_guia] for fila_guia in contenido_bloque]
                tabla_guia = Table(filas_guia, colWidths=[135, 356], repeatRows=1)
                tabla_guia.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eeece8')),
                    ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#bdb8b0')),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 8),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ]))
                elementos_guia.extend([tabla_guia, Spacer(1, 12)])
            elif tipo_bloque == 'codigo':
                elementos_guia.append(Preformatted(contenido_bloque, estilo_codigo))
            else:
                estilo_bloque = estilo_subtitulo if tipo_bloque == 'subtitulo' else estilo_cuerpo
                elementos_guia.append(Paragraph(contenido_bloque, estilo_bloque))

    def pie_pagina(lienzo_pdf, documento_pdf):
        lienzo_pdf.setFont('Arial', 8)
        lienzo_pdf.setFillColor(colors.HexColor('#68625c'))
        lienzo_pdf.drawString(52, 810, 'POAD · FINAL ORAL · GUÍA DE PREPARACIÓN DEL EQUIPO')
        lienzo_pdf.setStrokeColor(colors.HexColor('#bdb8b0'))
        lienzo_pdf.line(52, 45, 543, 45)
        lienzo_pdf.drawString(52, 31, 'Gómez · Irisarri · Páez · Páscolo | 08/12/2026')
        lienzo_pdf.drawRightString(543, 31, str(documento_pdf.page))

    documento_guia = SimpleDocTemplate(
        str(RUTA_PDF), pagesize=A4, leftMargin=52, rightMargin=52, topMargin=55, bottomMargin=60,
        title=contenido_guia['titulo'], author='Equipo POAD: Gómez, Irisarri, Páez y Páscolo',
    )
    documento_guia.build(elementos_guia, onFirstPage=pie_pagina, onLaterPages=pie_pagina)
    return RUTA_PDF


if __name__ == '__main__':
    print(generar_guia())
