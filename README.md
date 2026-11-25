# Precificação dinâmica

Sistema em Python que encontra o melhor multiplicador de preço de corrida por zona e hora, resolvido por um método exato
(Pyomo com CBC, Ipopt e Couenne) e por uma metaheurística (algoritmo genético com DEAP), sobre registros públicos de
corridas do Uber em Nova York (TLC). Projeto da disciplina Otimização Aplicada à Ciência de Dados (CEUB).

**Situação:** A1 (19/10/2026) entregue: formulação, modelo exato e metaheurística. A2 (07/12/2026): previsão de demanda
por ML, simulador e comparação completa, ainda por fazer. Ver `docs/plan.md` e `.blueprint/state.md`.

## Entrega da A1

- **Relatório e notebook:** `notebooks/A1_precificacao_dinamica.ipynb` (versão para ler sem rodar: `notebooks/A1_precificacao_dinamica.html`).
- **Formulação em texto:** `docs/formulacao-matematica.md`.

## Como rodar (Windows, Python 3.10 ou mais novo)

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -e . pyomo deap pandas pyarrow numpy scikit-learn matplotlib psutil pytest jupyter idaes-pse streamlit
.venv/Scripts/idaes get-extensions          # baixa CBC, Ipopt e Couenne
```

Dados (não vão para o controle de versão): colocar em `dados/`

- `fhvhv_tripdata_2026-08.parquet` (cerca de 500 MB): <https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_2026-08.parquet>
- `taxi_zone_lookup.csv`: <https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv>

Testar e rodar:

```bash
.venv/Scripts/python -m pytest                 # 17 testes, cerca de 10 s
cd notebooks && ../.venv/Scripts/python -m jupyter lab   # abrir A1_precificacao_dinamica.ipynb e "Run All" (cerca de 6 min)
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
src/precificacao/   parametros, dados, avaliacao, modelo_exato, metaheuristica, comparar
notebooks/          relatório da A1
tests/              17 testes automatizados
docs/               documentação (Blueprint): requisitos, modelagem, decisões, plano e especificações
dados/              arquivos da TLC (fora do controle de versão)
resultados/         tabela de região por hora e figuras
```

## Fonte dos dados

NYC Taxi & Limousine Commission, *TLC Trip Record Data*, High Volume For-Hire Vehicle:
<https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page>. Os dados não identificam passageiros nem motoristas.
