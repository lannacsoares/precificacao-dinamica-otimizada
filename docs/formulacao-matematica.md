# Formulação matemática

**Projeto:** precificacao-dinamica · **Tarefa:** 1.1 · **Versão:** 0.1 (rascunho para revisão) · **Data:** 2026-10-14

> **Em resumo:** para cada zona e hora, o modelo escolhe um multiplicador de preço que maximiza a receita da plataforma, mantendo o mercado saudável: as corridas atendidas não passam da oferta de motoristas, a fila de demanda não atendida fica abaixo de um limite, e o preço não pula demais de uma hora para a outra. A demanda cai e a oferta sobe quando o preço sobe. O mesmo modelo gera três versões, uma para cada solver do roteiro.

## 1. O problema

Uma plataforma de corridas decide, a cada hora e em cada zona, quanto cobrar em relação ao preço de referência. Preço alto demais afasta passageiros; baixo demais deixa passageiros sem carro, o que o Uber busca evitar (decisão D-004 e `research.md`). O modelo encontra os multiplicadores que maximizam a receita sem sair desse equilíbrio.

## 2. Conjunto de dados

Registros públicos de corridas de aplicativo de Nova York (HVFHV, filtro Uber), agregados por zona e hora conforme `data-model.md`.

| Parâmetro do modelo | Vem de |
|---|---|
| Preço de referência | Tarifa média observada por corrida na zona e na hora (`base_passenger_fare`) |
| Demanda de referência | Corridas observadas na zona e na hora (na A2, a previsão do modelo de ML) |
| Oferta de referência | Capacidade de atendimento da zona, estimada como um percentil alto das corridas por hora na zona (proposta: 90º percentil) |

## 3. Conjuntos e índices

| Símbolo | Significado |
|---|---|
| z ∈ Z | Zonas (1 a 263 na base; o recorte usado é definido na tarefa 1.3) |
| t ∈ T = {1, …, 24} | Horas do dia analisado |
| k ∈ K | Faixas de multiplicador, usadas só na versão linear |

## 4. Parâmetros fixos

| Símbolo | Significado | Unidade | Valor inicial |
|---|---|---|---|
| p_zt | Preço de referência | US$ por corrida | Dos dados |
| D_zt | Demanda de referência, ao preço de referência | corridas por hora | Dos dados (A1) ou do ML (A2) |
| S_zt | Oferta de referência, ao preço de referência | corridas por hora | Dos dados |
| ε | Elasticidade-preço da demanda, com ε > 1 | - | 1,5 (assumido) |
| η | Elasticidade-preço da oferta, com η ≥ 0 | - | 0,5 (assumido) |
| m_min, m_max | Piso e teto do multiplicador | - | 0,8 e 3,0 (assumidos) |
| Δ | Variação máxima do multiplicador entre horas seguidas | - | 0,5 (assumido) |
| ρ | Fila máxima de demanda não atendida, como fração da oferta | - | 0,2 (assumido) |
| λ | Penalidade por unidade de fila acima do limite | US$ por corrida | 10 vezes o preço de referência médio (assumido) |
| μ_k | Valores das faixas de multiplicador (versão linear) | - | De m_min a m_max, em passos de 0,1 (assumido) |

Todos os valores marcados como assumidos entram na análise de sensibilidade da A2.

## 5. Variáveis de decisão

| Símbolo | Tipo | Significado |
|---|---|---|
| m_zt ∈ [m_min, m_max] | contínua | Multiplicador de preço na zona z e na hora t |
| x_zt ∈ ℤ, x_zt ≥ 0 | inteira | Corridas atendidas |
| u_zt ≥ 0 | contínua | Demanda não atendida |
| e_zt ≥ 0 | contínua | Fila acima do limite (folga penalizada) |
| y_ztk ∈ {0, 1} | binária | 1 se a faixa k é escolhida (só na versão linear) |

## 6. Modelo completo (P)

Demanda e oferta reagem ao preço: D_zt · m_zt^(−ε) e S_zt · m_zt^η.

**Função objetivo**

```
max   Σ_z Σ_t  p_zt · m_zt · x_zt   −   λ · Σ_z Σ_t  e_zt
```

**Restrições**

```
(R1)  x_zt ≤ S_zt · m_zt^η                               ∀ z, t   desigualdade: atende até a oferta
(R2)  u_zt = D_zt · m_zt^(−ε) − x_zt                     ∀ z, t   igualdade: balanço da demanda
(R3)  u_zt ≤ ρ · S_zt · m_zt^η + e_zt                    ∀ z, t   desigualdade: fila máxima, com folga
(R4)  −Δ ≤ m_zt − m_z,t−1 ≤ Δ                            ∀ z, t ≥ 2   desigualdade: preço sem saltos
(R5)  m_min ≤ m_zt ≤ m_max;  x_zt ≥ 0, inteira;  u_zt, e_zt ≥ 0
```

A restrição u_zt ≥ 0 em (R2) faz o atendimento ficar abaixo da demanda: x_zt ≤ D_zt · m_zt^(−ε).

## 7. Classes do problema e solvers

| Versão | Como fica | Classe | Solver |
|---|---|---|---|
| P-L | Faixas de preço fixas, com variável binária escolhendo a faixa (seção 8) | Linear inteiro (MILP) | CBC |
| P-NL | O modelo P com x contínuo | Não linear contínuo (NLP) | Ipopt |
| P | O modelo P completo, com x inteiro e m contínuo | Inteiro não linear (MINLP) | Couenne |

## 8. Versão linear (P-L)

Com as faixas μ_k fixas, as potências viram constantes: D_ztk = D_zt · μ_k^(−ε) e S_ztk = S_zt · μ_k^η. A corrida atendida é desagregada por faixa em x_ztk.

```
max   Σ_z Σ_t Σ_k  p_zt · μ_k · x_ztk   −   λ · Σ_z Σ_t  e_zt

(L1)  Σ_k y_ztk = 1                                              igualdade: uma faixa por zona e hora
(L2)  x_ztk ≤ S_ztk · y_ztk                                      desigualdade: atende até a oferta
(L3)  x_ztk ≤ D_ztk · y_ztk                                      desigualdade: atende até a demanda
(L4)  u_zt = Σ_k ( D_ztk · y_ztk − x_ztk )                       igualdade: balanço da demanda
(L5)  u_zt ≤ ρ · Σ_k S_ztk · y_ztk + e_zt                        desigualdade: fila máxima, com folga
(L6)  −Δ ≤ Σ_k μ_k · y_ztk − Σ_k μ_k · y_z,t−1,k ≤ Δ             desigualdade: preço sem saltos
      x_ztk ∈ ℤ, x_ztk ≥ 0;  y_ztk ∈ {0,1};  u_zt, e_zt ≥ 0
```

Todas as relações são lineares, então o CBC resolve.

## 9. Propriedade usada para conferir os solvers

Para uma zona e uma hora isoladas, sem o suavizamento (R4), e com ε > 1, o preço ótimo é o que equilibra demanda e oferta, limitado pelo piso e pelo teto:

```
m* = min( m_max , max( m_min , ( D / S )^( 1 / (ε + η) ) ) )
```

Conferi esta fórmula numericamente numa grade fina de preços, com cinco relações D/S entre 0,5 e 9, e ela bateu em todas (por exemplo, D/S = 3 dá m* ≈ 1,73). Com o suavizamento entre horas, o problema deixa de se separar por hora e o ótimo pode se afastar dessa fórmula, o que é o interesse de resolvê-lo por solver e por metaheurística.

Se ε ≤ 1, a receita só sobe com o preço, e o ótimo vai ao teto. Por isso o modelo exige ε > 1.

## 10. Ligação com a metaheurística (tarefa 1.5)

O indivíduo do algoritmo genético é o vetor dos multiplicadores m_zt. Para cada vetor, as corridas atendidas saem de x_zt = ⌊min(S_zt · m_zt^η, D_zt · m_zt^(−ε))⌋, e a aptidão é o objetivo do modelo P, com as violações de (R3) e (R4) penalizadas.

## 11. Suposições e riscos

- A base só tem corridas que aconteceram, então demanda e oferta de referência são aproximações. A oferta vem de um percentil alto das corridas por hora na zona, o que é uma proposta a confirmar.
- Elasticidades, piso, teto, Δ, ρ e λ são valores assumidos, não estimados, porque a base não traz o multiplicador de preço do Uber.
- O tamanho do problema (até 263 zonas × 24 horas) pode ser pesado para o Couenne. Não foi medido; o recorte de zonas será definido na tarefa 1.3.
- O suavizamento entre horas (R4), a fila máxima (R3) com folga e a oferta que reage ao preço são escolhas de modelagem minhas, inspiradas no princípio público do Uber, e não uma réplica da fórmula dele, que não é pública.

## 12. Decisões desta tarefa

| Nº | Ponto | Situação |
|---|---|---|
| 1 | Objetivo: receita sujeita à saúde do mercado | Decidido (D-004) |
| 2 | Demanda e oferta com elasticidade constante | Proposto, a confirmar |
| 3 | Oferta de referência como percentil alto das corridas por hora na zona | Proposto, a confirmar |
| 4 | Valores iniciais dos parâmetros | Assumidos, variados na sensibilidade |
