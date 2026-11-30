# Guia Completo da Apresentação e Defesa Oral da A3

> **Duração Total:** 8 minutos cronometrados (conforme especificação oficial da A3)  
> **Divisão Oficial:** 5 minutos de apresentação + demonstração ao vivo | 3 minutos de perguntas e desafio prático do professor  
> **Arquivo de Slides:** [`docs/APRESENTACAO_DEFESA_A3.pptx`](file:///Users/heitorwestphal/Downloads/A3Quarta/docs/APRESENTACAO_DEFESA_A3.pptx) (21 slides)

---

## ⏱️ Roteiro Minuto a Minuto (5:00 de Apresentação + 3:00 de Perguntas)

### 00:00 – 01:20 | Introdução, Desafio de TI e Núcleo de IA/PLN (Slides 1 a 5)
* **Quem fala:** **Heitor Della Barba Westphal** (Líder / Engenharia de PLN)
* **O que dizer:**
  > "Boa noite, professor e colegas. Nosso projeto integrador A3 é o **TechAssist AI**, uma central corporativa inteligente de triagem e suporte técnico N1. Entre 40% e 60% dos chamados de Helpdesk são demandas repetitivas — reset de senha, falhas de VPN e lentidão de máquina.
  > Para atender ao **Requisito Central R3**, implementamos uma arquitetura híbrida própria (Opção C) em `src/intent_classifier.py`: normalização Unicode NFKD, remoção seletiva de stopwords preservando negações, corretor por distância de **Levenshtein**, vetorização **TF-IDF n-grams (1, 2)**, classificação via **Regressão Logística com Softmax** e **Similaridade de Cosseno**, com limiar de abstenção calibrado em **$\theta = 0.38$** e latência sub-milissegundo sem API paga externa."

### 01:20 – 02:20 | Base de Conhecimento e Motor Conversacional Multi-Turnos (Slides 3 e 4)
* **Quem fala:** **Ian Santiago Silveira** (Motor de Diálogo)
* **O que dizer:**
  > "O edital solicitava ao menos 3 intenções, e modelamos **8 categorias completas** em `data/knowledge_base.json` com 110 sentenças de treino em `data/training_dataset.csv`.
  > Implementei em `src/bot_engine.py` a máquina de estados de sessão multi-turnos: quando o usuário quer escalonar ou cai no fallback seguro ($\theta < 0.38$), o motor conduz o preenchimento do incidente e gera o protocolo único `#TK-XXXXX`, garantindo encaminhamento estruturado para o N2 sem alucinação."

### 02:20 – 03:20 | Persistência SQLite, Governança ITIL/LGPD e RLHF (Slide 10 e 11)
* **Quem fala:** **Bruno Hudson Siebert Costa** (Engenharia de Dados & DevOps)
* **O que dizer:**
  > "Para governança **ITIL v4 e LGPD**, implementei a persistência relacional em SQLite (`src/database.py` e `data/techassist.db`) com ciclo de vida completo de chamados (`ABERTO` $\rightarrow$ `EM_ATENDIMENTO` $\rightarrow$ `RESOLVIDO`) e exportação CSV.
  > Também estruturamos a tabela de **Curadoria & Aprendizado Ativo (RLHF)** para registrar feedbacks dos usuários no chat, aprovar amostras corrigidas e retreinar o classificador em tempo real, além de proteções LGPD contra SQLi/PII e pipeline CI no GitHub Actions."

### 03:20 – 05:00 | Demonstração ao Vivo, Rigor Estatístico e Live Test Runner (Slides 11, 19–21)
* **Quem fala:** **João Víctor Muniz da Silva** (API REST & Interface Web)
* **O que dizer e mostrar na tela (`http://localhost:5000`):**
  > "Desenvolvi a API Flask e a interface web em `src/app_web.py` e `src/templates/index.html`:
  > 1. *(Chat + XAI + RLHF):* Envio *'esqueci minha senha do computador'* — o bot responde e o painel Chart.js mostra a distribuição Softmax e a latência (<1 ms). Depois envio *'qual a receita de bolo de cenoura'* — cai no fallback seguro sem inventar resposta. Posso inspecionar os pesos TF-IDF na aba **Simulador XAI**.
  > 2. *(Live Test Runner & Rigor Científico):* Na aba **Live Test Runner**, executo os 25 testes R5 ou os **60 casos de estresse inéditos**. Como mostramos nos gráficos 20 e 21 (com **intervalos de confiança Bootstrap** e curva **Risco × Cobertura**), os modelos B têm acurácia maior no estresse (75% vs 53% da Opção C), mas erram com falsa confiança em **25% das vezes**, enquanto a Opção C mantém **0% de erro confiante** [IC 95%: 0–6%] trocando cobertura por segurança."

---

## 🔥 Defesa da Pergunta Inédita / Mudança de Requisito ao Vivo (3 Minutos Finais)

> O edital prevê explicitamente que o professor fará uma **pergunta reformulada ou mudança de requisito curta**. Use os botões ao vivo da interface conforme o pedido do professor:

### Cenário 1: *"E se eu mudar o requisito e quiser responder mais reformulações, aceitando um pequeno risco de erro?"*
1. Vá na aba **Live Test Runner**, mude o seletor de dataset para **"60 Casos de Estresse (Inéditos)"** e clique em **Executar Bateria** com `Limiar θ = 0.38`:
   - Mostra **Cobertura Escopo ~44% e Risco (Erro Confiante) = 0%**.
2. Altere o seletor **Limiar θ** ao vivo para **`0.30` (Balanceado)**:
   - O sistema chama `POST /api/config/threshold` sem reiniciar e re-executa os 60 testes instantaneamente: a **Cobertura sobe para ~64%** com apenas **~3.1% de Risco** (comprovando empiricamente a Figura 21).

### Cenário 2: *"Digitei uma frase com erros de digitação feios e caiu em fallback — como vocês resolvem?"*
1. Marque o checkbox **`Levenshtein (Marco 5)`** na barra superior ou abra a aba **Simulador de Ruído & Tolerância**.
2. Mostre que o corretor por distância de edição ($\le 2$) resgata tokens como `'esquessi a ssnha'` para `'esqueci senha'`, subindo a confiança acima de $\theta = 0.38$.

### Cenário 3: *"Surgiu uma nova gíria ou frase ambígua que o bot errou hoje — precisamos esperar o próximo semestre para treinar de novo?"*
1. Clique em **👎** na própria resposta do chat, selecione a intenção correta e salve para curadoria.
2. Abra a aba **Curadoria & RLHF**, clique em **Aprovar** e em **Retreinar Modelo em Tempo Real** (`POST /api/active-learning/retrain`) — o classificador absorve o exemplo na hora.

### Perguntas Técnicas Frequentes
* **"Por que o Data Augmentation (EDA) não foi ligado em produção?"**
  > "Porque aplicamos o protocolo científico correto sem vazamento de dados (gerando sinônimos só dentro do treino de cada fold, 5-Fold × 10 repetições). Vimos que a diferença foi de 76.2% para 75.3% com teste de Wilcoxon p = 0.1058 — ou seja, sem ganho real. Quando aumentávamos antes de dividir os folds, dava 95.9% ilusório por vazamento de dados. Preferimos publicar o resultado negativo honesto na Figura 19 e investir em Curadoria RLHF com dados reais."
* **"Onde está a IA no código?"**
  > "Em `src/intent_classifier.py` (`IntentClassifier`): `TfidfVectorizer` com unigramas/bigramas, `LogisticRegression` com pesos balanceados e similaridade de cosseno combinados com o pré-processamento autoral de `src/nlp_preprocessor.py`."
* **"Qual foi a contribuição de cada integrante?"**
  > * **Heitor Della Barba Westphal:** Pipeline de PLN (`nlp_preprocessor.py`), classificador TF-IDF + Regressão Logística + Cosseno (`intent_classifier.py`), Levenshtein, benchmarks científicos e rigor estatístico (`benchmark.py`, `rigor_estatistico.py`).
  > * **Bruno Hudson Siebert Costa:** Modelagem SQLite e governança ITIL/LGPD (`database.py`, `techassist.db`), fila RLHF, guardrails (`security_guardrails.py`), Docker e CI/CD.
  > * **Ian Santiago Silveira:** Motor de diálogo e máquina de estados multi-turnos (`bot_engine.py`), base de conhecimento (`knowledge_base.json`), corpus de treino e recuperação BM25 (`bm25_retriever.py`).
  > * **João Víctor Muniz da Silva:** API REST Flask (`app_web.py`), especificação OpenAPI 3.0 (`/docs`), interface Web com Chart.js, Simulador XAI, Live Test Runner e suite de integração (`test_api_endpoints.py`).
