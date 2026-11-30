# Precificação dinâmica para corridas por aplicativo

**Qual preço cobrar em cada região e horário?** Este projeto prevê a demanda com Machine Learning, decide o
multiplicador de preço com otimização (solver exato e algoritmo genético) e mede o efeito da decisão sobre dados reais
de corridas do Uber em Nova York.

Projeto avaliativo da disciplina **Otimização Aplicada à Ciência de Dados** (CEUB).

![Simulador: preço recomendado pelo solver exato e pela metaheurística, e como ele reage à demanda](docs/img/dashboard.png)

## Sumário

- [Resultados](#resultados)
- [Como funciona](#como-funciona)
- [Como rodar](#como-rodar)
- [Etapas do projeto](#etapas-do-projeto)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Limitações](#limitações)

## Resultados

Semana de teste de 25 a 31/08/2026, 10 zonas mais movimentadas.

> Os ganhos são **simulados dentro do modelo**: a reação da demanda ao preço é assumida, não estimada dos dados.

### Previsão de demanda

| Método (todas as zonas) | MAE (corridas por hora) | WAPE |
|---|---|---|
| Referência: mesma hora da semana anterior | 12,52 | 16,4% |
| Floresta aleatória, um dia à frente | **10,47** | **13,7%** |

### Impacto da decisão de preço

Ganho sobre não otimizar (preço normal), com o solver exato:

| Demanda usada para decidir | Objetivo | Receita | Corridas atendidas |
|---|---|---|---|
| Previsão simples | +17,7% | +4,8% | +20,2% |
| Previsão do ML | +17,2% | +4,7% | +20,8% |
| Demanda real (melhor caso, impossível de saber antes) | +33,4% | +9,5% | +24,0% |

![Objetivo, receita e fila nos quatro cenários](resultados/figuras/impacto_cenarios.png)

- **Otimizar melhora a operação:** mais corridas atendidas e menos da metade da fila excedente.
- **Prever melhor não garantiu decidir melhor:** o ML erra menos, mas na semana ficou um pouco abaixo da previsão
  simples. Essa ordem muda com a elasticidade assumida.

### Solver exato contra algoritmo genético

Instância de 25/08: 10 zonas × 24 horas, 240 preços.

| | Ipopt | Algoritmo genético |
|---|---|---|
| Tempo | 0,08 s | 27,5 s |
| Memória (pico) | cerca de 871 MB | cerca de 867 MB |
| Qualidade | alcança o teto no caso contínuo | 0,097% abaixo do Ipopt |

Nos 21 casos da semana, a diferença ficou entre 0,07% e 0,20%, dentro do limite de 1% definido para o projeto. Entre
três configurações do algoritmo, a que **intensifica** a busca foi melhor que a que explora mais.

![Convergência do algoritmo genético em direção ao solver exato](resultados/figuras/comparacao_convergencia.png)

![Exploração contra intensificação](resultados/figuras/comparacao_exploracao.png)

## Como funciona

```mermaid
flowchart LR
    A["Corridas da TLC<br/>(Uber, agosto de 2026)"] --> B["Tabela por<br/>zona e hora"]
    B --> C["Previsão de demanda<br/>(floresta aleatória)"]
    C --> D["Solver exato<br/>(Pyomo + Ipopt)"]
    C --> E["Algoritmo genético<br/>(DEAP)"]
    D --> F["Comparação, impacto<br/>e dashboard"]
    E --> F
```

O preço de um dia é decidido só com o que se sabe até a véspera e depois avaliado com a demanda que de fato ocorreu.

### O modelo de otimização

Para cada zona `z` e hora `t`, escolher o multiplicador de preço `m` que maximiza a receita menos a penalidade por fila:

```text
max   Σ p·m·x  −  λ · Σ e

x ≤ S · m^η                     atende no máximo a oferta
u = D · m^(−ε) − x              demanda não atendida
u ≤ ρ · S · m^η + e             fila máxima, com folga penalizada
|m(t) − m(t−1)| ≤ Δ             preço sem saltos entre horas
0,8 ≤ m ≤ 3 ;  x inteiro ≥ 0    piso, teto e corridas inteiras
```

`p` é o preço de referência, `x` as corridas atendidas, `D` e `S` a demanda e a oferta de referência, `ε` e `η` as
elasticidades. É um problema inteiro não linear (MINLP). A formulação completa está em
[docs/formulacao-matematica.md](docs/formulacao-matematica.md).

## Como rodar

Requisitos: Python 3.10 ou mais novo. Testado em Windows 11 com Python 3.14.

```bash
git clone https://github.com/lannacsoares/precificacao-dinamica-otimizada.git
cd precificacao-dinamica-otimizada
python -m venv .venv
.venv/Scripts/python -m pip install -e . pyomo deap pandas pyarrow numpy scikit-learn matplotlib psutil pytest jupyter idaes-pse streamlit
.venv/Scripts/idaes get-extensions          # baixa os solvers CBC, Ipopt e Couenne
```

No Linux ou macOS, troque `.venv/Scripts/` por `.venv/bin/`.

### Simulador e dashboard

Não precisa do arquivo grande de dados. No Windows, dê dois cliques em `abrir_dashboard.bat`, que abre
<http://127.0.0.1:8501> apenas no seu computador. Ou pelo terminal:

```bash
.venv/Scripts/python -m streamlit run app/simulador.py
```

- Aba **Simulador:** escolher região, dia e horário, mudar demanda e oferta e comparar o preço dos dois métodos.
- Aba **Resultados:** previsão, impacto, comparação e sensibilidade.

### Dados (para refazer os notebooks)

Baixar para a pasta `dados/`:

- [fhvhv_tripdata_2026-08.parquet](https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_2026-08.parquet) (cerca de 500 MB)
- [taxi_zone_lookup.csv](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) (já incluído no repositório)

```bash
.venv/Scripts/python scripts/rodar_notebook.py notebooks/A2_precificacao_dinamica.ipynb   # cerca de 15 min
.venv/Scripts/python scripts/rodar_notebook.py notebooks/A2_comparacao.ipynb              # cerca de 10 min
```

### Testes

```bash
.venv/Scripts/python -m pytest
```

São 40 testes. Sem o arquivo mensal em `dados/`, os 2 que dependem dele são pulados.

### Uso em código

```python
from precificacao import carregar_dados, montar_instancia, resolver_exato, resolver_metaheuristica, comparar

tabela = carregar_dados("dados/fhvhv_tripdata_2026-08.parquet")   # zona x hora, só Uber
inst = montar_instancia(tabela, "2026-08-15", n_zonas=10)         # um dia, 10 zonas
exato = resolver_exato(inst, classe="NL")                         # "L" CBC, "NL" Ipopt, "MINLP" Couenne
ga = resolver_metaheuristica(inst)                                # algoritmo genético, semente 42
print(comparar(inst, exato, ga))
```

## Etapas do projeto

| Etapa do roteiro | Onde está |
|---|---|
| 1 a 3: formulação, solver exato e metaheurística | [Notebook](notebooks/A1_precificacao_dinamica.ipynb) |
| 4: integração com Machine Learning e impacto | [Notebook](notebooks/A2_precificacao_dinamica.ipynb) |
| 5: análise comparativa e discussão escrita | [Notebook](notebooks/A2_comparacao.ipynb) |
| 6: dashboard e apresentação | [app/simulador.py](app/simulador.py) e [roteiro](docs/roteiro-apresentacao.md) |

Cada notebook tem uma versão `.html` na mesma pasta, que pode ser baixada e lida sem rodar nada.

## Estrutura do repositório

```text
src/precificacao/
  dados.py            carga dos registros da TLC
  previsao.py         previsão de demanda
  parametros.py       parâmetros e instâncias
  modelo_exato.py     modelo em Pyomo
  metaheuristica.py   algoritmo genético em DEAP
  avaliacao.py        objetivo e restrições, igual para os dois métodos
  comparar.py         comparação simples
  pipeline.py         etapa 4: decisão e impacto
  analise.py          etapa 5: recursos, exploração e sensibilidade
  simulador.py        cálculos do simulador
app/                  simulador e dashboard (Streamlit)
notebooks/            relatórios
resultados/           tabelas, métricas e figuras
scripts/              execução dos notebooks
tests/                testes automatizados
docs/                 requisitos, modelagem, decisões, plano e especificações
dados/                arquivos da TLC (o mensal fica fora do controle de versão)
```

**Tecnologias:** Python, Pyomo, Ipopt/CBC/Couenne, DEAP, scikit-learn, pandas, PyArrow, Streamlit, Altair, Matplotlib e pytest.

As decisões de projeto, com o motivo de cada uma, estão em [docs/decisions.md](docs/decisions.md).

## Limitações

- Os ganhos são simulados: elasticidades, piso, teto, suavização, fila máxima e penalidade são valores assumidos. Na
  análise de sensibilidade, apenas a elasticidade da demanda foi variada entre eles, além da demanda e da oferta.
- A base registra corridas que aconteceram: a demanda observada é a atendida, e a oferta é uma aproximação.
- A oferta de referência fica acima da demanda na maioria das horas, por isso o preço otimizado costuma ficar abaixo do
  normal.
- Um mês de dados e uma semana de teste, sem feriados nem outras estações.

## Fonte dos dados

NYC Taxi & Limousine Commission, [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page),
High Volume For-Hire Vehicle. Os dados não identificam passageiros nem motoristas.
