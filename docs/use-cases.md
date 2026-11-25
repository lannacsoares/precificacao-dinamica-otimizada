# Casos de uso

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** quem usa o sistema é a pessoa que decide o preço (no trabalho, a própria autora ao apresentar e quem avalia). Duas jornadas não podem dar errado: comparar o preço do solver exato com o da metaheurística no simulador, e rodar o pipeline completo que gera esses preços.

## Quem usa

| Quem | O que vem fazer |
|---|---|
| Quem decide o preço (a plataforma; na prática, a autora e quem avalia o trabalho) | Descobrir o melhor preço para uma região e um horário e entender como ele reage |

## As jornadas

| Nº | Jornada | Quem | Não pode dar errado |
|---|---|---|---|
| UC-01 | Comparar o preço do solver exato com o da metaheurística para uma região e um horário | Quem decide o preço | sim |
| UC-02 | Rodar o pipeline: carregar os dados, prever a demanda, resolver pelos dois métodos e comparar | Quem decide o preço | sim |

## UC-01 · Comparar os preços no simulador

**Começa quando:** a pessoa abre o simulador.
**Precisa de:** dados carregados e os dois métodos já executados para a região e o horário.

1. A pessoa escolhe a região e o horário.
2. O simulador mostra a demanda prevista e a oferta aproximada para essa região e esse horário.
3. A pessoa muda a demanda e a oferta, se quiser.
4. O simulador mostra o preço do solver exato e o da metaheurística, lado a lado.
5. A pessoa vê no gráfico como o preço reage a cada mudança.

**Termina com:** a pessoa sabe qual preço cada método recomenda e o quanto eles se afastam.

**Quando não dá certo** (proposto, a confirmar na construção)

| O que acontece | O que o sistema faz |
|---|---|
| A região e o horário não têm dados | Mostra aviso de que não há corridas registradas e não calcula preço |
| A previsão de demanda está longe do esperado | A pessoa corrige a demanda na mão; o simulador recalcula e mostra o efeito |
| O solver exato ou a metaheurística não chega a uma solução | Mostra qual método falhou e exibe o resultado do outro |

## UC-02 · Rodar o pipeline

**Começa quando:** a pessoa roda os notebooks, na ordem das etapas do roteiro.
**Precisa de:** os arquivos de corridas baixados e a tabela de zonas.

1. Carregar os dados e montar a tabela de região por hora.
2. Prever a demanda.
3. Resolver o problema de preço pelo solver exato.
4. Resolver o mesmo problema pela metaheurística.
5. Comparar os dois: preço, tempo de execução, memória, convergência e sensibilidade.

**Termina com:** os resultados que alimentam o relatório e o simulador.

**Quando não dá certo** (proposto)

| O que acontece | O que o sistema faz |
|---|---|
| Arquivo de dados ausente ou fora do formato esperado | Para no passo de carga e diz qual arquivo falta |
| Solver instalado não encontrado | Para no passo do solver e diz qual está faltando |

## O que fica de fora

- Dados em tempo real: ficam fora da primeira versão.
