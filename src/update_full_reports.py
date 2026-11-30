"""Script para sincronizar e compilar RELATORIO_TECNICO_A3.docx e RELATORIO_TECNICO_A3.pdf com todas as figuras científicas."""
import os
import re
from xml.sax.saxutils import escape as xml_escape
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
MD_PATH = os.path.join(DOCS_DIR, "RELATORIO_TECNICO_A3.md")
DOCX_PATH = os.path.join(DOCS_DIR, "RELATORIO_TECNICO_A3.docx")
PDF_PATH = os.path.join(DOCS_DIR, "RELATORIO_TECNICO_A3.pdf")

FIG_MAP = {
    "Figura 1": "grafico_benchmark_modelos.png",
    "Figura 2": "grafico_latencia_modelos.png",
    "Figura 3": "grafico_pca_espaco_vetorial.png",
    "Figura 4": "grafico_feature_importance_tfidf.png",
    "Figura 5": "grafico_calibracao_threshold.png",
    "Figura 6": "grafico_curva_precision_recall.png",
    "Figura 7": "grafico_matriz_confusao.png",
    "Figura 8": "grafico_impacto_operacional_helpdesk.png",
    "Figura 9": "grafico_radar_tradeoffs.png",
    "Figura 10": "grafico_benchmark_estresse.png",
    "Figura 11": "grafico_cross_validation_kfold.png",
    "Figura 12": "grafico_estudo_ablacao.png",
    "Figura 13": "grafico_curva_aprendizado.png",
    "Figura 14": "grafico_comparativo_recursos_roi.png",
    "Figura 15": "grafico_significancia_estatistica_mcnemar.png",
    "Figura 16": "grafico_curva_calibracao_ece.png",
    "Figura 17": "grafico_robustez_adversarial_ruido.png",
    "Figura 18": "grafico_benchmark_bm25_vs_tfidf.png",
    "Figura 19": "grafico_impacto_data_augmentation.png",
    "Figura 20": "grafico_bootstrap_intervalos_confianca.png",
    "Figura 21": "grafico_risco_cobertura.png"
}


def _normalize_bullet_prefix(line: str) -> str:
    if line.startswith("* "):
        return "• " + line[2:].strip()
    return line


def _add_formatted_runs_docx(paragraph, text: str, font_size: Pt, base_color: RGBColor):
    """Converte **negrito**, *itálico/negrito* e `codigo` em runs nativos do Word."""
    tokens = re.split(r"(\*\*.*?\*\*|\*[^*\n]+?\*|`[^`\n]+?`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = paragraph.add_run(tok[2:-2])
            r.font.bold = True
            r.font.size = font_size
            r.font.color.rgb = base_color
        elif tok.startswith("*") and tok.endswith("*"):
            r = paragraph.add_run(tok[1:-1])
            r.font.bold = True
            r.font.size = font_size
            r.font.color.rgb = base_color
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(font_size.pt - 1)
            r.font.color.rgb = RGBColor(30, 64, 175)
        else:
            r = paragraph.add_run(tok)
            r.font.size = font_size
            r.font.color.rgb = base_color


def _md_to_reportlab_html(text: str) -> str:
    """Escapa caracteres XML e converte **negrito**, *ênfase* e `codigo` para ReportLab."""
    escaped = xml_escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"\*([^*\n]+?)\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"`([^`\n]+?)`", r"<font name='Courier' color='#1e40af'>\1</font>", escaped)
    return escaped


def generate_docx():
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md_text = f.read()

    doc = docx.Document()
    for section in doc.sections:
        section.top_margin = Inches(0.98)
        section.bottom_margin = Inches(0.98)
        section.left_margin = Inches(0.98)
        section.right_margin = Inches(0.98)

    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Arial"

    for raw in md_text.split("\n"):
        line = _normalize_bullet_prefix(raw.strip())
        if not line:
            continue

        if line.startswith("# "):
            p = doc.add_paragraph()
            run = p.add_run(line[2:].strip())
            run.font.size = Pt(14)
            run.font.bold = True
            run.font.color.rgb = RGBColor(30, 64, 175)
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
        elif line.startswith("## "):
            p = doc.add_paragraph()
            run = p.add_run(line[3:].strip())
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = RGBColor(15, 23, 42)
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
        elif line.startswith("Figura "):
            p = doc.add_paragraph()
            run = p.add_run(line)
            run.font.size = Pt(9.5)
            run.font.italic = True
            run.font.color.rgb = RGBColor(71, 85, 105)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(4)

            matched_img = next((img for k, img in FIG_MAP.items() if line.startswith(k + " ")), None)
            if matched_img:
                img_path = os.path.join(RESULTS_DIR, matched_img)
                if os.path.exists(img_path):
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    w = Inches(4.2) if "radar" in matched_img else Inches(5.9)
                    p_img.add_run().add_picture(img_path, width=w)
                    p_img.paragraph_format.space_after = Pt(8)
        else:
            p = doc.add_paragraph()
            _add_formatted_runs_docx(p, line, Pt(11), RGBColor(30, 41, 59))
            if line.startswith("• "):
                p.paragraph_format.left_indent = Inches(0.22)
            p.paragraph_format.line_spacing = 1.35
            p.paragraph_format.space_after = Pt(4)

    doc.save(DOCX_PATH)
    print(f"[OK] Gerado {DOCX_PATH} com {len(FIG_MAP)} figuras incorporadas!")


def generate_pdf():
    doc_pdf = SimpleDocTemplate(
        PDF_PATH,
        pagesize=A4,
        rightMargin=56,
        leftMargin=56,
        topMargin=56,
        bottomMargin=56
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'],
        fontSize=13, leading=17, textColor=colors.HexColor('#0f172a'),
        alignment=1, fontName='Helvetica-Bold', spaceAfter=10
    )
    inst_style = ParagraphStyle(
        'InstTitle', parent=styles['Normal'],
        fontSize=9.5, leading=13, textColor=colors.HexColor('#475569'),
        alignment=1, fontName='Helvetica-Bold', spaceAfter=4
    )
    meta_style = ParagraphStyle(
        'DocMeta', parent=styles['Normal'],
        fontSize=9.5, leading=13.5, textColor=colors.HexColor('#1e293b'),
        alignment=0, spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        'BulletItem', parent=styles['Normal'],
        fontSize=10.0, leading=14.5, leftIndent=14,
        textColor=colors.HexColor('#1e293b'), alignment=4, spaceAfter=4
    )
    h1_style = ParagraphStyle(
        'SectionH1', parent=styles['Heading2'],
        fontSize=12.0, leading=16.0, textColor=colors.HexColor('#1e40af'),
        fontName='Helvetica-Bold', spaceBefore=12, spaceAfter=5
    )
    h2_style = ParagraphStyle(
        'SectionH2', parent=styles['Heading3'],
        fontSize=10.5, leading=14.5, textColor=colors.HexColor('#0f172a'),
        fontName='Helvetica-Bold', spaceBefore=9, spaceAfter=4
    )
    body_style = ParagraphStyle(
        'Body', parent=styles['Normal'],
        fontSize=10.0, leading=14.5, textColor=colors.HexColor('#1e293b'),
        alignment=4, spaceAfter=5
    )
    caption_style = ParagraphStyle(
        'Caption', parent=styles['Normal'],
        fontSize=8.5, leading=11.5, textColor=colors.HexColor('#475569'),
        alignment=1, fontName='Helvetica-Oblique', spaceAfter=4
    )

    with open(MD_PATH, "r", encoding="utf-8") as f:
        md_text = f.read()

    story = []
    first_p = True

    for raw in md_text.split("\n"):
        line = _normalize_bullet_prefix(raw.strip())
        if not line:
            continue

        if first_p and line.startswith("CURSO"):
            story.append(Paragraph(_md_to_reportlab_html(line), inst_style))
            first_p = False
        elif line.startswith("DISCIPLINA DE INTELIG"):
            story.append(Paragraph(_md_to_reportlab_html(line), inst_style))
            story.append(Spacer(1, 6))
        elif line.startswith("# TECHASSIST:"):
            story.append(Paragraph(_md_to_reportlab_html(line[2:]), title_style))
            story.append(Spacer(1, 6))
        elif line.startswith("# "):
            story.append(Paragraph(_md_to_reportlab_html(line[2:]), h1_style))
        elif line.startswith("## "):
            story.append(Paragraph(_md_to_reportlab_html(line[3:]), h2_style))
        elif line.startswith("Figura "):
            story.append(Paragraph(_md_to_reportlab_html(line), caption_style))
            matched_img = next((img for k, img in FIG_MAP.items() if line.startswith(k + " ")), None)
            if matched_img:
                img_path = os.path.join(RESULTS_DIR, matched_img)
                if os.path.exists(img_path):
                    iw, ih = ImageReader(img_path).getSize()
                    max_w = 290 if "radar" in matched_img else 470
                    w = min(max_w, 470)
                    h = w * ih / iw
                    if h > 310:
                        h = 310
                        w = h * iw / ih
                    img = Image(img_path, width=w, height=h)
                    img.hAlign = 'CENTER'
                    story.append(img)
                    story.append(Spacer(1, 8))
        elif line.startswith(("Equipe:", "Autores:", "Repositório", "Pasta no Google Drive", "Vídeo Demonstrativo:", "Data de ")):
            story.append(Paragraph(_md_to_reportlab_html(line), meta_style))
        elif line.startswith("• ") or re.match(r"^\d+\.\s", line):
            story.append(Paragraph(_md_to_reportlab_html(line), bullet_style))
        else:
            story.append(Paragraph(_md_to_reportlab_html(line), body_style))

    doc_pdf.build(story)
    print(f"[OK] Gerado {PDF_PATH} com {len(FIG_MAP)} figuras em alta resolução!")


if __name__ == "__main__":
    generate_docx()
    generate_pdf()
