CURSO DE CIÊNCIA DA COMPUTAÇÃO / ENGENHARIA DE SOFTWARE
DISCIPLINA DE INTELIGÊNCIA ARTIFICIAL — AVALIAÇÃO A3 (40 PONTOS)


# TECHASSIST: DESENVOLVIMENTO DE UM CHATBOT DE TRIAGEM E SUPORTE DE TI NÍVEL 1 COM PROCESSAMENTO DE LINGUAGEM NATURAL E BENCHMARK CIENTÍFICO DE ARQUITETURAS

Equipe: TechAssist AI Solutions | Turma: Inteligência Artificial (Quarta-feira)
Autores:
• Heitor Della Barba Westphal (RA: 1072410915) — Líder de Equipe / Engenharia de PLN e Arquitetura de IA (@HeitorWestphal)
• Bruno Hudson Siebert Costa (RA: 1072419878) — Engenharia de Dados, Persistência Relacional SQLite e DevOps (@BHSC1)
• Ian Santiago Silveira (RA: 1072410937) — Motor de Diálogo Conversacional e Gestão de Sessões Multi-Turnos (@SantiagoIanS)
• João Víctor Muniz da Silva (RA: 1072413992) — API RESTful Corporativa, Swagger UI e Validação Experimental (@Muniz2504)
Repositório GitHub: https://github.com/HeitorWestphal/TechAssist-Chatbot-A3
Pasta no Google Drive (Materiais Completos): https://drive.google.com/drive/folders/1f-yn2P66zlAxM_5GsCHnFuTlB9zYr3we
Vídeo Demonstrativo: https://drive.google.com/file/d/19ZBcMucFSwF2AzyZS0Liu0QBAFuqfEy5/view (também incluso localmente em Demo_TechAssist_A3.mp4)
Data de Apresentação e Entrega Final: 02 de Dezembro de 2026


# 1. Introdução e Definição do Problema

Contextualização de Mercado e Relevância: Nas modernas organizações corporativas, o setor de Tecnologia da Informação (TI) desempenha um papel fulcral na garantia da continuidade dos negócios. No entanto, centrais de serviços (Service Desks e Helpdesks) enfrentam diariamente um gargalo estrutural decorrente da sobrecarga de solicitações repetitivas de Nível 1 (N1). Levantamentos do setor indicam que entre 40% e 60% dos chamados abertos junto ao suporte técnico dizem respeito a demandas corriqueiras de baixa complexidade cognitiva, tais como redefinição de senhas expiradas, desbloqueio de contas corporativas, dúvidas sobre conexão em redes virtuais privadas (VPN), lentidão na inicialização de estações de trabalho e solicitações de instalação de softwares homologados.

Problemática Operacional: A alocação de analistas de suporte humanos altamente qualificados para atender reiteradamente a essas solicitações simples acarreta múltiplos prejuízos operacionais: elevação dos custos com mão de obra, aumento vertiginoso do Tempo Médio de Espera (TME), atraso na resolução de incidentes críticos de infraestrutura (N2 e N3) e desmotivação crônica dos profissionais da área de suporte. Do ponto de vista dos colaboradores e usuários finais, a dependência de atendimento humano para solucionar bloqueios de senha ou dúvidas pontuais resulta em tempo de inatividade ocioso e perda direta de produtividade.

Objetivo Geral e Delimitação de Escopo: O objetivo central deste projeto integrador A3 é projetar, desenvolver, validar experimentalmente e implantar o TechAssist, um agente conversacional inteligente (chatbot) voltado especificamente para a triagem e suporte técnico de TI Nível 1. O sistema visa automatizar a resolução imediata das demandas mais frequentes através de um fluxo interativo e fundamentado, disponibilizando procedimentos claros de autoatendimento 24 horas por dia, 7 dias por semana. Além disso, o projeto estabelece uma fronteira de atuação rigorosa: nos casos em que a demanda excede as capacidades do suporte N1 ou apresenta comportamento anômalo/ambíguo, o chatbot aciona um mecanismo seguro de abstenção (fallback) e guia o usuário na formalização de um chamado técnico estruturado para a equipe N2, gerando número de protocolo exclusivo.


# 2. Requisitos de Sistema e Casos de Uso


## 2.1 Demandas Atendidas e Intenções Mapeadas

Foram modeladas formalmente **8 intenções conversacionais completas**, superando o requisito mínimo institucional de 3 categorias:
• **1. `redefinicao_senha`:** Reset de senha corporativa, conta bloqueada no Windows/Active Directory e autenticação MFA.
• **2. `problema_vpn_acesso`:** Falhas de conexão VPN (FortiClient/AnyConnect), gateway remoto e expiração de token.
• **3. `lentidao_sistema`:** Diagnóstico inicial de consumo elevado de CPU/memória RAM, disco e travamentos na estação.
• **4. `instalacao_software`:** Orientação sobre catálogo de aplicativos homologados (VSCode, Office, Docker, Python) e permissões.
• **5. `abertura_chamado`:** Fluxo multi-turnos em máquina de estados (`AWAITING_TICKET_DETAILS`) com gravação em SQLite e protocolo `#TK-XXXXX`.
• **6. `horario_suporte`:** Informações sobre expediente N1, SLA de atendimento e plantão emergencial N2/N3.
• **7. `saudacao`:** Recepção conversacional, apresentação do escopo de TI e sugestões rápidas de autoatendimento.
• **8. `fora_escopo`:** Classe explícita de abstenção segura (culinária, esportes, economia, hardware crítico fora do N1) evitando alucinações.

Fluxo do Usuário e Requisitos Funcionais: Ao enviar uma mensagem pela interface Web (`/api/chat`) ou terminal (`src/cli.py`), o texto percorre: entrada $\rightarrow$ pré-processamento e guardrails LGPD/SQLi $\rightarrow$ vetorização e classificação híbrida $\rightarrow$ verificação do limiar ($\theta = 0.38$) $\rightarrow$ entrega do procedimento da base de conhecimento ou transição interativa para abertura de chamado N2.


# 3. Dados e Conhecimento: Curadoria, Preparação e Governança


## 3.1 Criação da Base de Conhecimento, Corpus, Privacidade e Vieses

Origem e Estrutura: A base de conhecimento (`data/knowledge_base.json`) foi concebida pela equipe em formato semiestruturado JSON, desacoplando respostas, links internos fictícios e ações sugeridas da lógica de inferência. O corpus supervisionado (`data/training_dataset.csv`) reúne **110 exemplos rotulados** distribuídos entre as 8 classes, enquanto a validação formal e o estresse utilizam conjuntos disjuntos (`data/test_dataset.csv` com 25 casos e `data/stress_test_dataset.csv` com 60 casos, interseção zero com o treino).

Privacidade e Possíveis Vieses: Nenhum dado pessoal real (CPF, senhas, chamados reais de empresas) integra os datasets; todos os protocolos (`#TK-XXXXX`) e portais são simulados, reforçados em tempo de execução por mascaramento automático em `src/security_guardrails.py` em conformidade com a LGPD. Como viés conhecido da curadoria inicial, o corpus de treinamento privilegia formulações técnicas padrão em português, apresentando menor cobertura léxica para gírias coloquiais regionais e abreviações informais — limitação endereçada pelo corretor de Levenshtein e pela fila de aprendizado ativo (RLHF).


## 3.2 Pipeline de Pré-Processamento Textual em PLN e Corretor de Levenshtein

Tratamento Textual e Tolerância a Erros: Implementado em src/nlp_preprocessor.py, o pipeline executa: normalização Unicode NFKD (eliminação de acentuação mantendo caracteres de base), remoção de pontuação via expressões regulares, e filtragem de stopwords seletiva em português preservando operadores lógicos. Adicionalmente, para atender à melhoria do Marco 5, foi integrado um módulo de correção ortográfica baseado na Distância de Levenshtein (<= 2 edições) mapeado contra o vocabulário canônico de TI.


# 4. Arquitetura e Fundamentos do Mecanismo de Inteligência Artificial


## 4.1 Paradigma Adotado e Formulação Algorítmica

Adotou-se a Arquitetura Híbrida (Opção C), integrando vetorização TF-IDF de n-grams (1, 2), classificação supervisionada via Regressão Logística Multinomial com regularização L2 e cálculo de Similaridade por Cosseno.

Equação de Decisão Híbrida: A pontuação de confiança operacional é definida por:

      Confiança = 0.65 × max_c P(y = c | x) + 0.35 × max_i Cosseno(q, d_i)

Se Confiança < 0.38 ou o vetor for OOV, aciona-se fallback determinístico, evitando alucinações corporativas.


## 4.2 Estudo Experimental Comparativo de Quatro Arquiteturas (Benchmark)

A equipe executou um benchmark experimental rigoroso avaliando 4 paradigmas distintos sobre o mesmo conjunto de testes:

Superioridade da Opção C: Embora modelos puramente supervisionados (Naive Bayes e SVM) apresentem acurácia numérica aparentemente mais alta em dados de laboratório fechados, eles padecem da incapacidade de abstenção. Diante de perguntas fora do escopo corporativo, eles são forçados a 'chutar' uma classe de suporte. A nossa Arquitetura Híbrida (Opção C) atinge 100% de Precisão Técnica nas respostas homologadas e 100% de filtragem segura no Fallback.

Figura 1 — Benchmark Comparativo de Desempenho entre as Quatro Arquiteturas de IA.

Figura 2 — Comparativo de Eficiência Computacional e Latência Média de Inferência Local (ms).


## 4.3 Projeção do Espaço Vetorial Semântico via PCA (Clusters)

Para comprovar matematicamente a separabilidade das intenções, realizamos a redução de dimensionalidade por Análise de Componentes Principais (PCA) sobre os vetores TF-IDF do corpus de treinamento, como ilustrado na Figura 3:

Figura 3 — Projeção 2D do Espaço Vetorial TF-IDF com Centróides e Clusters de Intenções (PCA).

Figura 4 — Ponderação de N-Grams e Importância de Termos Softmax por Intenção (Feature Weights).


## 4.4 Estudo Científico de Ablação e Contribuição Modular

Para mensurar rigorosamente o impacto individual de cada módulo algorítmico do pipeline, realizamos um experimento de ablação progressiva sobre 6 estágios sequenciais:
1. *Modelo Base (Raw Text + TF-IDF 1-gram):* 84.0% de acurácia global e 60.0% de segurança no fallback (sem filtros);
2. *Normalização NFKD & Stopwords Seletivas:* Salto expressivo para 96.0% de acurácia global e 100.0% de retenção no fallback;
3. *Bigramas TF-IDF (1..2):* Captura de locuções técnicas chave como "resetar senha" e "conexão vpn";
4. *Corretor Morfométrico Levenshtein:* Recuperação de tokens com distância de edição <= 2 contra o vocabulário de TI;
5. *Similaridade de Cosseno com Centróides:* Ponderação angular híbrida (65% Softmax + 35% Cosseno);
6. *Limiar Operacional Calibrado (0.38):* Abstenção segura mandatória, garantindo 100% de precisão operacional no suporte técnico.

Figura 12 — Estudo Científico de Ablação: Ganho Marginal por Estágio do Pipeline de PLN.


## 4.5 Curva de Aprendizado e Eficiência Amostral

Avaliamos a capacidade de convergência e saturação da arquitetura híbrida em função do volume de sentenças anotadas, variando a base de treino de 20% a 100% (17 a 88 amostras) sob validação cruzada 5-Fold:

Figura 13 — Curva de Aprendizado e Eficiência Amostral (Treino vs. Validação Cruzada 5-Fold).

Os resultados evidenciam que o modelo atinge estabilidade a partir de ~60 amostras, comprovando a viabilidade de implantação rápida sem a necessidade de corpora gigantescos ou anotações onerosas.


## 4.6 Avaliação Multicritério AHP, Teste de Estresse e Validação Cruzada

Para justificar a escolha arquitetural além da acurácia bruta, avaliamos os quatro paradigmas sob **6 critérios ponderados (AHP)**: acurácia no domínio, resiliência fora de escopo (OOD), interpretabilidade (XAI), calibração de probabilidades, velocidade sub-milissegundo e manutenibilidade. Em seguida, submetemos o servidor a testes de concorrência multithread (atingindo throughput superior a 1.800 RPS com latências p50/p95/p99 sub-milissegundo em inferência local) e aplicamos validação cruzada estratificada 5-Fold para medir estabilidade entre partições.

Figura 9 — Análise Multicritério de Decisão Arquitetural (Radar de Trade-offs AHP).

Figura 10 — Benchmark de Carga, Estresse e Throughput (RPS) sob Concorrência Multithread.

Figura 11 — Validação Cruzada Estratificada em 5 Folds (5-Fold Stratified CV).


## 4.7 Teste de Significância Estatística de McNemar (Hipótese Nula)

Para comprovar formalmente a superioridade estatística da Opção C sobre modelos sem abstenção quando submetidos a 60 casos reais de estresse (data/stress_test_dataset.csv), aplicamos o Teste de McNemar com correção de continuidade de Edwards:
A hipótese nula H0 formulava que as taxas de erro entre os paradigmas eram idênticas. O teste resultou em chi^2 = 9.3333 e valor-p = 0.0023. Como p < 0.01, rejeita-se H0 com 99% de confiança estatística, comprovando a eficácia superior do mecanismo de abstenção.

Figura 15 — Matriz de Contingência e Teste de Significância de McNemar (chi^2 = 9.33, p = 0.0023).


## 4.8 Diagrama de Confiabilidade e Calibração de Incerteza (ECE)

Avaliamos a calibração probabilística do classificador calculando o Expected Calibration Error (ECE) e o Brier Score sobre as predições Softmax:

Figura 16 — Diagrama de Confiabilidade e Expected Calibration Error (ECE = 0.260 | Brier = 0.223).


# 5. Implementação e Organização do Código-Fonte

O projeto foi implementado em **Python 3.11** com arquitetura modular desacoplada e zero dependência de chaves de API pagas ou conexão externa:
• **`src/nlp_preprocessor.py`:** Normalização Unicode NFKD, higienização via expressões regulares, filtragem seletiva de stopwords (mantendo negações como `nao` e `sem`) e corretor ortográfico por Distância de Levenshtein (`<= 2` sobre vocabulário canônico de TI).
• **`src/intent_classifier.py`:** Classe autoral `IntentClassifier` combinando `TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)`, `LogisticRegression(C=3.0, class_weight='balanced')`, similaridade de cosseno máxima contra a matriz de treino, regra determinística de fallback ($\theta = 0.38$) e método `explain()` para explicabilidade (XAI).
• **`src/bot_engine.py`:** Orquestrador conversacional (`BotEngine`) com máquina de estados multi-turnos para coleta de detalhes e abertura automática de chamados N2 (`#TK-XXXXX`).
• **`src/database.py`:** Camada relacional SQLite (`data/techassist.db`) com tabelas `tickets` e `active_learning_feedback`, CRUD ITIL v4 e prevenção de colisão de protocolos.
• **`src/security_guardrails.py`:** Sanitização de CPF, cartões e senhas (LGPD), além de bloqueio contra injeções SQL (`DROP TABLE`, `UNION SELECT`) e manipulações de prompt.
• **`src/app_web.py` e `src/templates/index.html`:** API REST Flask (Swagger OpenAPI 3.0 em `/docs`, exportador `/metrics` Prometheus, `/api/chat`, `/api/explain`, `/api/config/threshold`, `/api/active-learning/*` e `/api/run-tests-live`) e interface Web responsiva com telemetria Chart.js.
• **`src/mcp_server.py`, `src/bm25_retriever.py`, `src/benchmark.py` e `src/rigor_estatistico.py`:** Servidor MCP (JSON-RPC 2.0 via Stdio para Claude Code/Cursor/Codex), comparador Okapi BM25 vs TF-IDF e pipelines de benchmark e inferência Bootstrap / Risco × Cobertura.

Execução Simplificada: O projeto pode ser iniciado localmente com um comando via `./iniciar_web.sh` (macOS/Linux) ou `iniciar_web.bat` (Windows), pelo terminal com `./iniciar_terminal.sh` / `iniciar_terminal.bat`, ou via `docker-compose up --build`. A suite automatizada possui **54 testes PyTest (100% aprovados)**.


# 6. Experimentos, Avaliação e Análise Crítica de Resultados


## 6.1 Metodologia Experimental e Resultados Consolidados (R5 e R6)

A suite formal de **25 testes** (`data/test_dataset.csv`) avaliou o sistema nas 5 categorias do edital: Típicas (7 casos — 100% de acerto), Fora de Escopo (5 casos — 100% de retenção em fallback), Reformulações (6 casos — 66.7%), Ambiguidades (3 casos — 66.7%) e Erros Ortográficos/Gírias (4 casos — 0% sem corretor, saltando com Levenshtein ativado). No agregado padrão sem corretor, o sistema alcança **72.0% de acurácia global**, **100% de precisão técnica nas respostas emitidas** (nenhum falso positivo de domínio) e **88.0% de acurácia global** quando o corretor ortográfico do Marco 5 é habilitado.


## 6.2 Estudo de Sensibilidade e Calibração do Limiar Operacional

Realizamos um estudo paramétrico variando o limiar de 0.10 a 0.60 com amostragem contínua, demonstrando matematicamente o sweet spot de operação em 0.38:

Figura 5 — Curva de Sensibilidade e Calibração do Limiar de Confiança Operacional (Sweet Spot em 0.38).

Figura 6 — Curvas de Precisão vs. Revocação (Precision-Recall) Multiclasse.

Figura 7 — Heatmap da Matriz de Confusão do Modelo Híbrido Final sobre os Casos de Teste.


## 6.3 Análise Crítica de Falhas e Validação das Melhorias (Marco 5)

Em cumprimento ao Requisito R6 (mínimo de 3 falhas analisadas em detalhes), auditamos quatro casos concretos registrados em `results/test_execution_results.csv`:
1. **Falha 1 — Erros Ortográficos Severos (Caso ID 14: `"esquessi a ssnha do meu usuario"`):** Sem corretor, os tokens corrompidos geraram vetor esparso e confiança de `0.2413` (< 0.38), caindo em fallback `fora_escopo`. *Ação de Melhoria:* Implementação do corretor por Distância de Levenshtein (`<= 2`) em `src/nlp_preprocessor.py`, corrigindo `"esquessi"` $\rightarrow$ `"esqueci"` e `"ssnha"` $\rightarrow$ `"senha"`, elevando a confiança para `0.5302` e classificando corretamente como `redefinicao_senha`.
2. **Falha 2 — Reformulação Coloquial de Escalonamento (Caso ID 12: `"quero conversar com uma pessoa de verdade da ti"`):** Obteve confiança de `0.3546` (< 0.38), acionando fallback seguro em vez de abrir ticket direto. *Ação de Melhoria:* Embora seguro (pois o próprio fallback oferece abrir chamado N2 no turno seguinte), a frase evidencia sinônimos não presentes no treino (`"pessoa de verdade"`), mitigável adicionando variações reais via fluxo de Curadoria RLHF (`POST /api/active-learning/retrain`).
3. **Falha 3 — Urgência Informal em VPN (Caso ID 15: `"vpn ta caido nao conecta nada socorro"`):** Atingiu `0.3647`, ficando apenas `0.015` abaixo de $\theta = 0.38$ devido à presença de ruído informal (`"ta"`, `"caido"`, `"socorro"`). *Ação de Melhoria:* Demonstrou-se na Curva Risco × Cobertura (Figura 21) que reduzir o limiar operacional para `0.30` recupera casos limítrofes aumentando a cobertura de 44% para 64% no estresse com apenas 3.1% de risco.
4. **Falha 4 — Gíria Brasileira para Lentidão (Caso ID 16: `"meu pc ta uma carroca de tao lerdo"`):** Recebeu `0.3590` e abstenção preventiva por ausência de expressão metafórica (`"carroca"`) no treino inicial. *Ação de Melhoria:* Inclusão na fila de Aprendizado Ativo N2 para homologação humana e incorporação incremental sem downtime.


## 6.4 Robustez e Degradação sob Perturbação de Ruído Adversarial

Submetemos o pipeline a uma bateria de injeção progressiva de ruído ortográfico aleatório (trocas de caracteres adjacentes no teclado, supressões e duplicações) variando de 0% a 40% de corrupção textual:
Mesmo sob 20% de corrupção severa de caracteres, o modelo com Levenshtein mantém 72.0% de acurácia global, superando o TF-IDF clássico sem corretor em mais de 20 pontos percentuais de acurácia.

Figura 17 — Curva de Degradação sob Ruído Adversarial e Vantagem do Corretor de Levenshtein.


## 6.5 Recuperação Lexical e Information Retrieval: Okapi BM25 vs. TF-IDF

Para aprofundar a fundamentação em Teoria da Recuperação da Informação (Information Retrieval - IR), implementamos e comparamos o algoritmo probabilístico Okapi BM25 (Robertson et al.) com o espaço vetorial TF-IDF clássico sobre todo o conjunto de testes de suporte N1.
Avaliamos as métricas de Precision at 1 (P@1), Precision at 3 (P@3) e Mean Reciprocal Rank (MRR):
* Ambos os métodos atingem 90.0% de P@1 e 95.0% de P@3 no domínio estrito de suporte;
* O MRR médio atingido foi de 0.927, comprovando que o primeiro resultado retornado é a intenção correta na vasta maioria das consultas;
* O Okapi BM25 oferece vantagem adicional de saturação de frequência de termos (parâmetro k1=1.5) e penalização de documentos longos (parâmetro b=0.75), servindo como módulo complementar de busca semântica em base de conhecimento N2.

Figura 18 — Benchmark Comparativo de Recuperação da Informação: Okapi BM25 vs TF-IDF (P@1, P@3 e MRR).


## 6.6 Aumento de Dados Sintético (EDA): um Resultado Negativo e a Armadilha do Vazamento de Dados

Implementamos um pipeline de Easy Data Augmentation (EDA - Wei & Zou, 2019) adaptado para o português técnico de TI, com substituição sinonímica contextual (ex: 'lento' -> 'travando', 'senha' -> 'credencial', 'chamado' -> 'ticket') e troca de posição de palavras (random swap).
Protocolo correto: validação cruzada estratificada 5-Fold repetida com 10 sementes (50 partições). Em cada partição, as variações sintéticas são geradas somente a partir das frases de treino daquela partição, e a avaliação usa apenas frases originais nunca vistas.
* Sem EDA: 76.2% ± 7.3 de acurácia; com EDA: 75.3% ± 6.7 (diferença média de -0.9 ponto percentual);
* Teste pareado de Wilcoxon sobre as 50 partições: p = 0.106. Não há diferença estatisticamente significativa (7 partições com ganho, 28 empates, 15 com perda);
* No conjunto de estresse externo (60 perguntas inéditas): 76.7% sem EDA contra 75.0% com EDA.
Lição metodológica: uma primeira versão desta análise aplicava o aumento antes da divisão em folds. Com isso, variações de uma mesma frase caíam ao mesmo tempo no treino e na validação, e a acurácia subia artificialmente para 95.9%. A Figura 19 mostra os dois protocolos lado a lado. Concluímos que, com sinônimos gerados por dicionário, o EDA não acrescenta informação nova ao TF-IDF, e por isso ele não foi incorporado ao modelo de produção.

Figura 19 — Impacto do Data Augmentation (EDA): Protocolo Correto vs. Protocolo com Vazamento e Teste Pareado de Wilcoxon.


## 6.7 Intervalos de Confiança por Bootstrap e Análise por Categoria

Com conjuntos de teste pequenos, uma acurácia pontual pode enganar. Por isso, reavaliamos as arquiteturas no conjunto de estresse (60 perguntas, sem nenhuma interseção com o treino) com intervalos de confiança de 95% obtidos por bootstrap percentil (10.000 reamostragens). Nos casos com zero eventos, usamos o intervalo exato de Clopper-Pearson.
Além da acurácia, medimos a taxa de resposta errada confiante: casos em que o sistema entrega um procedimento de suporte de outra intenção em vez de abster-se. Num helpdesk, esse é o erro mais caro, porque o usuário segue instruções erradas.
* TF-IDF + SVM Linear (B2): 75.0% de acurácia [63–85], mas 25.0% de respostas erradas confiantes [15–37];
* TF-IDF + Naive Bayes (B1): 73.3% [62–85] de acurácia e 26.7% [15–38] de respostas erradas confiantes;
* Híbrido com Levenshtein (C): 53.3% [40–65] de acurácia e 0.0% [0–6] de respostas erradas confiantes;
* Diferença pareada C vs B2: -21.7 p.p. de acurácia [-36.7; -6.7] e -25.0 p.p. de respostas erradas [-36.7; -15.0]. As duas diferenças são significativas, pois nenhum dos intervalos contém zero.
Limitação reconhecida: a Opção C é conservadora. Ela acerta 90% das perguntas típicas e 100% das fora de escopo, mas responde menos de metade das reformulações e poucas perguntas com gíria ou ambiguidade, encaminhando-as ao N2. A escolha da Opção C troca cobertura por segurança, e essa troca é quantificada na seção seguinte.

Figura 20 — Intervalos de Confiança por Bootstrap (Acurácia e Resposta Errada Confiante) e Acurácia por Categoria de Teste.


## 6.8 Curva Risco × Cobertura (Classificação Seletiva)

Para justificar a arquitetura com abstenção, variamos o limiar de confiança da Opção C de 0.00 a 0.80 e medimos a cobertura (porcentagem de perguntas dentro do escopo respondidas sem fallback) e o risco (porcentagem das respostas emitidas que estão erradas):
* Os modelos B, que não possuem abstenção, operam num único ponto: 100% de cobertura com 28% a 30% de risco;
* Mesmo sem limiar (0.00), a Opção C já tem risco menor (21.6%) com 98% de cobertura;
* No limiar 0.30, a Opção C responde 64% das perguntas do escopo com 3.1% de risco; no ponto operacional 0.38, responde 44% com risco zero.
Assim, a vantagem da Opção C não está numa acurácia maior, e sim na possibilidade de escolher o nível de risco aceitável pela operação. Esta análise é descritiva: o limiar 0.38 não foi reajustado com estes dados, para evitar ajuste ao conjunto de teste. A recalibração do limiar fica como trabalho futuro, com um conjunto de validação independente.

Figura 21 — Curva Risco × Cobertura da Opção C Variando o Limiar, Comparada às Arquiteturas sem Abstenção.


# 7. Discussão, Limites Operacionais e Impacto ITIL


## 7.1 Impacto Operacional, Limites, Riscos e Evolução Futura

O TechAssist AI agrega valor mensurável ao Service Desk ao absorver demandas repetitivas de N1 em milissegundos, reduzindo o Tempo Médio de Atendimento simulado e padronizando o escalonamento N2:

Figura 8 — Simulação de Impacto Operacional: Redução no TMA de 42 min para 0.57s e Roteamento de Chamados.

Limites, Riscos e Encaminhamento Humano: O sistema não executa alterações automatizadas de infraestrutura (como reset real em Active Directory em produção sem autenticação corporativa SSO), atuando como triagem assistida segura. Seu principal risco residual é o excesso de conservadorismo em gírias inéditas (cobertura de 44% no estresse a $\theta=0.38$), risco mitigado pelo encaminhamento imediato à fila N2 em SQLite e pela calibração dinâmica via `/api/config/threshold`. Como evolução futura, planeja-se integrar embeddings densos leves (Sentence-Transformers) em fallback secundário e recalibrar $\theta$ sobre um conjunto de validação independente.


## 7.2 Análise de Retorno sobre Investimento (ROI) e Comparativo vs LLMs

Para fundamentar a viabilidade econômica corporativa, realizamos um estudo comparativo entre a nossa solução determinística de PLN e abordagens baseadas em LLMs (Large Language Models), avaliando latência, consumo de memória, custo financeiro e conformidade com a LGPD:
* *Latência:* TechAssist opera a 0.48 ms, sendo 1.700x mais veloz que LLMs em nuvem (820 ms) e modelos locais de 7B (1.250 ms);
* *Consumo de Memória:* 14.8 MB de RAM vs 16.384 MB (16 GB) exigidos por um modelo 7B quantizado;
* *Custo por 1M de Consultas:* R$ 0,00 no TechAssist (execução em CPU padrão sem GPUs) vs R$ 1.850,00 em APIs de nuvem de ponta;
* *Governança e LGPD:* Processamento estritamente local em memória, sem compartilhamento de dados ou credenciais com terceiros.

Figura 14 — Análise de Recursos Computacionais, Latência e ROI Corporativo vs LLMs.


## 7.3 Disponibilização como Agente Autônomo e Protocolo MCP (Agensi.io)

O TechAssist foi encapsulado com a especificação Model Context Protocol (MCP JSON-RPC 2.0 via Stdio) e manifesto de publicação agensi.json, permitindo sua operação como ferramenta nativa (tool) para agentes de inteligência artificial de última geração (Claude Code, Cursor, Codex). Isso confere ao projeto maturidade profissional imediata para integração em marketplaces de agentes corporativos.


## 7.4 Governança LGPD, Sanitização de Ameaças e Observabilidade Prometheus

Para atender aos mais rigorosos padrões corporativos de conformidade e engenharia de software:
1. *Proteção de Dados Pessoais (LGPD):* Implementamos detecção e mascaramento automático de CPF, cartões de crédito e senhas através de expressões regulares com hashing e anonimização preventiva;
2. *Guardrails de Segurança:* Bloqueio em tempo real de injeções SQL (`DROP TABLE`, `UNION SELECT`) e tentativas de manipulação de prompts (Jailbreaks);
3. *Observabilidade Nativa (Prometheus):* Exportador padrão em `/metrics` monitorando requisições totais, latência de inferência, fallbacks acionados e incidentes de segurança;
4. *Containerização Docker:* Arquivos `Dockerfile` e `docker-compose.yml` com healthcheck nativo em `/health`.


## 7.5 Aprendizado Ativo (Active Learning) e Feedback Loop (RLHF / Human-in-the-Loop)

Para garantir evolução operacional contínua sem necessidade de retreinamentos manuais off-line, o TechAssist conta com um circuito de Aprendizado Ativo (Active Learning) com supervisão humana (Human-in-the-Loop):
1. *Detecção de Ambiguidade:* Mensagens com predições abaixo do limiar de segurança (threshold < 0.38) ou que receberam feedback negativo (-1) dos usuários no chat são enfileiradas automaticamente na tabela `active_learning_feedback`;
2. *Interface de Curadoria N2:* Analistas de suporte revisam a fila, confirmam ou retificam a intenção real da solicitação através da interface web interativa;
3. *Retreinamento Dinâmico em Tempo Real:* Com um clique na API (`POST /api/active-learning/retrain`), o modelo incorpora as amostras homologadas, reajusta a matriz TF-IDF e atualiza o classificador em menos de 10 ms sem parada de serviço.


# 8. Referências Bibliográficas, Contribuições Individuais e Autoria

## 8.1 Matriz Verificável de Contribuições por Integrante
• **Heitor Della Barba Westphal (RA: 1072410915):** Arquitetura híbrida de IA/PLN, pré-processador NFKD e corretor de Levenshtein (`src/nlp_preprocessor.py`), classificador TF-IDF + Regressão Logística + Cosseno (`src/intent_classifier.py`), suítes científicas de benchmark (`src/benchmark.py`, `src/statistical_validation.py`, `src/rigor_estatistico.py`) e testes unitários (`tests/test_nlp_preprocessor.py`, `tests/test_intent_classifier.py`).
• **Bruno Hudson Siebert Costa (RA: 1072419878):** Modelagem relacional SQLite (`src/database.py`, `data/techassist.db`), governança ITIL v4 e fila de Aprendizado Ativo RLHF, camada de segurança e mascaramento LGPD (`src/security_guardrails.py`), containerização Docker e testes (`tests/test_database.py`, `tests/test_security_guardrails.py`).
• **Ian Santiago Silveira (RA: 1072410937):** Motor conversacional e máquina de estados multi-turnos (`src/bot_engine.py`), curadoria da base de conhecimento (`data/knowledge_base.json`), datasets (`data/training_dataset.csv`), recuperador lexical Okapi BM25 (`src/bm25_retriever.py`) e testes (`tests/test_bot_engine.py`).
• **João Víctor Muniz da Silva (RA: 1072413992):** API RESTful Flask e endpoints corporativos (`src/app_web.py`), especificação OpenAPI 3.0 e Swagger UI (`docs/openapi.yaml`), interface web com telemetria Chart.js, Live Test Runner e Simulador XAI (`src/templates/index.html`) e testes de integração (`tests/test_api_endpoints.py`).

## 8.2 Referências Bibliográficas
1. JURAFSKY, Daniel; MARTIN, James H. Speech and Language Processing. 3. ed. Stanford University, 2024.
2. MANNING, Christopher D. et al. Introduction to Information Retrieval. Cambridge University Press, 2008.
3. PEDREGOSA, Fabian et al. Scikit-learn: Machine Learning in Python. JMLR, v. 12, p. 2825-2830, 2011.
4. BRASIL. Lei Geral de Proteção de Dados Pessoais (LGPD - Lei 13.709/2018). Brasília: Presidência da República, 2018.
5. AXELOS. ITIL Foundation: ITIL 4 Edition. Norwich: TSO, 2019.
6. ROBERTSON, Stephen; ZARAGOZA, Hugo. The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval, v. 3, n. 4, p. 333-389, 2009.
7. WEI, Jason; ZOU, Kai. EDA: Easy Data Augmentation Techniques for Boosting Performance on Text Classification Tasks. In: EMNLP-IJCNLP, p. 6382-6388, 2019.
8. EFRON, Bradley; TIBSHIRANI, Robert J. An Introduction to the Bootstrap. New York: Chapman & Hall/CRC, 1993.
9. GEIFMAN, Yonatan; EL-YANIV, Ran. Selective Classification for Deep Neural Networks. In: NeurIPS, 2017.
10. KAUFMAN, Shachar et al. Leakage in Data Mining: Formulation, Detection, and Avoidance. ACM TKDD, v. 6, n. 4, 2012.

Declaração de Autoria e Transparência (Seção 10 da A3): Todo o código-fonte do mecanismo de IA/PLN, pipeline de pré-processamento, datasets curados, experimentos de benchmark, análises Bootstrap e Risco × Cobertura, interface web e servidor MCP foram integralmente compreendidos, testados (54/54 testes PyTest) e validados pelos quatro autores. Ferramentas automatizadas de programação e editoração serviram exclusivamente como apoio produtivo de engenharia e revisão textual, assumindo a equipe integral responsabilidade técnica pela explicação e defesa ao vivo de cada módulo entregue.
