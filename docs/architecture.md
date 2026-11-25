# Arquitetura

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** tudo roda no computador da autora, em Python. Uma biblioteca de funções (`src/precificacao`) faz o trabalho; os notebooks chamam essas funções na ordem das etapas do roteiro, e o simulador em Streamlit chama as mesmas funções. O que se deve saber antes de mudar algo: o simulador e os notebooks dependem dos nomes das funções do contrato de interface.

## Visão geral

```
Arquivos TLC (Parquet) --> carregar_dados --> tabela região x hora
                                                  |
                                   prever_demanda (ML, A2)
                                                  |
                              +-------------------+-------------------+
                              |                                       |
                       resolver_exato                     resolver_metaheuristica
                   (Pyomo + CBC/Ipopt/Couenne)                  (DEAP, algoritmo genético)
                              |                                       |
                              +-------------------+-------------------+
                                                  |
                                              comparar
                                                  |
                                  notebooks (relatório)  e  simulador (Streamlit)
```

Os notebooks e o simulador usam as mesmas funções, então o preço mostrado no relatório e no simulador vem do mesmo código.

## As partes

| Parte | Onde roda | O que faz |
|---|---|---|
| Biblioteca `src/precificacao` | Computador da autora, Python 3.10 ou mais novo | Carrega dados, prevê demanda, resolve pelos dois métodos e compara |
| Pyomo com CBC, Ipopt e Couenne | Computador da autora | Modelo exato e solvers do roteiro |
| DEAP | Computador da autora | Algoritmo genético da metaheurística |
| Modelo de ML (A2) | Computador da autora | Previsão de demanda por região e hora; o modelo será escolhido na A2 |
| Notebooks | Computador da autora | Uma etapa do roteiro por notebook, com o relatório |
| Simulador (Streamlit) | Computador da autora, com um comando | Tela única de simulação (A2) |

## Como o código é organizado (proposto)

```
precificacao-dinamica/
  docs/               documentos do projeto
  dados/              arquivos de corridas baixados e tabela de zonas (não versionados)
  notebooks/          um notebook por etapa do roteiro
  src/precificacao/   funções: carregar_dados, prever_demanda, resolver_exato,
                      resolver_metaheuristica, comparar
  app/                simulador em Streamlit
  resultados/         saídas das execuções: preços, tempos, convergência
  tests/              testes das funções
```

A regra que organiza: a lógica fica em `src/precificacao`; notebooks e simulador só chamam as funções.

## Dados

| O que é guardado | O que tem | Dado pessoal |
|---|---|---|
| `dados/` (Parquet e CSV) | Corridas mensais da TLC e tabela de zonas | Não |
| `resultados/` | Preços, tempos e convergência de cada cenário | Não |

O detalhe dos campos está em `data-model.md`.

## Fluxos principais

### Pipeline (UC-02)

1. Baixar os arquivos mensais e a tabela de zonas para `dados/`.
2. `carregar_dados`: ler só as colunas necessárias, filtrar o Uber e agrupar por zona e hora.
3. `prever_demanda`: prever a demanda (A2).
4. `resolver_exato` e `resolver_metaheuristica`: calcular o preço pelos dois métodos.
5. `comparar`: diferença de preço, tempo, memória, convergência e sensibilidade.

### Simulador (UC-01)

1. A pessoa escolhe região e horário; o simulador preenche demanda e oferta.
2. A pessoa muda os valores.
3. O simulador chama os dois métodos e mostra os preços e o gráfico.

## Segurança e privacidade

- Não há dados pessoais: a base não identifica passageiros nem motoristas.
- Não há chaves, senhas nem serviços pagos.
- Os dados vêm de registros públicos da TLC; a fonte é citada no relatório.

## Decisões por trás

- D-001 · Pyomo como framework do modelo exato
- D-002 · Streamlit como ferramenta do simulador
- D-003 · O sistema roda no computador da autora
- Decidido pelo agente e aceito pela pessoa: algoritmo genético com DEAP como metaheurística.

## Pontos em aberto

| Nº | Ponto | Depende de |
|---|---|---|
| 1 | Confirmar o conjunto de dados HVFHV da TLC (filtro Uber) | A pessoa |
| 2 | Modelo de ML da previsão de demanda | Início da A2 |
| 3 | Nomes das funções e a árvore de pastas são propostos | Construção da A1 |
| 4 | Sistema operacional do computador | A pessoa (T-001) |
