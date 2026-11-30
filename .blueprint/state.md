---
blueprint_state: 1
project: precificacao-dinamica
starting_point: start
document_language: pt-BR
developers: 1
documents_at: docs/
tasks_at: docs/plan.md
memory: journal
observability: journal
updated: 2026-10-19T12:00:00Z
updated_by: Claude Code
---

# Project state

## Project kind

| Fact | Value | Known how |
|---|---|---|
| has-screens | yes | deduced |
| stores-data | yes | deduced |
| holds-personal-data | no | deduced |
| used-by-command-or-code | yes | deduced |
| calls-a-model | yes | deduced |

Deduced: projeto acadêmico em Python (otimização matemática e metaheurísticas) que, na A2, integra um modelo de Machine Learning a dados reais de corridas já registradas, com um simulador interativo para apresentar os resultados.

## Criteria the person declared

- Projeto individual (uma pessoa desenvolve).
- Prazos: A1 em 19/10/2026 (etapas 1 a 3) e A2 em 07/12/2026 (etapas 4 e 5).
- O roteiro da disciplina exige Python com Pyomo ou PuLP e solvers CBC, Ipopt ou Couenne, mais uma metaheurística (DEAP/Algoritmo Genético ou Simulated Annealing).
- A A2 exige um pipeline real de dados, com o impacto da otimização na performance preditiva ou operacional.
- O tema precisa ser precificação dinâmica, inspirado em como o Uber usa otimização para ajustar preços em tempo real.
- Só dados já registrados, sem garantia de dados em tempo real.
- Entrega: notebook com relatório mais simulador interativo, como proposto.
- Sucesso: a metaheurística chega perto do preço ótimo do solver exato, e o modelo de ML melhora a previsão de demanda.
- Simulador em uma tela só, com controles à esquerda e resultados à direita; demanda corrigível na mão; o sistema roda como notebooks e funções em Python, na ordem das etapas do roteiro.
- Computador da autora: Intel i5, 16 GB de memória, 512 GB de disco, placa de vídeo RTX 3050. Sistema operacional não dito.
- Seguir todas as recomendações de stack: Pyomo, Streamlit, rodar no computador dela; algoritmo genético com DEAP.

## Steps

| Step | Situation | Main questions |
|---|---|---|
| system-description | closed | 4 of 4 |
| requirements | closed | 3 of 3 |
| modeling | closed | 4 of 4 |
| architecture | closed | 2 of 2 |
| plan | closed | 1 of 1 |
| phase-1 (A1) | built | tarefas 1.1 a 1.6 |

## Documents

| Document | Situation | Where |
|---|---|---|
| system-description | ready | docs/system-description.md |
| requirements | ready | docs/requirements.md |
| research | ready | docs/research.md |
| architecture | ready | docs/architecture.md |
| decisions | ready | docs/decisions.md |
| plan | ready | docs/plan.md |
| use-cases | ready | docs/use-cases.md |
| wireframes | ready | docs/wireframes.md |
| interface-contract | ready | docs/interface-contract.md |
| ai-features | ready | docs/ai-features.md |
| data-model | ready | docs/data-model.md |
| test-plan | ready | docs/test-plan.md |

## Main questions

### system-description

- [x] Que problema o sistema resolve, e para quem
- [x] O que a pessoa quer conseguir com ele
- [x] Como ele chega a quem usa
- [x] O que fica fora da primeira versão

### requirements

- [x] O que cada tipo de usuário precisa conseguir fazer
- [x] O que limita o projeto: verba, prazo, lei, o que já é usado
- [x] Como saber que deu certo

### modeling

- [x] As jornadas que não podem dar errado
- [x] Quais são as telas principais
- [x] Quais comandos ou chamadas o sistema oferece
- [x] O que o modelo faz no produto, e o que o produto faz quando ele erra

### architecture

- [x] Stack
- [x] Onde roda

### plan

- [x] O que vem primeiro

## Refinement questions left for later

- [x] requirements: "perto" do ótimo exato é até 1% (D-009); "melhorar a previsão" está em D-008.

## Answers

### system-description · Tema e contexto

Projeto avaliativo da disciplina Otimização Aplicada à Ciência de Dados (Prof. Danilo Silva, CEUB), que vale as menções A1 e A2. O roteiro está no PDF anexado, com cinco etapas: formulação matemática formal, resolução exata com solvers, metaheurística, integração com Machine Learning em pipeline real e análise comparativa. O trabalho deve envolver precificação dinâmica, para entender como o Uber usa otimização para ajustar preços em tempo real. Idioma dos documentos: português. Pasta do projeto: precificacao-dinamica.

### system-description · Problema, quem usa e entrega

O projeto é individual. O sistema precisa descobrir qual seria o melhor preço para uma determinada região, de acordo com o horário, a demanda e a oferta (deduzido: quem usa é a plataforma, na decisão de preço). Sobre a forma de apresentar, a pessoa pediu uma sugestão e citou um simulador como ideia. Assumido a partir disso: notebook Python com relatório, mais um simulador interativo em cima do mesmo modelo.

### system-description · Escopo e dados

A pessoa não sabe se haverá dados em tempo real; só haverá dados já registrados. Aceitou a entrega proposta (notebook com relatório e simulador). Pediu para pesquisar os registros públicos de corridas da cidade de Nova York: a pesquisa recomendou o conjunto de alto volume (HVFHV), filtrado para o Uber, e está em docs/research.md.

### requirements · Limites

Tomado como respondido a partir do que já foi dito: prazos de 19/10 e 07/12, ferramentas do roteiro da disciplina e dados reais já registrados. Limite de custo ou de máquina não foi dito.

### requirements · O que o simulador faz e como saber que deu certo

No simulador, quem decide o preço precisa conseguir escolher região e horário, mudar a demanda e a oferta, ver o preço recomendado pelo solver exato e pela metaheurística, e ver como o preço reage a cada mudança. Deu certo se a metaheurística chega perto do preço ótimo do solver exato e se o modelo de ML melhora a previsão de demanda. Tomado como respondido de modelagem, a partir disso: a jornada principal é a do simulador (escolher região e horário, mudar demanda e oferta, comparar os dois preços, ver a reação do preço). O papel do ML, a partir do que a pessoa disse: prever a demanda.

### modeling · Tela, erro da previsão e execução

A pessoa confirmou as três propostas: uma tela só de simulador, com os controles à esquerda (região, horário, demanda, oferta) e os resultados à direita (preço do solver exato, preço da metaheurística e gráfico da reação do preço); quando a previsão de demanda errar, o simulador deixa corrigir a demanda na mão e mostra o efeito no preço; o sistema roda como notebooks e funções em Python, na ordem das etapas do roteiro (carregar os dados, prever a demanda, resolver pelo solver exato, resolver pela metaheurística e comparar).

### architecture · Stack e onde roda

A pessoa seguiu todas as recomendações: Pyomo (D-001), Streamlit (D-002) e rodar no computador dela (D-003). O algoritmo genético com DEAP foi decidido pelo agente por ser pequeno e aceito junto. Computador: Intel i5, 512 GB, 16 GB de memória, placa de vídeo RTX 3050.

### plan · O que vem primeiro

Tomado como respondido a partir do roteiro da disciplina e das entregas já ditas: a fase 1 cobre a A1 (etapas 1 a 3) e a fase 2 cobre a A2 (etapas 4 e 5), com a formulação matemática como primeira tarefa. Projeto individual, então não há divisão de quem faz o quê.

### plan · Tarefa 1.1, objetivo do preço

A pessoa pediu que o objetivo reproduzisse o jeito do Uber. A pesquisa (docs/research.md) recomendou maximizar a receita da plataforma sujeita à saúde do mercado, e a pessoa aceitou ("sigo a recomendação"), registrado como D-004. Em seguida foi escrito o rascunho da formulação em docs/formulacao-matematica.md, com escolhas de modelagem do agente a revisar: demanda e oferta com elasticidade constante, oferta de referência como percentil alto das corridas por hora na zona, e valores iniciais dos parâmetros.

## Decisions

- D-001 · Pyomo como framework do modelo exato · decided
- D-002 · Streamlit como ferramenta do simulador · decided
- D-003 · O sistema roda no computador da autora · decided
- D-004 · Objetivo do preço: receita sujeita à saúde do mercado · decided
- D-005 · Recorte da A1 e solver de referência no dia inteiro · proposed (agente)
- D-006 · Valores iniciais da formulação e critério de 1% · proposed (agente)
- D-007 · Ipopt como único solver do relatório da A1 · decided
- D-008 · Referência e métricas da previsão de demanda · decided
- D-009 · "Perto do ótimo" é até 1% · decided
- D-010 · Floresta aleatória, previsão um dia à frente · proposed (agente)

## Open points

- Base de dados: o conjunto HVFHV da TLC (Uber) foi usado e baixado em 2026-10-19 (agosto de 2026); a pessoa autorizou o download.
- Quanto é "perto" do ótimo: até 1% (D-009). "Melhorar a previsão": decidido em 2026-11-25 (D-008).
- Solvers (Ipopt, CBC, Couenne) reinstalados em 2026-11-25 com `idaes get-extensions`; os 17 testes passam.
- O roteiro v3 (A1_A2) traz a Etapa 6 (apresentação e visualização), que o plano ainda não cobre.
- A pasta do projeto passou para `C:\Users\lanna\projetos\precificacao-dinamica` em 2026-11-25.
- Tarefa 1.1: a pessoa ainda não revisou o rascunho da formulação; foi usado sem alteração (D-006).
- D-005 (recorte do dia e solver de referência) e D-006 (valores iniciais) são propostas do agente, a confirmar.
- Nomes das funções do contrato de interface: `carregar_dados`, `resolver_exato`, `resolver_metaheuristica`, `comparar` existem; `resolver_exato` e `resolver_metaheuristica` recebem uma `Instancia` (zonas × horas) em vez de região, hora, demanda e oferta soltas; `prever_demanda` é da A2. Ajustar `interface-contract.md` na A2.
- Sistema operacional do computador: Windows 11 (registrado).

## Next question

Tarefa 2.1 (previsão de demanda) construída em 2026-11-25, à espera da conferência da autora (D-010 a confirmar). Depois: tarefa 2.2, integração com a otimização. Para a 2.2: usar um dia da semana de teste (25 a 31/08), e lembrar que a oferta de referência usa o mês inteiro. Entrega da A2 em 07/12/2026.
