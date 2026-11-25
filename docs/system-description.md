# Descrição do sistema

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** um sistema em Python que encontra o melhor preço de corrida para cada região e horário, a partir da demanda e da oferta de motoristas, inspirado em como o Uber ajusta preços em tempo real. Quem usa é a plataforma, na decisão de preço. O resultado chega como notebook com relatório e como simulador interativo. A primeira versão trabalha só com dados já registrados, sem tempo real.

## O que é

Um modelo de otimização de preço para uma plataforma de corridas. Para uma região e um horário, ele busca o preço que melhor equilibra a demanda de passageiros e a oferta de motoristas. O mesmo problema é resolvido por um método exato (solver) e por uma metaheurística, e depois comparado. O trabalho é o projeto avaliativo da disciplina Otimização Aplicada à Ciência de Dados (Prof. Danilo Silva, CEUB), que vale as menções A1 e A2.

## Problema e valor

- **O problema:** definir o preço certo de uma corrida em cada região e horário. Preço baixo demais gera mais pedidos do que motoristas disponíveis; preço alto demais afasta passageiros.
- **Quem tem o problema:** a plataforma de corridas, que decide o preço (deduzido).
- **Como é tratado hoje:** a pessoa quer entender como o Uber usa otimização para ajustar preços em tempo real, e reproduzir essa ideia num modelo próprio.
- **O que muda com o produto:** a decisão de preço passa a sair de um modelo formal, com resultado comparável entre o solver exato e a metaheurística.

## Quem usa

| Quem | O que precisa |
|---|---|
| A plataforma (quem decide o preço) | Saber o melhor preço para uma região, de acordo com horário, demanda e oferta |
| Quem avalia o trabalho e quem apresenta (a pessoa autora) | Ver o modelo, os resultados e a comparação entre os métodos, de forma clara |

## Objetivos e sucesso

1. Entender e reproduzir, com otimização, como um aplicativo de corridas ajusta preços.
2. Entregar a A1 (19/10) com a formulação matemática, a resolução por solver e a metaheurística.
3. Entregar a A2 (07/12) com a integração a um modelo de Machine Learning em dados reais e a análise comparativa.

**Como vamos saber que deu certo:** ainda não foi dito. Será perguntado na etapa de requisitos.

## Como chega às pessoas

Notebook Python com relatório, mais um simulador interativo sobre o mesmo modelo, em que se mexe na demanda, na oferta e no horário e se vê o preço recomendado pelo solver exato e pela metaheurística lado a lado. A pessoa aceitou essa proposta. O simulador entra junto com a A2, porque a A1 cobre só as etapas 1 a 3. O local onde roda será decidido na etapa de arquitetura.

## Escopo

- **Na primeira versão:** modelo de preço por região e horário; resolução exata e por metaheurística; dados reais já registrados; notebook com relatório; simulador.
- **Fora da primeira versão:** dados em tempo real. A pessoa disse que só haverá dados já registrados.
- **Depois:** nada dito.

## Limites e contexto

- **Limites declarados:** projeto individual; prazos de 19/10 e 07/12; Python com Pyomo ou PuLP, solvers CBC, Ipopt ou Couenne, e DEAP ou Simulated Annealing, como pede o roteiro; pipeline com dados reais na A2.
- **Sistemas para conectar ou trocar:** nenhum. A base de dados reais recomendada na pesquisa são os registros públicos de corridas de aplicativo da cidade de Nova York (ver `research.md`), ainda em aberto.
- **Decidido pelo agente:** o simulador entra junto com a A2, não com a A1 (por causa do prazo e do roteiro).

## Pontos em aberto

| Nº | Ponto | Depende de |
|---|---|---|
| 1 | Base de dados reais: confirmar o conjunto recomendado na pesquisa | A pessoa |
| 2 | Se o primeiro corte cobre uma cidade só, ou se concorrência e incentivos a motoristas ficam de fora (não foi dito) | A pessoa |
