# Funcionalidades de IA

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** o modelo de Machine Learning prevê a demanda por região e hora, e essa previsão alimenta a otimização do preço. Quando a previsão erra, a pessoa corrige a demanda no simulador e vê o efeito. É um modelo de ML clássico rodando no próprio computador, sem chamadas pagas. Entra na A2.

## O que o modelo faz aqui

| Nº | O que faz | Para quem | Quanto custa por uso |
|---|---|---|---|
| AI-01 | Prevê a demanda (corridas pedidas) por região e hora | Quem decide o preço | Sem custo por chamada; roda localmente |

## AI-01 · Previsão de demanda

**O que recebe:** a tabela de região por hora montada a partir dos registros públicos de corridas, com horário e região. Não há dados pessoais.
**O que se espera de volta:** um número de corridas previstas por região e hora, usado como a demanda da otimização.
**Qual modelo:** ainda não escolhido. A escolha será registrada quando a A2 começar.
**O que a pessoa vê:** a demanda já preenchida no simulador, indicada como prevista, e que pode ser alterada.

## Quando ele erra

| O que acontece | O que o produto faz |
|---|---|
| A previsão de demanda está longe do esperado | A pessoa corrige a demanda na mão; o preço é recalculado com o valor corrigido |
| Não há dados suficientes para a região e o horário | O simulador avisa e não calcula o preço |

O produto nunca trata a previsão como certa: ela só alimenta o simulador, que mostra os valores usados. Nada é decidido sem a pessoa.

## Limites e custo

- **Por uso:** sem custo; a previsão é calculada no computador.
- **O que limita:** a memória e o tempo do computador ao treinar com os arquivos mensais. Limite de custo ou de máquina: não foi dito.
- **O que é guardado:** as previsões e as métricas de erro do modelo.

## O que fica de fora

- Modelos de linguagem e qualquer serviço pago de IA.
