# Previsão de demanda

**Fase:** 2 · A2 (07/12) · **Situação:** pronta para a autora conferir (2026-11-25)

## O que faz

Escolhe e treina o modelo de ML que prevê a demanda por região e hora (`prever_demanda`), e o compara com uma referência simples. O modelo escolhido é registrado como decisão.

## O que não faz

Não resolve a otimização (tarefa 2.2) e não usa serviços pagos de IA.

## Pronta quando

- [x] O modelo de ML foi escolhido e a escolha registrada em `decisions.md`.
- [x] A referência de comparação e a métrica foram definidas pela pessoa.
- [x] A divisão entre treino e teste respeita a ordem do tempo.
- [x] O modelo melhora a previsão em relação à referência, pela métrica definida.
- [x] `prever_demanda` devolve a demanda por região e hora.

## Vem de

FR-09, AI-01, `ai-features.md`, `data-model.md`.

## Como testar

Na pasta do projeto: `.venv\Scripts\python -m pytest` (devem passar 22 testes) e abrir `resultados/metricas_previsao.csv`. Na semana de teste (25 a 31/08), a floresta aleatória deve ter MAE 10,47 e WAPE 13,7%, contra 12,53 e 16,4% da referência.

## Limites

Só um mês de dados: uma semana de validação e uma de teste, sem feriados nem outras estações. A demanda observada é a atendida. O código está em `src/precificacao/previsao.py`; as previsões, em `resultados/previsoes.parquet`.
