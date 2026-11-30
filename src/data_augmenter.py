"""Módulo de Aumento de Dados Sintéticos (Easy Data Augmentation - EDA para Português).

Técnicas aplicadas apenas sobre sentenças de TREINO:
1. Substituição de sinônimos canônicos de TI;
2. Troca de posição de palavras (Random Swap).

Protocolo de avaliação (sem vazamento de dados):
- Validação cruzada estratificada 5-Fold repetida com 10 sementes (50 partições);
- Em cada partição, o aumento é gerado SOMENTE a partir das sentenças de treino daquela
  partição, e o vetorizador TF-IDF é ajustado apenas no treino;
- A avaliação é feita exclusivamente sobre sentenças ORIGINAIS nunca vistas;
- Teste pareado de Wilcoxon sobre as 50 partições;
- Avaliação externa no conjunto de estresse (60 perguntas, sem interseção com o treino).
"""
import os
import sys
import csv
import json
import random
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
from sklearn.model_selection import StratifiedKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.nlp_preprocessor import clean_text

DATA_DIR = os.path.join(BASE_DIR, "data")
RESULTS_DIR = os.path.join(BASE_DIR, "results")

# Dicionário canônico de sinônimos e paráfrases de TI corporativo
SYNONYM_DICT = {
    "senha": ["credencial", "chave de acesso", "password", "login"],
    "resetar": ["redefinir", "trocar", "alterar", "atualizar"],
    "bloqueada": ["travada", "desativada", "suspensa", "invalida"],
    "vpn": ["acesso remoto", "conexao segura", "rede externa", "forticlient"],
    "conectar": ["autenticar", "acessar", "logar", "estabelecer conexao"],
    "lento": ["travando", "lerdo", "carroca", "sem memoria", "demorando"],
    "notebook": ["computador", "maquina", "estacao de trabalho", "pc"],
    "software": ["aplicativo", "programa", "sistema homologado", "ferramenta"],
    "instalar": ["baixar", "fazer download", "obter", "configurar"],
    "chamado": ["ticket", "protocolo", "solicitacao", "incidente n2"],
    "horario": ["expediente", "plantao", "atendimento", "funcionamento"],
    "ajuda": ["suporte", "orientacao", "socorro", "atendente"]
}


def augment_sentence(text: str, rng: random.Random = None, p: float = 0.6) -> str:
    """Aplica substituição de sinônimos corporativos (sem alterar o estado global do random)."""
    words = text.split()
    if not words:
        return text
    rng = rng or random.Random(len(text) + 42)
    new_words = list(words)
    for i, w in enumerate(words):
        w_lower = w.lower()
        if w_lower in SYNONYM_DICT and rng.random() < p:
            new_words[i] = rng.choice(SYNONYM_DICT[w_lower])
    return " ".join(new_words)


def random_swap(text: str, rng: random.Random) -> str:
    words = text.split()
    if len(words) <= 3:
        return text
    i, j = rng.sample(range(len(words)), 2)
    words[i], words[j] = words[j], words[i]
    return " ".join(words)


def augment_corpus(texts, labels, rng: random.Random):
    """Gera até 2 variações por sentença de treino (sinônimo + swap)."""
    out_t, out_l = list(texts), list(labels)
    for t, l in zip(texts, labels):
        s1 = augment_sentence(t, rng)
        if s1 != t:
            out_t.append(s1); out_l.append(l)
        s2 = random_swap(t, rng)
        if s2 != t:
            out_t.append(s2); out_l.append(l)
    return out_t, out_l


def _fit_predict(train_t, train_l, test_t):
    vec = TfidfVectorizer(preprocessor=clean_text, ngram_range=(1, 2), sublinear_tf=True)
    X = vec.fit_transform(train_t)
    clf = LogisticRegression(C=3.0, class_weight='balanced', max_iter=1000, random_state=42)
    clf.fit(X, train_l)
    return clf.predict(vec.transform(test_t))


def _load(path, text_col, label_col):
    t, l = [], []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t.append(r[text_col].strip()); l.append(r[label_col].strip())
    return t, l


def run_data_augmentation_evaluation(n_repeats: int = 10, save_plot: bool = True, write_json: bool = True):
    orig_t, orig_l = _load(os.path.join(DATA_DIR, "training_dataset.csv"), "texto", "intencao")
    ext_t, ext_l = _load(os.path.join(DATA_DIR, "stress_test_dataset.csv"), "pergunta", "intencao_esperada")

    acc_base, acc_aug, f1_base, f1_aug = [], [], [], []
    aug_sizes = []
    for seed in range(n_repeats):
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        for tr, va in skf.split(orig_t, orig_l):
            tr_t = [orig_t[i] for i in tr]; tr_l = [orig_l[i] for i in tr]
            va_t = [orig_t[i] for i in va]; va_l = [orig_l[i] for i in va]

            p_base = _fit_predict(tr_t, tr_l, va_t)
            a_t, a_l = augment_corpus(tr_t, tr_l, random.Random(seed * 100 + len(tr)))
            aug_sizes.append(len(a_t))
            p_aug = _fit_predict(a_t, a_l, va_t)

            acc_base.append(accuracy_score(va_l, p_base) * 100)
            acc_aug.append(accuracy_score(va_l, p_aug) * 100)
            f1_base.append(f1_score(va_l, p_base, average="macro", zero_division=0) * 100)
            f1_aug.append(f1_score(va_l, p_aug, average="macro", zero_division=0) * 100)

    diffs = np.array(acc_aug) - np.array(acc_base)
    try:
        w_stat, p_value = wilcoxon(acc_aug, acc_base, zero_method="zsplit")
    except ValueError:
        w_stat, p_value = 0.0, 1.0

    # Demonstração didática do ERRO metodológico: aumentar antes de dividir (vazamento)
    acc_leak = []
    for seed in range(n_repeats):
        lk_t, lk_l = augment_corpus(orig_t, orig_l, random.Random(seed))
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        for tr, va in skf.split(lk_t, lk_l):
            p = _fit_predict([lk_t[i] for i in tr], [lk_l[i] for i in tr], [lk_t[i] for i in va])
            acc_leak.append(accuracy_score([lk_l[i] for i in va], p) * 100)

    # Avaliação externa: treino completo -> conjunto de estresse (60 perguntas inéditas)
    full_aug_t, full_aug_l = augment_corpus(orig_t, orig_l, random.Random(42))
    ext_base = accuracy_score(ext_l, _fit_predict(orig_t, orig_l, ext_t)) * 100
    ext_aug = accuracy_score(ext_l, _fit_predict(full_aug_t, full_aug_l, ext_t)) * 100

    def _s(v):
        return {"media": round(float(np.mean(v)), 2), "desvio_padrao": round(float(np.std(v, ddof=1)), 2)}

    results = {
        "protocolo": ("5-Fold estratificado x %d repetições (%d partições). Aumento gerado apenas a partir do treino "
                      "de cada partição; avaliação somente em sentenças originais não vistas." % (n_repeats, len(acc_base))),
        "corpus_original_total": len(orig_t),
        "corpus_aumentado_total_medio_por_fold_treino": round(float(np.mean(aug_sizes)), 1),
        "corpus_aumentado_total_completo": len(full_aug_t),
        "acuracia_cv_sem_eda": _s(acc_base),
        "acuracia_cv_com_eda": _s(acc_aug),
        "acuracia_cv_protocolo_com_vazamento": _s(acc_leak),
        "f1_macro_cv_sem_eda": _s(f1_base),
        "f1_macro_cv_com_eda": _s(f1_aug),
        "diferenca_media_pp": round(float(diffs.mean()), 2),
        "particoes_com_ganho": int((diffs > 0).sum()),
        "particoes_empate": int((diffs == 0).sum()),
        "particoes_com_perda": int((diffs < 0).sum()),
        "wilcoxon_estatistica": round(float(w_stat), 3),
        "wilcoxon_p_valor": round(float(p_value), 4),
        "estresse_externo_60_sem_eda": round(ext_base, 2),
        "estresse_externo_60_com_eda": round(ext_aug, 2),
        "nota_metodologica": ("Versão anterior desta análise reportava 75.45% -> 95.94%, porém aplicava o aumento antes "
                              "da divisão em folds, permitindo que variações de uma mesma frase aparecessem no treino e na "
                              "validação (vazamento de dados). Os números acima substituem aquele resultado.")
    }

    if write_json:
        with open(os.path.join(RESULTS_DIR, "data_augmentation_impact.json"), "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

    if save_plot:
        _plot(results, acc_base, acc_aug, diffs, acc_leak)
    return results


def _plot(res, acc_base, acc_aug, diffs, acc_leak):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=300)
    for ax in (ax1, ax2):
        ax.set_facecolor("#f8fafc")
        ax.grid(True, axis="y", linestyle=":", alpha=0.6, color="#94a3b8")

    # Painel 1: distribuição das acurácias por partição (boxplot + pontos)
    groups = [acc_base, acc_aug, acc_leak]
    bp = ax1.boxplot(groups, widths=0.45, patch_artist=True, showmeans=True,
                     meanprops=dict(marker="D", markerfacecolor="white", markeredgecolor="#0f172a", markersize=6))
    for patch, c in zip(bp["boxes"], ["#94a3b8", "#2563eb", "#f59e0b"]):
        patch.set_facecolor(c); patch.set_alpha(0.55)
    rng = np.random.default_rng(0)
    for k, vals in enumerate(groups, start=1):
        ax1.scatter(k + rng.uniform(-0.12, 0.12, len(vals)), vals, s=9, color="#0f172a", alpha=0.4, zorder=3)
    ax1.set_xticks([1, 2, 3])
    ax1.set_xticklabels(["Sem EDA", "Com EDA\n(correto: só no treino)", "Com EDA\n(ERRADO: com vazamento)"], fontsize=9)
    ax1.set_ylabel("Acurácia na validação (%)", fontsize=10.5, fontweight="bold")
    ax1.set_title("Acurácia em 50 partições (5-Fold × 10)", fontsize=11, fontweight="bold", pad=10)
    lo = min(min(g) for g in groups)
    ax1.set_ylim(max(0, lo - 8), 112)
    for k, key in enumerate(["acuracia_cv_sem_eda", "acuracia_cv_com_eda", "acuracia_cv_protocolo_com_vazamento"], start=1):
        m, s = res[key]["media"], res[key]["desvio_padrao"]
        ax1.text(k, 106, f"{m:.1f}% ± {s:.1f}", ha="center", fontsize=9, fontweight="bold", color="#0f172a")

    # Painel 2: histograma das diferenças pareadas
    bins = np.arange(np.floor(diffs.min()) - 2.5, np.ceil(diffs.max()) + 5, 4.545)
    ax2.hist(diffs, bins=bins, color="#10b981", edgecolor="#065f46", alpha=0.8)
    ax2.axvline(0, color="#ef4444", linestyle="--", linewidth=1.4, label="Sem diferença")
    ax2.axvline(diffs.mean(), color="#0f172a", linewidth=1.6, label=f"Média: {diffs.mean():+.2f} p.p.")
    ax2.set_xlabel("Diferença pareada (Com EDA − Sem EDA), p.p.", fontsize=10.5, fontweight="bold")
    ax2.set_ylabel("Nº de partições", fontsize=10.5, fontweight="bold")
    ax2.set_title("Teste pareado de Wilcoxon", fontsize=11, fontweight="bold", pad=10)
    ax2.legend(loc="upper left", fontsize=9, frameon=True)
    txt = (f"Ganho: {res['particoes_com_ganho']}  |  Empate: {res['particoes_empate']}  |  Perda: {res['particoes_com_perda']}\n"
           f"p-valor = {res['wilcoxon_p_valor']:.4f}\n"
           f"Estresse externo (60): {res['estresse_externo_60_sem_eda']:.1f}% → {res['estresse_externo_60_com_eda']:.1f}%")
    ax2.text(0.98, 0.97, txt, transform=ax2.transAxes, ha="right", va="top", fontsize=8.8,
             bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#cbd5e1"))
    ymax = ax2.get_ylim()[1]
    ax2.set_ylim(0, ymax * 1.55)

    fig.suptitle("Figura 19 — Impacto do Data Augmentation (EDA) com Protocolo sem Vazamento de Dados",
                 fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out = os.path.join(RESULTS_DIR, "grafico_impacto_data_augmentation.png")
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[OK] Gráfico salvo em: {out}")


if __name__ == "__main__":
    print(json.dumps(run_data_augmentation_evaluation(), indent=2, ensure_ascii=False))
