# Dados

**Fase:** 1 · A1 (19/10) · **Situação:** pronta (2026-10-19)

## O que faz

Baixa um mês de corridas (`fhvhv_tripdata_AAAA-MM.parquet`) e a tabela de zonas da TLC para `dados/`, e escreve `carregar_dados`: lê só as colunas necessárias, filtra o Uber (`HV0003`) e agrupa por zona e hora, gerando a tabela de região por hora.

## O que não faz

Não prevê demanda (fase 2) e não resolve nenhum problema de preço.

## Pronta quando

- [x] O mês de dados foi escolhido e o arquivo está em `dados/`. (agosto de 2026, 502 392 134 bytes, baixado em 2026-10-19 com a autorização da autora)
- [x] As colunas do arquivo batem com o dicionário de dados da TLC (T-002). (25 colunas)
- [x] O tamanho e o número de linhas do arquivo estão anotados. (502 MB; 20 493 480 corridas de todas as empresas)
- [x] O carregamento cabe nos 16 GB de memória, com a memória medida (T-003). (pico de cerca de 0,8 GB, cerca de 5 s)
- [x] A tabela de região por hora tem uma linha por zona e hora, com demanda, oferta aproximada, preço por milha e por minuto e espera média.
- [x] A fonte dos dados está citada.

## Decisões de implementação (pequenas, ver `docs/data-model.md`)

- A hora vem de `request_datetime` (a hora em que o passageiro pediu), a zona de `PULocationID`.
- A grade é completa: toda zona tem as 744 horas do mês, e a hora sem corrida tem demanda 0 e usa a tarifa média da zona.
- Zonas cujo 90º percentil de corridas por hora é 0 (zonas sem movimento) saem, porque a oferta precisa ser maior que zero. Sobram 257 zonas.
- Corridas com tarifa, distância ou duração não positivas, ou com embarque antes do pedido, são descartadas.

## Vem de

NFR-02, `data-model.md`, `research.md`, D-003, T-002, T-003.

## Como testar

`.venv/Scripts/python -m pytest tests/test_dados.py`: o teste com um arquivo mínimo confere o filtro do Uber e o agrupamento; os dois testes com o arquivo real conferem as colunas (T-002) e a unicidade por zona e hora. No notebook, a seção "Dados" mostra o tamanho do arquivo, o tempo, a memória de pico e as primeiras linhas da tabela.
