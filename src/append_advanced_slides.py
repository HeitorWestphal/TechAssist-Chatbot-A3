"""Atualiza os slides 18 a 21 da apresentação oficial PPTX de forma idempotente."""
import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PPTX_PATH = os.path.join(BASE_DIR, "docs", "APRESENTACAO_DEFESA_A3.pptx")
RESULTS_DIR = os.path.join(BASE_DIR, "results")

prs = pptx.Presentation(PPTX_PATH)
blank_layout = prs.slide_layouts[6]

# Remove slides >= 18 para garantir execução idempotente caso já existam
while len(prs.slides) > 17:
    rId = prs.slides._sldIdLst[-1].rId
    prs.part.drop_rel(rId)
    del prs.slides._sldIdLst[-1]


def add_header(slide, title_text, category="PROJETO INTEGRADOR A3 • INTELIGÊNCIA ARTIFICIAL"):
    tb_cat = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(8.4), Inches(0.4))
    tf_cat = tb_cat.text_frame
    p_cat = tf_cat.paragraphs[0]
    p_cat.text = category
    p_cat.font.size = Pt(10)
    p_cat.font.bold = True
    p_cat.font.color.rgb = RGBColor(37, 99, 235)

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(8.4), Inches(0.6))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = RGBColor(15, 23, 42)


def add_bullets_and_image(title_text, bullets, img_filename):
    slide = prs.slides.add_slide(blank_layout)
    add_header(slide, title_text)
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(1.25), Inches(8.4), Inches(1.05))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, line in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(10.5)
        p.font.color.rgb = RGBColor(51, 65, 85)
    img_path = os.path.join(RESULTS_DIR, img_filename)
    if os.path.exists(img_path):
        slide.shapes.add_picture(img_path, Inches(1.1), Inches(2.4), width=Inches(7.8))


# Slide 18: BM25 vs TF-IDF
add_bullets_and_image(
    "17. Teoria da Recuperação da Informação: Okapi BM25 vs TF-IDF",
    [
        "• Métricas de IR: P@1 de 90.0%, P@3 de 95.0% e Mean Reciprocal Rank (MRR) de 0.927 em suporte N1.",
        "• Okapi BM25 aplica saturação assintótica de termos (k1=1.5) e normalização por comprimento (b=0.75)."
    ],
    "grafico_benchmark_bm25_vs_tfidf.png",
)

# Slide 19: Data Augmentation EDA sem vazamento & Active Learning RLHF
add_bullets_and_image(
    "18. Data Augmentation (EDA): Resultado Negativo sem Vazamento & RLHF",
    [
        "• Protocolo sem vazamento (5-Fold × 10 repetições): 76.2% -> 75.3% (Wilcoxon p = 0.1058); por isso não foi para produção.",
        "• Armadilha identificada: aumentar antes do split inflava artificialmente para 95.9%; evolução real via Curadoria RLHF."
    ],
    "grafico_impacto_data_augmentation.png",
)

# Slide 20: Rigor Estatístico (Bootstrap IC 95% & Erro Confiante)
add_bullets_and_image(
    "19. Intervalos de Confiança (Bootstrap) & Resposta Errada Confiante",
    [
        "• Conjunto de estresse inédito (n = 60, 10.000 reamostragens): SVM B2 tem 75.0% [63–85], mas 25.0% [15–37] de erro confiante.",
        "• Opção C + Levenshtein obtém 53.3% [40–65] de acurácia global mantendo 0.0% [0–6] de respostas erradas confiantes."
    ],
    "grafico_bootstrap_intervalos_confianca.png",
)

# Slide 21: Curva Risco x Cobertura (Classificação Seletiva)
add_bullets_and_image(
    "20. Curva Risco × Cobertura (Classificação Seletiva) e Limiar Dinâmico",
    [
        "• Modelos B ficam presos em 100% de cobertura com 28%–30% de risco; Opção C permite calibrar o risco operacional.",
        "• No limiar θ=0.38: 44% de cobertura com 0% de risco; em θ=0.30 (ajustável ao vivo): 64% de cobertura com 3.1% de risco."
    ],
    "grafico_risco_cobertura.png",
)

prs.save(PPTX_PATH)
print(f"[OK] Slides atualizados com sucesso em {PPTX_PATH}! Total de slides: {len(prs.slides)}")
