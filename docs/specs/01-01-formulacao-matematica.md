# Formulação matemática

**Fase:** 1 · A1 (19/10) · **Situação:** pronta para a A1 com o rascunho 0.1, revisão da autora pendente (D-006)

## O que faz

Escreve a formulação formal do problema de preço por região e horário: conjunto de dados, índices, conjuntos, parâmetros fixos, variáveis de decisão (contínuas, inteiras e binárias), função objetivo e restrições de igualdade e de desigualdade. É a Etapa 1 do roteiro.

## O que não faz

Não implementa o modelo em código (tarefa 1.4) e não escolhe o solver.

## Pronta quando

- [x] O conjunto de dados está descrito com os campos usados: zona, hora, preço de referência, demanda e oferta de referência.
- [x] Índices, conjuntos e parâmetros fixos estão definidos.
- [x] As variáveis de decisão estão listadas, com seu tipo.
- [x] A função objetivo está escrita de forma matemática.
- [x] As restrições de igualdade e de desigualdade estão escritas, incluindo o equilíbrio entre demanda e oferta.
- [x] A classe do problema (linear, não linear contínuo ou inteiro não linear) está dita, porque ela decide o solver.
- [x] O objetivo do preço foi decidido (D-004).
- [ ] A pessoa revisou como a demanda reage ao preço (elasticidade constante), a oferta de referência (percentil alto das corridas por hora) e os valores iniciais dos parâmetros. **Pendente:** o rascunho 0.1 foi usado sem alteração para cumprir o prazo da A1 (D-006); se a revisão mudar algum valor, basta editar `Parametros` em `src/precificacao/parametros.py` e rodar o notebook de novo.

## Vem de

FR-06, `system-description.md`, `data-model.md`, D-001, D-004.

## Como testar

Ler `docs/formulacao-matematica.md` e conferir, seção por seção, que cada item da lista acima está lá. A fórmula da seção 9 foi conferida contra os três solvers (T-005, `tests/test_modelo.py` e seção 2.2 do notebook). A formulação também está escrita, com LaTeX, na Etapa 1 do notebook.
