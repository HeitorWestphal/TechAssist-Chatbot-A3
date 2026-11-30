"""Testes unitários para Aprendizado Ativo (RLHF), BM25, Data Augmentation e Exportação CSV."""
import pytest
from src.database import add_feedback, list_feedback, approve_feedback_for_training, get_feedback_stats
from src.bm25_retriever import OkapiBM25
from src.data_augmenter import augment_sentence
from src.app_web import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_database_feedback_lifecycle():
    fb_id = add_feedback(
        session_id="test_session_123",
        pergunta="meu teclado nao funciona",
        intencao_predita="lentidao_sistema",
        confianca_ia=0.42,
        avaliacao=-1,
        comentario="Era problema de hardware/driver",
        intencao_corrigida="abertura_chamado"
    )
    assert fb_id > 0

    pending = list_feedback(status="PENDENTE_REVISAO")
    assert any(f["id"] == fb_id for f in pending)

    # Aprovar para retreinamento
    success = approve_feedback_for_training(fb_id, "abertura_chamado")
    assert success is True

    stats = get_feedback_stats()
    assert stats["total_feedbacks"] > 0
    assert stats["aprovados_treino"] > 0

def test_api_feedback_and_retrain_endpoints(client):
    # Enviar feedback
    res = client.post("/api/feedback", json={
        "session_id": "web_test",
        "pergunta": "esqueci minha credencial corporativa",
        "intencao_predita": "redefinicao_senha",
        "confianca": 0.85,
        "avaliacao": 1
    })
    assert res.status_code == 200
    fb_id = res.get_json()["id"]

    # Fila de curadoria
    res_queue = client.get("/api/active-learning/queue")
    assert res_queue.status_code == 200
    assert "queue" in res_queue.get_json()

    # Aprovação
    res_appr = client.post("/api/active-learning/approve", json={
        "id": fb_id,
        "intencao_corrigida": "redefinicao_senha"
    })
    assert res_appr.status_code == 200

    # Retreinamento ativo com 1 clique
    res_retrain = client.post("/api/active-learning/retrain")
    assert res_retrain.status_code == 200
    data = res_retrain.get_json()
    assert data["status"] == "retrained_successfully"
    assert data["total_amostras_treinadas"] > 100

def test_export_tickets_csv(client):
    res = client.get("/api/tickets/export/csv")
    assert res.status_code == 200
    assert res.content_type == "text/csv; charset=utf-8"
    assert "protocolo" in res.get_data(as_text=True)

def test_okapi_bm25_retriever():
    corpus = [
        ["como", "resetar", "minha", "senha"],
        ["minha", "vpn", "nao", "conecta"],
        ["computador", "esta", "muito", "lento"]
    ]
    bm25 = OkapiBM25(corpus)
    scores = bm25.score(["resetar", "senha"])
    assert len(scores) == 3
    # O primeiro documento deve ter a maior pontuação
    assert scores[0] > scores[1]
    assert scores[0] > scores[2]

def test_data_augmentation_eda():
    orig = "como faco para resetar minha senha bloqueada"
    aug = augment_sentence(orig)
    assert isinstance(aug, str)
    assert len(aug.split()) > 0


def test_frontend_contract_feedback_stats_and_discard(client):
    """Garante que o payload enviado pela interface web é aceito pela API."""
    # Payload idêntico ao enviado por submitFeedback() em index.html
    res = client.post("/api/feedback", json={
        "session_id": "web_contract",
        "pergunta": "minha impressora nao imprime",
        "intencao_predita": "fora_escopo",
        "confianca": 0.21,
        "avaliacao": -1,
        "comentario": "Intenção corrigida pelo usuário: abertura_chamado",
        "intencao_corrigida": "abertura_chamado"
    })
    assert res.status_code == 200
    fb_id = res.get_json()["id"]

    stats = client.get("/api/feedback/stats").get_json()
    for key in ("total_feedbacks", "positivos", "negativos", "pendentes", "aprovados_treino"):
        assert key in stats
    assert stats["pendentes"] >= 1

    queue = client.get("/api/active-learning/queue").get_json()["queue"]
    item = next(q for q in queue if q["id"] == fb_id)
    for key in ("pergunta", "intencao_predita", "confianca_ia", "avaliacao_usuario", "intencao_corrigida", "status"):
        assert key in item
    assert item["status"] == "PENDENTE_REVISAO"

    # Descarte pelo curador (payload de approveActiveLearningItem com aprovado=false)
    res_disc = client.post("/api/active-learning/approve", json={"id": fb_id, "aprovado": False, "intencao_corrigida": "abertura_chamado"})
    assert res_disc.status_code == 200
    assert res_disc.get_json()["status"] == "discarded"


def test_bootstrap_ci_and_clopper_pearson_fallback():
    from src.rigor_estatistico import bootstrap_ci
    # Caso degenerado: 0 eventos deve retornar IC exato de Clopper-Pearson com upper > 0
    m0, lo0, hi0 = bootstrap_ci([0] * 60)
    assert m0 == 0.0 and lo0 == 0.0 and 0.04 < hi0 < 0.08
    # Caso normal
    m1, lo1, hi1 = bootstrap_ci([1] * 30 + [0] * 30, n_boot=1000)
    assert 0.35 <= lo1 <= m1 <= hi1 <= 0.65


def test_rigor_and_leakage_free_eda_modules():
    from src.rigor_estatistico import run_rigor_estatistico, run_risco_cobertura
    from src.data_augmenter import run_data_augmentation_evaluation

    rigor = run_rigor_estatistico(save_plot=False, write_json=False)
    assert rigor["n_casos"] == 60
    assert "C: Híbrido + Levenshtein" in rigor["modelos"]
    assert rigor["modelos"]["C: Híbrido + Levenshtein"]["resposta_errada_confiante"] == 0.0

    rc = run_risco_cobertura(save_plot=False, write_json=False)
    assert rc["ponto_operacional_0_38"]["risco"] == 0.0
    assert rc["ponto_operacional_0_38"]["cobertura"] > 0

    eda = run_data_augmentation_evaluation(n_repeats=2, save_plot=False, write_json=False)
    assert "acuracia_cv_sem_eda" in eda and "acuracia_cv_com_eda" in eda
    assert 0.0 <= eda["wilcoxon_p_valor"] <= 1.0


def test_dynamic_threshold_stress_runner_and_rigor_endpoint(client):
    try:
        # 1. Consulta threshold padrão
        r0 = client.get("/api/config/threshold")
        assert r0.status_code == 200
        assert r0.get_json()["threshold"] == 0.38

        # 2. Rejeita threshold inválido
        r_bad = client.post("/api/config/threshold", json={"threshold": 1.5})
        assert r_bad.status_code == 400

        # 3. Atualiza para 0.30 (mudança de requisito ao vivo) e executa estresse (60 casos)
        r_upd = client.post("/api/config/threshold", json={"threshold": 0.30})
        assert r_upd.status_code == 200
        assert r_upd.get_json()["threshold"] == 0.30

        r_stress = client.post("/api/run-tests-live", json={"apply_spellcheck": True, "dataset": "stress"})
        assert r_stress.status_code == 200
        d = r_stress.get_json()
        assert d["total_testes"] == 60
        assert d["cobertura_escopo"] > 50.0
        assert "risco_erro_confiante" in d

        # 4. Endpoint /api/rigor-data
        r_rigor = client.get("/api/rigor-data")
        assert r_rigor.status_code == 200
        rd = r_rigor.get_json()
        assert "bootstrap" in rd and "risco_cobertura" in rd
    finally:
        # Restaura padrão operacional 0.38 para não afetar outros testes
        client.post("/api/config/threshold", json={"threshold": 0.38})
