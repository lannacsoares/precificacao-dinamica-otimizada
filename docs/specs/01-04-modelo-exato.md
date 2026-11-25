# Modelo exato

**Fase:** 1 · A1 (19/10) · **Situação:** pronta (2026-10-19)

## O que faz

Implementa em Pyomo a formulação da tarefa 1.1 e escreve `resolver_exato`: resolve o modelo com o solver adequado à classe do problema (CBC, Ipopt ou Couenne) e devolve o preço, o tempo e o status do solver. É a Etapa 2 do roteiro.

## O que não faz

Não implementa a metaheurística e não usa previsão de demanda de ML (tarefa 2.2).

## Pronta quando

- [x] O modelo em Pyomo reproduz a formulação escrita. (`src/precificacao/modelo_exato.py`: P e P-NL com as restrições R1 a R5; P-L com L1 a L6)
- [x] O solver escolhido é o adequado à classe do problema, e o motivo está dito. (MINLP → Couenne, NLP → Ipopt, MILP → CBC; ver abaixo)
- [x] `resolver_exato` devolve preço, tempo e status.
- [x] Um caso pequeno foi conferido à mão e dá o mesmo resultado. (D=300, S=100, p=20 → x=131, m=1,7374; teste `test_caso_pequeno_conferido_a_mao`)
- [x] O resultado é reproduzível: rodar de novo dá o mesmo preço. (teste `test_resultado_exato_e_reproduzivel`)

## Como ficou a escolha do solver (ver D-007: o relatório usa só o Ipopt)

`resolver_exato(instancia, classe)`: `"MINLP"` (padrão, Couenne, o problema completo), `"NL"` (Ipopt) e `"L"` (CBC).
**Limite medido:** o Couenne resolve uma zona em 1 a 4 horas em menos de 1 s, 6 horas em 50 a 140 s (conforme a carga da máquina), e estoura 30 s com 8 horas.
O dia inteiro (10 zonas × 24 h) só é tratável com Ipopt e CBC. Por isso o exato de referência no dia inteiro é Ipopt + CBC, e o Couenne confere
o modelo completo em janelas curtas. O tempo limite é imposto pelo Pyomo (`timelimit`), porque a opção interna do Couenne não é respeitada.

## Vem de

FR-07, FR-03, NFR-03, D-001, tarefas 1.1, 1.2 e 1.3.

## Como testar

`.venv/Scripts/python -m pytest tests/test_modelo.py`. Aparecem aprovados: o caso à mão, o T-005 (solver contra a fórmula, 5 pares de demanda/oferta × 3 solvers), a reprodutibilidade e o caso com suavização ativa.
No notebook, seções 2.1 a 2.5.
