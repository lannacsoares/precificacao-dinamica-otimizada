# Integração com a otimização

**Fase:** 2 · A2 (07/12) · **Situação:** não iniciada

## O que faz

Liga a demanda prevista à otimização: o pipeline com dados reais carrega os dados, prevê a demanda e resolve o preço pelos dois métodos. Mostra o impacto direto da decisão de otimização na performance preditiva ou operacional. É a Etapa 4 do roteiro.

## O que não faz

Não constrói a tela do simulador (tarefa 2.3) e não escreve a comparação detalhada (tarefa 2.4).

## Recorte

Os 7 dias de teste (25 a 31/08/2026) e as 10 zonas de maior volume antes da semana de teste. Aprovado pela autora em 2026-11-30.

## Partes

- **2.2a** A demanda prevista entra no modelo de preço no lugar da observada.
- **2.2b** Oferta e preço de referência são calculados só com dados anteriores ao dia testado.
- **2.2c** Impacto operacional: o preço é decidido antes e avaliado com a demanda que de fato ocorreu, em quatro cenários: sem otimização (multiplicador 1); previsão simples (mesma hora da semana anterior); previsão do ML; demanda real conhecida (melhor caso).
- **2.2d** Notebook da A2 que roda dos dados ao resultado e se repete igual.

## Pronta quando

- [ ] O pipeline roda do carregamento até os dois preços, em dados reais.
- [ ] A demanda do modelo de ML entra como parâmetro da otimização.
- [ ] Nenhum parâmetro do dia testado usa dados desse dia ou posteriores.
- [ ] Os quatro cenários têm receita, corridas atendidas, fila acima do limite e valor do objetivo.
- [ ] O impacto da otimização está medido e descrito, na performance preditiva ou operacional.
- [ ] O texto diz que o impacto é simulado no modelo (a reação ao preço é assumida) e que vem de uma semana só.
- [ ] O pipeline é reproduzível.

## Vem de

FR-09, roteiro da A2 (etapa 4), `use-cases.md` (UC-02), tarefas 1.4, 1.5 e 2.1.

## Como testar

A ser escrito na entrega.
