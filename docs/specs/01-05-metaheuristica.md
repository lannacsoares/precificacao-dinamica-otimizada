# Metaheurística

**Fase:** 1 · A1 (19/10) · **Situação:** pronta (2026-10-19)

## O que faz

Implementa um algoritmo genético com DEAP para o mesmo problema de preço e escreve `resolver_metaheuristica`. Define o espaço de busca, os operadores de variação (cruzamento e mutação), os parâmetros de controle (tamanho da população, número de gerações, probabilidades) e a função de aptidão. Devolve o preço, o tempo e a curva de convergência. É a Etapa 3 do roteiro.

## O que não faz

Não compara com o solver exato em profundidade (tarefa 2.4). O Simulated Annealing fica como segunda metaheurística opcional, se sobrar tempo na A2.

## Pronta quando

- [x] O espaço de busca e a representação do indivíduo estão descritos. (vetor real de Z·T multiplicadores em [0,8; 3,0])
- [x] Cruzamento, mutação e seleção estão definidos, com seus parâmetros. (torneio de 3; cruzamento por zona; mutação gaussiana com desvio decrescente + mutação de bloco; reparo de R4; elitismo de 5; população 200, 800 gerações)
- [x] A função de aptidão corresponde ao objetivo e às restrições da formulação. (objetivo de P com x inteiro; R3 por folga; R4 por penalidade; ver `src/precificacao/avaliacao.py`)
- [x] `resolver_metaheuristica` devolve preço, tempo e curva de convergência.
- [x] Rodar com a mesma semente dá o mesmo resultado. (teste `test_ga_mesma_semente_mesmo_resultado_e_semente_diferente_difere`)
- [x] O resultado foi comparado com o da tarefa 1.4 na mesma instância. (notebook, seções 3.2 a 3.6)

## Como ficou

A primeira versão ficou cerca de 15% abaixo do ótimo; inicialização em torno de m=1 e desvio de mutação decrescente levaram a cerca de 2%; **mutação de bloco** e **cruzamento por zona**, a cerca de 0,6%. Com a suavização apertada (Δ=0,05) o gap era de 9%; o **reparo de R4** levou a 0,35%. Resultado final: 0,39% em média (5 sementes, pior 0,42%) com Δ=0,5, e 0,35% com Δ=0,05, dentro do critério provisório de 1% (D-006). O custo do reparo é o tempo (cerca de 30 s por execução, contra 15 s). A ablação está no notebook, seções 3.5 e 3.6.

## Vem de

FR-08, FR-04, NFR-03, tarefas 1.1 e 1.4.

## Como testar

`.venv/Scripts/python -m pytest tests/test_modelo.py -k ga`. No notebook, seção 3: a tabela compara o AG com o Ipopt e o CBC, o gráfico mostra a convergência e há a repetição com a mesma semente.
