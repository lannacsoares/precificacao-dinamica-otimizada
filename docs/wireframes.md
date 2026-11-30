# Telas

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** a primeira versão tem uma tela só, o simulador. Os controles ficam à esquerda e os resultados à direita. A tela entra junto com a A2.

## As telas

| Tela | Quem vê | O que faz nela | Jornada |
|---|---|---|---|
| Simulador | Quem decide o preço | Escolhe região e horário, muda demanda e oferta, compara os preços e vê a reação | UC-01 |

**Aberta em:** computador. A largura mínima não foi dita.

## Simulador

```
+------------------------------------------------------------------+
| Simulador de preço dinâmico                                      |
+--------------------------+---------------------------------------+
| CONTROLES                | RESULTADOS                            |
|                          |                                       |
| Região   [ lista ]       | Preço recomendado                     |
| Horário  [ seletor ]     |   Solver exato:     $ ____            |
| Demanda  [ controle ]    |   Metaheurística:   $ ____            |
| Oferta   [ controle ]    |   Diferença:        ___ %             |
|                          |                                       |
| [ Restaurar previsão ]   | Como o preço reage                    |
|                          |   [ gráfico: preço x demanda e oferta ]|
+--------------------------+---------------------------------------+
```

| O que tem nela | O que faz |
|---|---|
| Região | Escolhe a região em que o preço é calculado |
| Horário | Escolhe o horário em que o preço é calculado |
| Demanda e oferta | Começam com a previsão do modelo; a pessoa muda os valores na mão e o preço é recalculado |
| Restaurar previsão | Volta demanda e oferta aos valores previstos |
| Preços e diferença | Mostram o preço do solver exato, o da metaheurística e a distância entre os dois |
| Gráfico | Mostra como o preço reage quando a demanda ou a oferta mudam |

**Quando não há nada para mostrar:** aviso de que não há corridas registradas para essa região e esse horário.
**Quando algo dá errado:** mensagem dizendo qual método não chegou a uma solução, com o resultado do outro método.

## Resultados (dashboard, etapa 6)

Segunda aba, só de leitura: erro da previsão, os quatro cenários de impacto, diferença entre os métodos, tempo e memória, convergência e sensibilidade. Lê os arquivos de `resultados/`; se faltarem, avisa qual notebook rodar.

## Como as pessoas se movem entre as telas

Duas abas no alto da página: "Simulador" e "Resultados".

## O que fica de fora

- Telas de login, de várias cidades e de dados em tempo real: não fazem parte da primeira versão.
