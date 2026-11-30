# Simulador e dashboard

**Fase:** 2 · A2 (07/12) · **Situação:** pronta para a autora conferir (2026-11-30)

## O que faz

Constrói um aplicativo em Streamlit com duas abas (aprovado pela autora em 2026-11-30, Etapa 6 do roteiro):

- **Simulador**, como em `wireframes.md`: controles à esquerda (região, horário, demanda, oferta) e resultados à direita (preço do solver exato, preço da metaheurística, diferença e gráfico de como o preço reage).
- **Resultados**: erro da previsão, os quatro cenários de impacto, diferença entre os métodos, tempo, memória, convergência e sensibilidade, a partir dos arquivos de `resultados/`.

Inclui um roteiro de uma página para a apresentação, que é opcional no roteiro da disciplina.

## O que não faz

Não usa dados em tempo real, não tem login e não trata várias cidades.

## Pronta quando

- [x] A pessoa escolhe região e horário, e demanda e oferta vêm preenchidas com a previsão.
- [x] A pessoa muda demanda e oferta, e o preço é recalculado.
- [x] Os preços dos dois métodos e a diferença aparecem lado a lado.
- [x] O gráfico mostra como o preço reage às mudanças.
- [x] Os avisos de "sem dados" e de "método sem solução" aparecem como previsto.
- [x] O tempo de resposta é aceitável (T-004).
- [x] A aba "Resultados" mostra as métricas e os objetivos do projeto para a base usada.
- [x] O roteiro de apresentação está escrito.

## Vem de

FR-11, FR-01 a FR-05, `wireframes.md`, `use-cases.md` (UC-01), D-002, T-004.

## Como testar

Rodar `.venv\Scripts\python -m streamlit run app/simulador.py`. Com LaGuardia, 25/08, 18 h, aparecem US$ 55,89 (solver) e US$ 55,94 (metaheurística). Mudar a demanda recalcula; "Restaurar previsão" volta. A aba "Resultados" mostra as três partes preenchidas. Roteiro: `docs/roteiro-apresentacao.md`.
