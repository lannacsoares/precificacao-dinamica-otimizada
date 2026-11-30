# Contrato de interface

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** o sistema é chamado como funções em Python, usadas pelos notebooks e pelo simulador, na ordem das etapas do roteiro. Os nomes abaixo foram confirmados na construção da A1 (2026-10-19), com um ajuste: `resolver_exato` e `resolver_metaheuristica` recebem uma `Instancia` (zonas × horas, com preço de referência, demanda e oferta), e não região, hora, demanda e oferta soltas; para uma zona e hora só, `instancia_unica(D, S, p)`. `resolver_exato` recebe também a `classe` ("L", "NL" ou "MINLP"). `prever_demanda` é da A2.

## Quem chama

| Quem | Como chama | O que espera |
|---|---|---|
| A autora, nos notebooks | Chama as funções em sequência | Resultados para o relatório |
| O simulador | Chama as funções de otimização com a demanda e a oferta escolhidas | Os dois preços e a comparação |

## O que é oferecido

| O quê | O que faz | O que precisa | O que devolve |
|---|---|---|---|
| `carregar_dados` | Lê os arquivos de corridas e a tabela de zonas e monta a tabela de região por hora | Caminho dos arquivos; filtro da empresa (Uber) | Tabela de região por hora |
| `prever_demanda` | Prevê a demanda por região e hora, um dia à frente | Tabela de região por hora; início da previsão; semente | Zona, hora, demanda observada e demanda prevista |
| `resolver_exato` | Calcula o melhor preço com Pyomo ou PuLP e um solver | Região, hora, demanda, oferta | Preço, tempo e status do solver |
| `resolver_metaheuristica` | Calcula o melhor preço com algoritmo genético (DEAP) ou Simulated Annealing | Região, hora, demanda, oferta, parâmetros e semente | Preço, tempo e curva de convergência |
| `comparar` | Compara os dois métodos | Instância e resultados dos dois | Diferença de objetivo, de preço e de tempo |
| `executar_impacto` (`pipeline`) | Pipeline da etapa 4: decide o preço por dia e cenário e avalia com a demanda real | Tabela de região por hora; dias; número de zonas | Uma linha por dia, cenário e método |
| `medir_recursos`, `sensibilidade`, `explorar_intensificar` (`analise`) | Etapa 5 | Instância | Tempo, CPU, memória, sensibilidade e curvas |
| `simular` (`simulador`) | O que o simulador calcula | Demanda, oferta, tarifa de referência | Preço dos dois métodos ou o motivo da falha |

## O que nunca muda sem aviso

- Os nomes e os campos devolvidos acima, que o simulador usa. Mudar um deles é uma decisão a registrar.

## O que fica de fora

- Linha de comando e serviço na internet: não fazem parte da primeira versão.
