# Plano de testes

**Projeto:** precificacao-dinamica · **Versão:** 0.1 · **Data:** 2026-10-14

> **Em resumo:** cinco itens a verificar, todos feitos: T-001, T-002, T-003 e T-005 em 2026-10-19, T-004 em 2026-11-30. Os limites de "perto do ótimo" e de "melhorar a previsão" estão em D-009 e D-008.

## A verificar

| # | O que verificar | Vem de | Como | Situação |
|---|---|---|---|---|
| T-001 | O Pyomo chama CBC, Ipopt e Couenne com os binários do `idaes get-extensions` no computador da autora | D-001, D-003 | Instalar e resolver um modelo pequeno com cada solver | **feito** (2026-10-19): CBC, Ipopt e Couenne funcionam no Windows 11 com Python 3.14 |
| T-002 | As colunas dos arquivos baixados batem com o dicionário de dados da TLC | `research.md` | Baixar um mês de `fhvhv_tripdata` e listar as colunas | **feito**: 25 colunas, 20 493 480 corridas, 502 MB |
| T-003 | 16 GB de memória bastam para carregar um mês de dados lendo só as colunas necessárias e filtrando o Uber; tamanho e número de linhas dos arquivos | D-003, `research.md` | Baixar um mês, ler com o filtro e medir a memória | **feito**: pico de cerca de 0,8 GB, cerca de 5 s |
| T-004 | O simulador responde em tempo aceitável ao mudar demanda e oferta | D-002 | Rodar o simulador com um cenário e medir o tempo de resposta | **feito** (2026-11-30): o cálculo dos dois métodos leva cerca de 0,14 s (máximo 0,15 s em 8 cenários) |
| T-005 | Para uma zona e uma hora isoladas, o preço ótimo do solver bate com a fórmula de equilíbrio da seção 9 de `formulacao-matematica.md` | D-004 | Resolver o modelo para vários valores de demanda e oferta e comparar com a fórmula | **feito**: CBC, Ipopt e Couenne batem com a fórmula (testes e notebook 2.2) |

**Limites definidos em 2026-11-25:** "perto do ótimo" é diferença de até 1% (D-009); "melhorar a previsão" é MAE e WAPE menores que os da referência "mesma zona e hora da semana anterior" (D-008).
