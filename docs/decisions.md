# Decisões

Todas as decisões do projeto, num só lugar, a mais nova por último. Uma decisão nunca é reescrita: quando muda, uma nova entrada a substitui e diz qual.

## D-001 · Pyomo como framework do modelo exato

- **Decisão:** modelar o problema de preço com Pyomo e resolvê-lo com os solvers CBC (linear), Ipopt (não linear contínuo) e Couenne (inteiro não linear), instalados com `idaes get-extensions`.
- **Motivo:** o roteiro exige as três classes de solver, e o Pyomo modela as três; o PuLP só modela programação linear e inteira.
- **Alternativas:** PuLP, mais simples, mas sem Ipopt nem Couenne.
- **Decidido por:** a pessoa, aceitando a recomendação · **Data:** 2026-10-14
- **Fontes:** `docs/research.md`, seção da stack, lida em 2026-10-14.
- **Situação:** decidida
- **A testar:** que o Pyomo chama CBC, Ipopt e Couenne com os binários instalados pelo `idaes get-extensions` no computador da autora (T-001).

## D-002 · Streamlit como ferramenta do simulador

- **Decisão:** construir o simulador, de uma tela só, em Streamlit.
- **Motivo:** transforma um script Python em aplicativo interativo, roda no computador com um comando e atende o layout aprovado, com controles à esquerda e resultados à direita.
- **Alternativas:** Voilà (notebook como painel), menos direto para esse layout; só o notebook, sem simulador, que contraria a entrega aceita.
- **Decidido por:** a pessoa, aceitando a recomendação · **Data:** 2026-10-14
- **Fontes:** `docs/research.md`, seção da stack, lida em 2026-10-14.
- **Situação:** decidida
- **A testar:** que o simulador responde em tempo aceitável ao mudar demanda e oferta, com o solver exato e a metaheurística rodando por baixo (T-004).

## D-003 · O sistema roda no computador da autora

- **Decisão:** rodar notebooks, solvers e simulador no computador da autora (Intel i5, 16 GB de memória, 512 GB de disco, placa de vídeo RTX 3050), com Python 3.10 ou mais novo.
- **Motivo:** os arquivos mensais de corridas são grandes, e o Colab gratuito tem memória padrão e restringe aplicativos web, o que barra o simulador.
- **Alternativas:** Google Colab, que serve para rodar os notebooks, mas não o simulador.
- **Decidido por:** a pessoa, aceitando a recomendação · **Data:** 2026-10-14
- **Fontes:** `docs/research.md`, seção da stack, lida em 2026-10-14.
- **Situação:** decidida
- **A testar:** que 16 GB bastam para carregar os arquivos mensais lendo só as colunas necessárias e filtrando o Uber (T-003); o sistema operacional do computador não foi dito (T-001).

## D-004 · Objetivo do preço: receita sujeita à saúde do mercado

- **Decisão:** maximizar a receita da plataforma (preço vezes corridas atendidas), sujeita à saúde do mercado: corridas atendidas até a oferta de motoristas, fila de demanda não atendida abaixo de um limite, e preço entre um piso e um teto, sem saltos grandes de uma hora para a outra.
- **Motivo:** reproduz o princípio público do Uber, manter o mercado em equilíbrio para que haja carro disponível, e encaixa nas três classes de solver do roteiro (linear, não linear contínuo e inteiro não linear).
- **Alternativas:** só maximizar a receita, sem restrições de mercado, que ignora a disponibilidade de carros; só equilibrar demanda e oferta, sem receita no objetivo, o que deixa o problema menos interessante como otimização.
- **Decidido por:** a pessoa, aceitando a recomendação · **Data:** 2026-10-14
- **Fontes:** `docs/research.md`, seção do objetivo de preço, lida em 2026-10-14.
- **Situação:** decidida
- **A testar:** que o ótimo do solver, para uma zona e uma hora isoladas, bate com a fórmula de equilíbrio de `formulacao-matematica.md` (T-005).

## D-005 · Recorte da A1 e solver de referência no dia inteiro

- **Decisão:** a instância da A1 é um dia (sábado, 15/08/2026), as 10 zonas de maior volume, 24 horas, do arquivo de agosto de 2026 da TLC. No dia inteiro, o exato de referência é o par **Ipopt (NLP) + CBC (MILP em faixas)**; o **Couenne (MINLP)**, o solver do problema completo, confere o modelo em janelas de até 6 horas de uma zona.
- **Motivo:** medido em 2026-10-19: o Couenne resolve 6 horas de uma zona em 50 a 140 s e estoura o limite de 30 s com 8 horas, sem chance de tratar 240 preços inteiros e bilineares. O sábado tem 32% das células com demanda acima da oferta (a sexta tem 9%), então mostra preço acima da referência.
- **Alternativas:** usar só o Couenne (não termina); reduzir o problema para poucas horas (perde o sentido do dia); usar uma sexta (quase tudo no piso).
- **Decidido por:** o agente, para cumprir o prazo de 19/10; confirmado pela autora em 2026-11-30 · **Data:** 2026-10-19
- **Situação:** decidida (a parte do solver de referência foi substituída por D-007)
- **A testar:** o desempenho do Couenne com tolerâncias mais frouxas, ou outro solver global, se a A2 pedir o MINLP em escala.

## D-006 · Valores iniciais da formulação e critério de "perto do ótimo"

- **Decisão:** a formulação 0.1 foi adotada **sem alteração** na A1: elasticidade constante (ε = 1,5 para a demanda e η = 0,5 para a oferta), oferta de referência = 90º percentil das corridas por hora da zona, piso 0,8, teto 3,0, variação máxima entre horas Δ = 0,5, fila máxima ρ = 0,2 e penalidade λ = 10 × preço médio de referência. "Perto do ótimo" é provisoriamente **gap de objetivo de até 1%** entre a metaheurística e o solver exato.
ho = 0{,}2$, $\lambda$ = 10 × preço médio. "Perto do ótimo" é provisoriamente **gap de objetivo de até 1%** entre a metaheurística e o solver exato.
- **Motivo:** a revisão da pessoa estava pendente no dia da entrega; os valores são os do rascunho, todos marcados como assumidos e variados na sensibilidade da A2. O 1% é uma proposta, a pessoa não deu número.
- **Alternativas:** outros percentis para a oferta, elasticidades estimadas, outro limite de gap.
- **Decidido por:** o agente (padrões do rascunho); confirmado pela autora em 2026-11-30 · **Data:** 2026-10-19
- **Situação:** decidida
- **A testar:** na A2 só a elasticidade da demanda (ε) foi variada entre esses valores. A elasticidade da oferta, o percentil da oferta, o piso, o teto, Δ, ρ e λ não foram testados na A2.

## D-007 · Ipopt como único solver do relatório da A1

- **Decisão:** o relatório da A1 resolve o problema só com o **Ipopt** (modelo P com as corridas relaxadas para contínuas, classe NLP), comparado com o algoritmo genético. O código de CBC (versão linear em faixas) e de Couenne (MINLP) continua na biblioteca e nos testes, mas não aparece no relatório.
- **Motivo:** nos testes de 2026-10-19 o Ipopt foi o mais rápido (0,06 s no dia inteiro), chegou ao maior valor do objetivo, bateu com a fórmula de equilíbrio e foi o único a funcionar também com a suavização apertada (Δ=0,05); o CBC perde 1,5% por usar faixas e não achou solução em 60 s com Δ=0,05; o Couenne só resolve até 6 horas de uma zona. O roteiro pede "um solver adequado à classe" (CBC, Ipopt ou Couenne).
- **Alternativas:** CBC (cobre as variáveis inteiras e binárias, mas discretiza o preço); manter os três.
- **Decidido por:** a pessoa autora · **Data:** 2026-10-19
- **Situação:** decidida. Substitui, para o relatório, a parte de D-005 que usava Ipopt + CBC como referência.
- **A testar:** na A2, se o MINLP completo (Couenne) merece voltar ao relatório para validar a relaxação.

## D-008 · Referência e métricas da previsão de demanda

- **Decisão:** o modelo de ML melhora a previsão se tiver erro menor que a referência "mesma zona e hora da semana anterior", medido por MAE e WAPE.
- **Motivo:** referência simples, que já captura o ciclo diário e semanal; o MAE é lido em corridas por hora e o WAPE em porcentagem do volume total.
- **Alternativas:** média histórica por zona e hora; hora anterior; RMSE ou MAPE.
- **Decidido por:** a pessoa autora (proposta do agente) · **Data:** 2026-11-25
- **Situação:** decidida

## D-009 · "Perto do ótimo" é uma diferença de até 1%

- **Decisão:** a metaheurística está perto do ótimo quando a diferença de objetivo em relação ao solver exato é de até 1% em todos os cenários e sementes testados; o relatório mostra o valor medido ao lado.
- **Motivo:** os resultados da A1 ficaram perto de 0,4%, a versão sem o reparo da suavização ficou a cerca de 9% e seria reprovada, e há folga para os cenários da A2. É um critério do projeto, não do roteiro.
- **Alternativas:** 0,5%, que pareceria ajustado ao resultado já conhecido.
- **Decidido por:** a pessoa autora (proposta do agente) · **Data:** 2026-11-25
- **Situação:** decidida. Substitui a parte de D-006 sobre o critério de 1%; os valores da formulação em D-006 continuam propostos.

## D-010 · Floresta aleatória para prever a demanda, um dia à frente

- **Decisão:** prever a demanda das 24 horas de um dia só com dados até a véspera, usando floresta aleatória (scikit-learn, 100 árvores, mínimo de 5 linhas por folha). Treino: 8 a 24/08; teste: 25 a 31/08.
- **Motivo:** menor erro na validação (18 a 24/08): MAE 11,06, contra 11,20 do gradient boosting, 11,75 da regressão ridge e 12,10 da referência. No teste: MAE 10,47 e WAPE 13,7%, contra 12,53 e 16,4% da referência.
- **Alternativas:** gradient boosting (quase igual), regressão ridge; prever uma hora à frente, que não serve para planejar o dia.
- **Decidido por:** o agente, pela métrica de D-008; confirmado pela autora em 2026-11-30 · **Data:** 2026-11-25
- **Situação:** decidida
- **A testar:** se mais meses de dados mudam a escolha ou o ganho.

## D-011 · Referências da Etapa 4 calculadas só com o passado

- **Decisão:** no pipeline da A2, a oferta de referência é o percentil 90 das corridas por hora da zona até a véspera; o preço de referência é a tarifa média por corrida da mesma zona e hora do dia nos 7 dias anteriores; as 10 zonas são as de maior volume antes de 25/08. O preço é decidido com a demanda de cada cenário e avaliado com a demanda real.
- **Motivo:** na A1 a oferta usava o mês inteiro e o preço, o próprio dia, o que deixaria a decisão enxergar o futuro.
- **Alternativas:** manter o cálculo da A1; preço de referência da semana anterior apenas.
- **Decidido por:** o agente; confirmado pela autora em 2026-11-30 · **Data:** 2026-11-30
- **Situação:** decidida
