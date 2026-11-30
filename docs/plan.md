# Plano

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** duas fases, uma por avaliação, com onze tarefas. A fase 1 entrega a A1 (19/10): formulação, solvers e metaheurística. A fase 2 entrega a A2 (07/12): ML, simulador e comparação. Começa pela formulação matemática, que não depende de instalação, e segue a ordem das etapas do roteiro.

## Como o trabalho anda

- Uma tarefa de cada vez, na ordem abaixo.
- Cada tarefa é entregue com o jeito de testá-la: o que rodar ou abrir, e o que deve aparecer.
- Projeto individual: a autora marca cada tarefa como pronta.

## Fases

| Fase | O que entrega | Pronta quando |
|---|---|---|
| 1 · A1 (19/10) | Formulação matemática, modelo exato resolvido com solver e metaheurística com DEAP, com relatório | Os três funcionam sobre a mesma instância e o relatório da A1 está entregue |
| 2 · A2 (07/12) | Previsão de demanda com ML integrada à otimização, comparação entre os métodos, simulador com dashboard e relatório (etapas 4, 5 e 6) | O simulador mostra os dois preços, o dashboard mostra as métricas, a comparação está escrita e o relatório da A2 está entregue |

## Tarefas

### Fase 1 · A1 (19/10)

1. Formulação matemática: conjuntos, parâmetros, variáveis, objetivo e restrições do problema de preço. Especificação: `specs/01-01-formulacao-matematica.md`
2. Ambiente e solvers: Python, bibliotecas e os três solvers funcionando com o Pyomo. Especificação: `specs/01-02-ambiente-e-solvers.md`
3. Dados: baixar um mês de corridas e montar a tabela de região por hora. Especificação: `specs/01-03-dados.md`
4. Modelo exato: o modelo em Pyomo resolvido pelo solver adequado à sua classe. Especificação: `specs/01-04-modelo-exato.md`
5. Metaheurística: algoritmo genético com DEAP para o mesmo problema. Especificação: `specs/01-05-metaheuristica.md`
6. Entrega da A1: notebook e relatório das etapas 1 a 3. Especificação: `specs/01-06-entrega-a1.md`

### Fase 2 · A2 (07/12)

1. Previsão de demanda: modelo de ML por região e hora, contra uma referência simples. Especificação: `specs/02-01-previsao-de-demanda.md`
2. Integração com a otimização: a demanda prevista alimenta os dois métodos, no pipeline com dados reais. Especificação: `specs/02-02-integracao-ml-otimizacao.md`
3. Simulador e dashboard: aplicativo em Streamlit com as abas "Simulador" e "Resultados" (etapa 6). Especificação: `specs/02-03-simulador.md`
4. Comparação: exato contra metaheurística em tempo, memória, convergência e sensibilidade. Especificação: `specs/02-04-comparacao.md`
5. Entrega da A2: relatório e apresentação. Especificação: `specs/02-05-entrega-a2.md`

**Ordem de execução da fase 2** (2026-11-30): 2.1, 2.2, **2.4**, **2.3**, 2.5. A comparação vem antes do dashboard porque ele mostra os resultados dela. Os números das tarefas não mudam.

## O que depende da pessoa

- Tarefa 1.1: revisar o rascunho da formulação: como a demanda reage ao preço, a oferta de referência e os valores iniciais dos parâmetros. O objetivo do preço já foi decidido (D-004).
- Tarefa 1.3: baixar o arquivo mensal no seu computador, porque o ambiente de trabalho não alcança o servidor da TLC, e escolher o mês.
- Tarefa 1.3: confirmar o conjunto de dados HVFHV da TLC.
- Tarefa 2.1: definir o que é "melhorar a previsão" (referência e métrica) e quanto é "perto" do ótimo.
