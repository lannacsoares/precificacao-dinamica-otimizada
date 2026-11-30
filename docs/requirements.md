# Requisitos

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** o sistema encontra o melhor preço de corrida por região e horário e mostra o resultado do solver exato e da metaheurística lado a lado, num simulador. A A1 (19/10) cobre o modelo, o solver e a metaheurística; a A2 (07/12) acrescenta o modelo de ML, o simulador e a comparação. O trabalho deu certo se a metaheurística chegar perto do ótimo exato e o ML melhorar a previsão de demanda.

## O que é o sistema

Um modelo de otimização de preço para uma plataforma de corridas, inspirado no Uber, resolvido por um método exato e por uma metaheurística, com um simulador interativo. É o projeto avaliativo da disciplina Otimização Aplicada à Ciência de Dados (CEUB).

## Requisitos funcionais

O que quem decide o preço precisa conseguir fazer, e o que o roteiro da disciplina exige.

| Nº | Requisito | Prioridade | Vem de |
|---|---|---|---|
| FR-01 | No simulador, escolher a região e o horário | A2 (07/12) | O que a pessoa disse |
| FR-02 | No simulador, mudar a demanda e a oferta | A2 (07/12) | O que a pessoa disse |
| FR-03 | Ver o preço recomendado pelo solver exato para a região, o horário, a demanda e a oferta escolhidos | A2 (07/12) | O que a pessoa disse |
| FR-04 | Ver, ao lado, o preço recomendado pela metaheurística para os mesmos valores | A2 (07/12) | O que a pessoa disse |
| FR-05 | Ver como o preço reage a cada mudança de demanda, de oferta ou de horário | A2 (07/12) | O que a pessoa disse |
| FR-06 | Ter a formulação matemática formal: conjuntos, índices, parâmetros, variáveis de decisão, função objetivo e restrições | A1 (19/10) | Roteiro, etapa 1 |
| FR-07 | Resolver o modelo com Pyomo ou PuLP e um solver adequado à classe do problema (CBC, Ipopt ou Couenne) | A1 (19/10) | Roteiro, etapa 2 |
| FR-08 | Resolver o problema com uma metaheurística (algoritmo genético com DEAP, ou Simulated Annealing), com espaço de busca, operadores, parâmetros de controle e função de aptidão definidos | A1 (19/10) | Roteiro, etapa 3 |
| FR-09 | Prever a demanda por região e horário com um modelo de Machine Learning, num pipeline de dados reais, e mostrar o efeito disso na decisão de preço | A2 (07/12) | Roteiro, etapa 4, e o que a pessoa disse |
| FR-10 | Comparar o solver exato e a metaheurística em tempo de execução (CPU e memória), convergência, equilíbrio entre explorar e intensificar, e sensibilidade | A2 (07/12) | Roteiro, etapa 5 |
| FR-11 | Ver num dashboard as métricas e os objetivos do projeto para a base de dados usada | A2 (07/12) | Roteiro, etapa 6 |

## Requisitos não funcionais

| Nº | Requisito | Prioridade | Vem de |
|---|---|---|---|
| NFR-01 | Todo o código é em Python, usando as ferramentas do roteiro | A1 (19/10) | Roteiro |
| NFR-02 | Os dados são reais, já registrados, com a fonte citada no relatório | A2 (07/12) | O que a pessoa disse e o roteiro |
| NFR-03 | Os resultados podem ser reproduzidos: rodar de novo com a mesma semente dá o mesmo resultado | A1 (19/10) | Deduzido |

## Limites

- Projeto individual.
- Prazos: A1 em 19/10/2026 e A2 em 07/12/2026.
- Ferramentas do roteiro: Pyomo ou PuLP; CBC, Ipopt ou Couenne; DEAP ou Simulated Annealing.
- Só dados já registrados, sem tempo real.
- Limite de custo ou de máquina: não foi dito.

## Fora da primeira versão

- Dados em tempo real.

## Como vamos saber que deu certo

Nas palavras da pessoa: a metaheurística chega perto do preço ótimo do solver exato, e o modelo de ML melhora a previsão de demanda. Ela não deu números; os limites ficam em aberto abaixo.

## Pontos em aberto

| Nº | Ponto | Depende de |
|---|---|---|
| 1 | Quanto é "perto" do ótimo: por exemplo, a diferença percentual entre o preço da metaheurística e o do solver exato | A pessoa |
| 2 | "Melhorar a previsão de demanda": em relação a qual referência (por exemplo, a média histórica) e por qual métrica | A pessoa |
| 3 | Limite de custo ou de memória do computador | A pessoa |
