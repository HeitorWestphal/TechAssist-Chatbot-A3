"""Rigor estatístico: intervalos de confiança por bootstrap e análise por categoria de teste.

Avalia as arquiteturas sobre o conjunto de estresse (60 perguntas, sem interseção com o treino):
- Acurácia com IC 95% por bootstrap percentil (10.000 reamostragens);
- Taxa de RESPOSTA ERRADA CONFIANTE: o sistema responde com uma intenção de suporte
  diferente da esperada (em vez de abster-se). É o erro mais caro num helpdesk, pois
  entrega um procedimento incorreto ao usuário;
- Acurácia por categoria (Típica, Reformulação, Ortografia/Gíria, Ambiguidade, Fora de Escopo).

Gera a Figura 20 e results/rigor_estatistico_bootstrap.json.
"""
import os
import sys
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.nlp_preprocessor import clean_text
from src.intent_classifier import IntentClassifier
from src.benchmark import RuleBasedClassifier

DATA_DIR = os.path.join(BASE_DIR, "data")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
N_BOOT = 10_000
CATEGORIAS = ["Tipica", "Reformulacao", "Ortografia_Giria", "Ambiguidade", "Fora_Escopo"]
CAT_LABEL = {"Tipica": "Típica", "Reformulacao": "Refor-\nmulação", "Ortografia_Giria": "Ortogr./\nGíria",
             "Ambiguidade": "Ambi-\nguidade", "Fora_Escopo": "Fora de\nEscopo"}


def bootstrap_ci(values, n_boot=N_BOOT, seed=42, alpha=0.05):
    """IC percentil por bootstrap para a média de um vetor binário/contínuo."""
    v = np.asarray(values, dtype=float)
    # Caso degenerado (0 ou n eventos): o bootstrap colapsa em [0, 0]; usa IC exato de Clopper-Pearson
    if set(np.unique(v)).issubset({0.0, 1.0}) and v.sum() in (0, len(v)):
        from scipy.stats import beta
        k, n = int(v.sum()), len(v)
        lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
        hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
        return float(v.mean()), lo, hi
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    means = v[idx].mean(axis=1)
    return float(v.mean()), float(np.percentile(means, 100 * alpha / 2)), float(np.percentile(means, 100 * (1 - alpha / 2)))


def _load_data():
    tr_t, tr_l = [], []
    with open(os.path.join(DATA_DIR, "training_dataset.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tr_t.append(r["texto"]); tr_l.append(r["intencao"])
    with open(os.path.join(DATA_DIR, "stress_test_dataset.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return tr_t, tr_l, rows


def build_predictors(tr_t, tr_l):
    vec = TfidfVectorizer(preprocessor=clean_text, ngram_range=(1, 2))
    X = vec.fit_transform(tr_t)
    nb = MultinomialNB(alpha=0.5).fit(X, tr_l)
    svm = LinearSVC(C=1.5, max_iter=2000, random_state=42).fit(X, tr_l)
    rule = RuleBasedClassifier()
    hyb = IntentClassifier(confidence_threshold=0.38)
    hyb.train(os.path.join(DATA_DIR, "training_dataset.csv"))
    return {
        "A: Regras (Regex)": lambda q: rule.predict(q),
        "B1: TF-IDF + Naive Bayes": lambda q: nb.predict(vec.transform([q]))[0],
        "B2: TF-IDF + SVM Linear": lambda q: svm.predict(vec.transform([q]))[0],
        "C: Híbrido (sem Levenshtein)": lambda q: hyb.predict(q)["intencao"],
        "C: Híbrido + Levenshtein": lambda q: hyb.predict(q, apply_spellcheck=True)["intencao"],
    }


def run_rigor_estatistico(save_plot: bool = True, write_json: bool = True):
    tr_t, tr_l, rows = _load_data()
    preds_fn = build_predictors(tr_t, tr_l)
    y = [r["intencao_esperada"] for r in rows]
    cats = [r["categoria_teste"] for r in rows]

    results = {"n_casos": len(rows), "n_bootstrap": N_BOOT, "conjunto": "data/stress_test_dataset.csv", "modelos": {}}
    for name, fn in preds_fn.items():
        p = [fn(r["pergunta"]) for r in rows]
        correct = [int(a == b) for a, b in zip(p, y)]
        wrong_conf = [int(a != b and a != "fora_escopo") for a, b in zip(p, y)]
        acc, lo, hi = bootstrap_ci(correct)
        wr, wlo, whi = bootstrap_ci(wrong_conf)
        por_cat = {}
        for c in CATEGORIAS:
            idx = [i for i, cc in enumerate(cats) if cc == c]
            por_cat[c] = round(100 * float(np.mean([correct[i] for i in idx])), 1) if idx else None
        results["modelos"][name] = {
            "acuracia": round(acc * 100, 1), "ic95_acuracia": [round(lo * 100, 1), round(hi * 100, 1)],
            "resposta_errada_confiante": round(wr * 100, 1), "ic95_resposta_errada": [round(wlo * 100, 1), round(whi * 100, 1)],
            "acuracia_por_categoria": por_cat,
            "_correct": correct, "_wrong": wrong_conf,
        }

    # Comparação pareada por bootstrap: C+Levenshtein vs melhor modelo B (diferença de acurácia)
    ref = results["modelos"]["C: Híbrido + Levenshtein"]
    for other in ["B1: TF-IDF + Naive Bayes", "B2: TF-IDF + SVM Linear"]:
        d = np.array(ref["_correct"]) - np.array(results["modelos"][other]["_correct"])
        m, lo, hi = bootstrap_ci(d)
        dw = np.array(ref["_wrong"]) - np.array(results["modelos"][other]["_wrong"])
        mw, lw, hw = bootstrap_ci(dw)
        results.setdefault("comparacoes_pareadas", {})[f"C+Lev vs {other}"] = {
            "dif_acuracia_pp": round(m * 100, 1), "ic95_dif_acuracia": [round(lo * 100, 1), round(hi * 100, 1)],
            "dif_resposta_errada_pp": round(mw * 100, 1), "ic95_dif_resposta_errada": [round(lw * 100, 1), round(hw * 100, 1)],
        }

    if save_plot:
        _plot(results)
    for m in results["modelos"].values():
        m.pop("_correct"); m.pop("_wrong")
    if write_json:
        with open(os.path.join(RESULTS_DIR, "rigor_estatistico_bootstrap.json"), "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
    return results


def _plot(res):
    names = list(res["modelos"].keys())
    colors = ["#ef4444", "#f59e0b", "#8b5cf6", "#60a5fa", "#2563eb"]
    fig = plt.figure(figsize=(14, 5.6), dpi=300)
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.25], wspace=0.42)
    ax1, ax2, ax3 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    ypos = np.arange(len(names))[::-1]

    for ax, key, ci_key, title, xlabel in [
        (ax1, "acuracia", "ic95_acuracia", "Acurácia (IC 95%)", "Acurácia (%)  ↑ melhor"),
        (ax2, "resposta_errada_confiante", "ic95_resposta_errada", "Resposta errada confiante (IC 95%)",
         "% de casos  ↓ melhor"),
    ]:
        ax.set_facecolor("#f8fafc")
        for y_, n, c in zip(ypos, names, colors):
            m = res["modelos"][n][key]; lo, hi = res["modelos"][n][ci_key]
            ax.errorbar(m, y_, xerr=[[m - lo], [hi - m]], fmt="o", color=c, ecolor=c, elinewidth=2.2, capsize=5, markersize=8)
            ax.text(hi + 2, y_, f"{m:.1f}%  [{lo:.0f}–{hi:.0f}]", va="center", fontsize=8.3, color="#0f172a")
        ax.set_yticks(ypos)
        ax.set_xlim(0, 135 if key == "acuracia" else 75)
        if key == "acuracia":
            ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel(xlabel, fontsize=9.5, fontweight="bold")
        ax.set_title(title, fontsize=10.5, fontweight="bold", pad=10)
        ax.grid(True, axis="x", linestyle=":", alpha=0.6)
    ax1.set_yticklabels(names, fontsize=9)
    ax2.set_yticklabels([])

    # Heatmap por categoria
    mat = np.array([[res["modelos"][n]["acuracia_por_categoria"][c] for c in CATEGORIAS] for n in names])
    im = ax3.imshow(mat, cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")
    ax3.set_xticks(range(len(CATEGORIAS)))
    ax3.set_xticklabels([CAT_LABEL[c] for c in CATEGORIAS], fontsize=8.5)
    ax3.set_yticks(range(len(names)))
    short = {"A: Regras (Regex)": "A", "B1: TF-IDF + Naive Bayes": "B1", "B2: TF-IDF + SVM Linear": "B2",
             "C: Híbrido (sem Levenshtein)": "C", "C: Híbrido + Levenshtein": "C + Lev."}
    ax3.set_yticklabels([short.get(n, n) for n in names], fontsize=9)
    ax3.grid(False)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            ax3.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=9, fontweight="bold",
                     color="white" if v < 30 or v > 80 else "#0f172a")
    ax3.set_title("Acurácia por categoria de teste (%)", fontsize=10.5, fontweight="bold", pad=10)
    cb = fig.colorbar(im, ax=ax3, fraction=0.04, pad=0.03)
    cb.ax.tick_params(labelsize=8)

    fig.suptitle(f"Figura 20 — Intervalos de Confiança por Bootstrap ({res['n_bootstrap']:,} reamostragens) "
                 f"no Conjunto de Estresse (n = {res['n_casos']})".replace(",", "."),
                 fontsize=12, fontweight="bold", y=1.0)
    out = os.path.join(RESULTS_DIR, "grafico_bootstrap_intervalos_confianca.png")
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[OK] Gráfico salvo em: {out}")


def run_risco_cobertura(save_plot: bool = True, write_json: bool = True):
    """Curva risco x cobertura (classificação seletiva) variando o limiar de abstenção da Opção C.

    - Cobertura: % das perguntas DENTRO do escopo que o sistema responde (não aciona fallback);
    - Risco: % das respostas emitidas que estão erradas (intenção diferente da esperada).
    Os modelos B não possuem abstenção e aparecem como um único ponto.
    """
    tr_t, tr_l, rows = _load_data()
    preds_fn = build_predictors(tr_t, tr_l)
    hyb = IntentClassifier(confidence_threshold=0.38)
    hyb.train(os.path.join(DATA_DIR, "training_dataset.csv"))
    y = [r["intencao_esperada"] for r in rows]
    in_scope = [i for i, v in enumerate(y) if v != "fora_escopo"]

    def _rc(preds):
        answered = [i for i, p in enumerate(preds) if p != "fora_escopo"]
        cov = sum(1 for i in in_scope if preds[i] != "fora_escopo") / len(in_scope)
        risk = (sum(1 for i in answered if preds[i] != y[i]) / len(answered)) if answered else 0.0
        return cov * 100, risk * 100

    outs = [hyb.predict(r["pergunta"], apply_spellcheck=True) for r in rows]
    curve = []
    for t in np.round(np.arange(0.0, 0.81, 0.02), 2):
        preds = [("fora_escopo" if (o.get("intencao_bruta", "fora_escopo") == "fora_escopo" or o["confianca"] < t)
                  else o["intencao_bruta"]) for o in outs]
        cov, risk = _rc(preds)
        curve.append({"limiar": float(t), "cobertura": round(cov, 1), "risco": round(risk, 1)})

    pontos = {}
    for name in ["A: Regras (Regex)", "B1: TF-IDF + Naive Bayes", "B2: TF-IDF + SVM Linear"]:
        cov, risk = _rc([preds_fn[name](r["pergunta"]) for r in rows])
        pontos[name] = {"cobertura": round(cov, 1), "risco": round(risk, 1)}
    op = next(c for c in curve if abs(c["limiar"] - 0.38) < 1e-6)

    res = {"definicoes": {"cobertura": "% das perguntas dentro do escopo respondidas sem fallback",
                          "risco": "% das respostas emitidas que estão erradas"},
           "curva_opcao_c_levenshtein": curve, "ponto_operacional_0_38": op, "modelos_sem_abstencao": pontos,
           "observacao": "Análise descritiva sobre o conjunto de estresse; o limiar 0.38 não foi reajustado com estes dados."}
    if write_json:
        with open(os.path.join(RESULTS_DIR, "risco_cobertura.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)

    if save_plot:
        fig, ax = plt.subplots(figsize=(9.5, 6.0), dpi=300)
        ax.set_facecolor("#f8fafc")
        xs = [c["cobertura"] for c in curve]; ys = [c["risco"] for c in curve]
        ax.plot(xs, ys, "-o", color="#2563eb", markersize=3.5, linewidth=2, label="Opção C + Levenshtein (variando o limiar)")
        ax.scatter([op["cobertura"]], [op["risco"]], s=180, marker="*", color="#1d4ed8", edgecolor="#0f172a", zorder=5,
                   label=f"Ponto operacional (limiar 0.38): cobertura {op['cobertura']:.0f}%, risco {op['risco']:.0f}%")
        for name, c, mk in [("A: Regras (Regex)", "#ef4444", "s"), ("B1: TF-IDF + Naive Bayes", "#f59e0b", "^"),
                            ("B2: TF-IDF + SVM Linear", "#8b5cf6", "D")]:
            p = pontos[name]
            ax.scatter([p["cobertura"]], [p["risco"]], s=90, marker=mk, color=c, edgecolor="#0f172a", zorder=5,
                       label=f"{name}: cobertura {p['cobertura']:.0f}%, risco {p['risco']:.0f}%")
        # Anotação dos limiares extremos ao lado da curva
        for c in (curve[0], curve[-1]):
            ax.annotate(f"limiar {c['limiar']:.2f}", (c["cobertura"], c["risco"]), textcoords="offset points",
                        xytext=(8, 6), fontsize=8, color="#1e3a8a")
        ax.set_xlabel("Cobertura: perguntas dentro do escopo respondidas (%)  → mais automação", fontsize=10, fontweight="bold")
        ax.set_ylabel("Risco: respostas emitidas que estão erradas (%)  ↓ melhor", fontsize=10, fontweight="bold")
        ax.set_xlim(-2, 105)
        ax.set_ylim(-2, max(max(ys), max(p["risco"] for p in pontos.values())) * 1.25 + 5)
        ax.grid(True, linestyle=":", alpha=0.6)
        ax.legend(loc="upper left", fontsize=8.3, frameon=True)
        ax.set_title("Figura 21 — Curva Risco × Cobertura (Classificação Seletiva) no Conjunto de Estresse (n = 60)",
                     fontsize=11.5, fontweight="bold", pad=12)
        out = os.path.join(RESULTS_DIR, "grafico_risco_cobertura.png")
        plt.savefig(out, dpi=300, bbox_inches="tight")
        plt.close()
        print(f"[OK] Gráfico salvo em: {out}")
    return res


if __name__ == "__main__":
    r = run_rigor_estatistico()
    print(json.dumps(r["comparacoes_pareadas"], indent=2, ensure_ascii=False))
    rc = run_risco_cobertura()
    print(json.dumps({"op": rc["ponto_operacional_0_38"], "pontos": rc["modelos_sem_abstencao"]}, indent=2, ensure_ascii=False))
    for c in rc["curva_opcao_c_levenshtein"][::3]:
        print(c)
