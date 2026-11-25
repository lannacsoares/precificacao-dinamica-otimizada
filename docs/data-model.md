# Modelo de dados

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** o sistema guarda os arquivos públicos de corridas, a tabela de zonas e três tabelas derivadas (região por hora, previsões e resultados). Não há dados pessoais. A regra que não pode quebrar: só entram corridas do Uber, e cada linha da tabela de região por hora é única por região e hora.

## O que é guardado

| O quê | O que guarda | Quantos, mais ou menos |
|---|---|---|
| Corridas | Registros mensais de corridas de aplicativo de Nova York, como baixados | Muitos milhões por mês (tamanho a conferir no download) |
| Zonas | Tabela das zonas de táxi, de 1 a 263, com nome e região | 263 |
| Região por hora | Demanda observada, oferta aproximada, preço médio e tempo de espera por região e hora | Região × horas do período |
| Previsões | Demanda prevista por região e hora | Uma por linha de região por hora |
| Resultados | Preço do solver exato e da metaheurística, tempos e convergência, por região, hora e cenário | Um por cenário rodado |

## Como se relacionam

```
Corridas --(zona de embarque)--> Zonas
Corridas --(agrupadas por zona e hora)--> Região por hora
Região por hora --(modelo de ML)--> Previsões
Região por hora + Previsões --(otimização)--> Resultados
```

## Corridas

Campos que o projeto usa, do dicionário oficial da TLC.

| Campo | O que é | Obrigatório | Regra |
|---|---|---|---|
| `hvfhs_license_num` | Empresa da corrida | sim | Só `HV0003` (Uber) entra |
| `request_datetime` | Quando o passageiro pediu | sim | Data e hora |
| `pickup_datetime` | Quando a corrida começou | sim | Data e hora; posterior ou igual ao pedido |
| `PULocationID` | Zona de embarque | sim | De 1 a 263 |
| `trip_miles` | Distância da corrida | sim | Em milhas |
| `trip_time` | Duração da corrida | sim | Em segundos |
| `base_passenger_fare` | Tarifa antes de taxas, pedágio e gorjeta | sim | Em dólares |
| `driver_pay` | Pagamento do motorista | não | Em dólares |

## Região por hora

Montada a partir das corridas (deduzido): agrupa por zona de embarque e por hora do **pedido** (`request_datetime`), porque a demanda é medida quando o passageiro pede. A grade é completa (toda zona tem todas as horas do mês; hora sem corrida tem demanda 0).

| Campo | O que é | Obrigatório | Regra |
|---|---|---|---|
| zona | Zona de embarque | sim | De 1 a 263 |
| hora | Hora do dia e data | sim | Uma linha por zona e hora |
| demanda observada | Corridas feitas na zona e na hora | sim | Maior ou igual a zero |
| oferta aproximada | Capacidade de atendimento da zona: percentil alto (proposta: 90º) das corridas por hora na zona, ao longo do período | sim | Maior ou igual a zero |
| tarifa média por corrida | Média de `base_passenger_fare` na zona e na hora; é o preço de referência do modelo | sim | Maior que zero, em dólares |
| preço médio por milha e por minuto | Tarifa dividida pela distância e pelo tempo | não | Maior que zero |
| espera média | Diferença entre o pedido e o embarque | não | Em segundos, maior ou igual a zero |

**Dados pessoais:** nenhum. A base não identifica passageiros nem motoristas.

## Regras que valem para todos

- Cada linha de região por hora é única por zona e hora.
- Toda zona usada existe na tabela de zonas.
- A base só tem corridas que aconteceram: a demanda não atendida não é registrada.

## O que não é guardado

- Identificação de passageiros e de motoristas, que a base não traz.
- O multiplicador de preço do Uber, que a base não traz. O preço por milha e por minuto é calculado a partir da tarifa.
