# Ambiente e solvers

**Fase:** 1 · A1 (19/10) · **Situação:** pronta (2026-10-19)

## O que faz

Deixa o computador da autora pronto: Python 3.10 ou mais novo, ambiente virtual, as bibliotecas (Pyomo, DEAP, pandas, pyarrow, scikit-learn e Streamlit) e os solvers CBC, Ipopt e Couenne instalados com `idaes get-extensions`.

## O que não faz

Não carrega dados de corridas e não escreve o modelo do problema.

## Pronta quando

- [x] O ambiente virtual existe e as bibliotecas instalam sem erro. (`.venv`, Python 3.14.4; Pyomo 6.10.1, DEAP 1.4.4, pandas 3.0.6, pyarrow 26.0.0, scikit-learn 1.9.1, Streamlit 1.66.0, idaes-pse 2.13.0)
- [x] O Pyomo resolve um modelo pequeno linear com o CBC.
- [x] O Pyomo resolve um modelo pequeno não linear contínuo com o Ipopt.
- [x] O Pyomo resolve um modelo pequeno inteiro não linear com o Couenne.
- [x] O sistema operacional do computador está registrado: **Windows 11 Home**, Intel i5, 16 GB.

## Vem de

FR-07, NFR-01, D-001, D-003, T-001.

## Como testar

Rodar `.venv/Scripts/python -m pytest tests/test_modelo.py -k T005`. Os três solvers aparecem funcionando na tabela da seção 2.2 do notebook. Os binários ficam em `C:\Users\<usuário>\AppData\Local\idaes\bin` (`idaes bin-directory`); o código os acha sozinho, ou pela variável de ambiente `IDAES_BIN`.
