# Comparação entre os métodos

**Fase:** 2 · A2 (07/12) · **Situação:** pronta para a autora conferir (2026-11-30)

## O que faz

Escreve `comparar` e a análise crítica que compara a solução ótima exata (ou seus limitantes) com a da metaheurística: tempo de execução (CPU e memória), convergência, equilíbrio entre explorar e intensificar, e análise de sensibilidade. É a Etapa 5 do roteiro.

## O que não faz

Não constrói o simulador (tarefa 2.3) nem treina o modelo de ML.

## Partes (aprovadas pela autora em 2026-11-30)

- Tempo total, tempo de CPU e pico de memória dos dois métodos, contando o processo do Ipopt.
- Curva de convergência do algoritmo genético, com a linha do resultado exato.
- Explorar contra intensificar: três configurações do algoritmo, cada uma com três sementes.
- Sensibilidade: demanda e oferta 20% para mais e para menos, elasticidade e preço por hora.
- Limitante: o Ipopt garante só um ótimo local, então calcula-se também um teto sem a regra de suavização.
- Texto crítico, dizendo se a diferença ficou em até 1% (D-009).

## Pronta quando

- [x] Tempo de CPU e uso de memória dos dois métodos estão medidos.
- [x] As curvas de convergência da metaheurística estão apresentadas.
- [x] A discussão sobre explorar e intensificar está escrita, com parâmetros variados.
- [x] A análise de sensibilidade varia demanda, oferta, elasticidade e horário.
- [x] O teto sem suavização está calculado e comparado com os dois métodos.
- [x] Quanto a metaheurística chega perto do ótimo exato está dito, com o limite definido pela pessoa.

## Vem de

FR-10, NFR-03, roteiro da A2 (etapa 5), tarefas 1.4 e 1.5.

## Como testar

Abrir `notebooks/A2_comparacao.html`: diferença do algoritmo genético para o Ipopt de 0,097%, tempos de cerca de 0,08 s e 27 s, três configurações de exploração e intensificação, sensibilidade e a discussão no fim.
