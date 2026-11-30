# Precificação dinâmica

Sistema em Python que encontra o melhor multiplicador de preço de corrida por zona e hora, resolvido por um método exato
(Pyomo) e por uma metaheurística (algoritmo genético com DEAP), com previsão de demanda por Machine Learning, sobre
registros públicos de corridas do Uber em Nova York (TLC). Projeto da disciplina Otimização Aplicada à Ciência de
Dados (CEUB).

## Entregas

| Etapa do roteiro | Onde está |
|---|---|
| 1 a 3 (A1): formulação, solver exato, metaheurística | `notebooks/A1_precificacao_dinamica.ipynb` e `.html`; `docs/formulacao-matematica.md` |
| 4: integração com Machine Learning e impacto | `notebooks/A2_precificacao_dinamica.ipynb` e `.html` |
| 5: análise comparativa e discussão escrita | `notebooks/A2_comparacao.ipynb` e `.html` |
| 6: dashboard e apresentação | `app/simulador.py`; `docs/roteiro-apresentacao.md` |

Os arquivos `.html` podem ser lidos sem rodar nada.

## Como rodar (Windows, Python 3.10 ou mais novo)

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -e . pyomo deap pandas pyarrow numpy scikit-learn matplotlib psutil pytest jupyter idaes-pse streamlit
.venv/Scripts/idaes get-extensions          # baixa CBC, Ipopt e Couenne
```

Dados (não vão para o controle de versão): colocar em `dados/`

- `fhvhv_tripdata_2026-08.parquet` (cerca de 500 MB): <https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_2026-08.parquet>
- `taxi_zone_lookup.csv`: <https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv>

Simulador e dashboard (não precisa do arquivo grande):

```bash
.venv/Scripts/python -m streamlit run app/simulador.py
```

Testes:

```bash
.venv/Scripts/python -m pytest
```

Refazer os notebooks (o da Etapa 4 leva cerca de 15 min; o da comparação, cerca de 10 min):

```bash
.venv/Scripts/python scripts/rodar_notebook.py notebooks/A2_precificacao_dinamica.ipynb
.venv/Scripts/python scripts/rodar_notebook.py notebooks/A2_comparacao.ipynb
```

## Uso em código

```python
from precificacao import carregar_dados, montar_instancia, resolver_exato, resolver_metaheuristica, comparar

tabela = carregar_dados("dados/fhvhv_tripdata_2026-08.parquet")        # zona x hora, só Uber
inst = montar_instancia(tabela, "2026-08-15", n_zonas=10)                # um dia, 10 zonas
exato = resolver_exato(inst, classe="NL")                                # "L" CBC, "NL" Ipopt, "MINLP" Couenne
ga = resolver_metaheuristica(inst)                                       # algoritmo genético, semente 42
print(comparar(inst, exato, ga))
```

## Estrutura

```
src/precificacao/   dados, previsao, parametros, avaliacao, modelo_exato, metaheuristica,
                    comparar, pipeline (etapa 4), analise (etapa 5), simulador
app/                simulador e dashboard em Streamlit
notebooks/          relatórios
scripts/            execução dos notebooks
tests/              testes automatizados
docs/               documentação (Blueprint): requisitos, modelagem, decisões, plano e especificações
dados/              arquivos da TLC (fora do controle de versão)
resultados/         tabelas, métricas e figuras
```

## Limite principal

Os ganhos da otimização são **simulados dentro do modelo**: a reação da demanda ao preço é uma elasticidade assumida,
não estimada dos dados.

## Fonte dos dados

NYC Taxi & Limousine Commission, *TLC Trip Record Data*, High Volume For-Hire Vehicle:
<https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page>. Os dados não identificam passageiros nem motoristas.
