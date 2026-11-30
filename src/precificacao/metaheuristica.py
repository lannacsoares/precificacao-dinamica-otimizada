"""Etapa 3 do roteiro: algoritmo genético (DEAP) para o mesmo problema de preço.

Espaço de busca: o indivíduo é o vetor m_zt ∈ [m_min, m_max]^(Z·T) (codificação real).
Aptidão: objetivo de P (receita − λ·Σe) com as corridas atendidas x_zt = ⌊min(oferta, demanda)⌋
(seção 10 de docs/formulacao-matematica.md), menos uma penalidade pela violação da suavização (R4).
Operadores: seleção por torneio; cruzamento por zona (troca trajetórias inteiras de preço); mutação
gaussiana por gene com desvio decrescente, mais mutação de bloco (desloca um trecho de horas de uma
zona, para atravessar a restrição de suavização R4); elitismo. Alternativas de cruzamento/mutação
(uniforme, BLX-α, SBX, polinomial) ficam disponíveis em ParametrosGA.
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass, field

import numpy as np
from deap import algorithms, base, creator, tools

from .avaliacao import avaliar
from .parametros import Instancia

if not hasattr(creator, "FitnessPrecoMax"):
    creator.create("FitnessPrecoMax", base.Fitness, weights=(1.0,))
    creator.create("IndividuoPreco", list, fitness=creator.FitnessPrecoMax)


@dataclass(frozen=True)
class ParametrosGA:
    """Parâmetros de controle do algoritmo genético."""
    populacao: int = 200
    geracoes: int = 800
    prob_cruzamento: float = 0.9
    prob_mutacao: float = 1.0        # probabilidade de o indivíduo sofrer mutação
    prob_gene: float = 0.02          # probabilidade de cada gene mudar, dentro de um indivíduo mutado
    prob_bloco: float = 0.5          # probabilidade da mutação de bloco (desloca um trecho de horas de uma zona)
    max_bloco: int = 12              # tamanho máximo do trecho, em horas
    cruzamento: str = "zona"         # "zona" (troca trajetórias inteiras), "uniforme", "blend" ou "sbx"
    prob_troca_gene: float = 0.5     # cruzamento uniforme: chance de trocar cada gene
    alfa_blend: float = 0.3          # cruzamento blend: extensão do intervalo entre os pais
    eta_cruzamento: float = 15.0     # SBX: índice de distribuição (maior = filhos mais próximos dos pais)
    mutacao: str = "gaussiana"       # "gaussiana" ou "polinomial"
    sigma: float = 0.15              # mutação gaussiana: desvio padrão inicial (unidades de multiplicador)
    sigma_final: float = 0.005       # desvio padrão na última geração (decai linearmente: explorar -> intensificar)
    eta_mutacao: float = 20.0        # mutação polinomial: índice de distribuição
    inicializacao: str = "referencia"  # "referencia" (em torno de m=1) ou "uniforme" (passeio no domínio todo)
    reparo: bool = True              # reparo: varre as horas e limita cada salto a Δ (garante R4)
    torneio: int = 3
    elite: int = 5
    semente: int = 42


@dataclass
class ResultadoGA:
    preco: np.ndarray            # melhor m_zt (Z, T)
    atendidas: np.ndarray
    objetivo: float              # objetivo de P do melhor indivíduo (sem penalidade; viável)
    tempo_s: float
    convergencia: np.ndarray     # melhor aptidão por geração
    media: np.ndarray            # aptidão média por geração
    violacao_suavizacao: float
    avaliacoes: int
    parametros: ParametrosGA
    ok: bool = True
    status: str = "ok"
    extra: dict = field(default_factory=dict)


def _populacao_inicial(rng: np.random.Generator, n: int, inst: Instancia, ga: "ParametrosGA") -> list:
    """Passeio aleatório limitado: cada indivíduo já nasce com saltos de no máximo Δ entre horas."""
    nz, nt = inst.shape
    par = inst.par
    pop = []
    for _ in range(n):
        m = np.empty((nz, nt))
        if ga.inicializacao == "referencia":   # em torno do preço de referência (m = 1)
            m[:, 0] = np.clip(rng.normal(1.0, 0.25, nz), par.m_min, par.m_max)
            for t in range(1, nt):
                passo = np.clip(rng.normal(0.0, 0.1, nz), -par.delta, par.delta)
                m[:, t] = np.clip(m[:, t - 1] + passo, par.m_min, par.m_max)
        else:                                  # passeio aleatório limitado em todo o domínio
            m[:, 0] = rng.uniform(par.m_min, par.m_max, nz)
            for t in range(1, nt):
                passo = rng.uniform(-par.delta, par.delta, nz)
                m[:, t] = np.clip(m[:, t - 1] + passo, par.m_min, par.m_max)
        pop.append(creator.IndividuoPreco(m.ravel().tolist()))
    return pop


def resolver_metaheuristica(inst: Instancia, ga: ParametrosGA | None = None) -> ResultadoGA:
    """Resolve o problema de preço por algoritmo genético e devolve preço, tempo e curva de convergência."""
    ga = ga or ParametrosGA()
    par = inst.par
    nz, nt = inst.shape
    n = nz * nt
    random.seed(ga.semente)
    rng = np.random.default_rng(ga.semente)
    # penalidade por unidade de violação de R4: maior que qualquer ganho de receita por uma unidade de m
    coef_r4 = 10.0 * float((inst.p * inst.S).max()) * par.m_max

    contador = [0]

    def reparar(ind):
        """Reparo de R4: da primeira à última hora, limita cada salto de preço a Δ."""
        if not ga.reparo:
            return
        m = np.asarray(ind).reshape(nz, nt)
        for t in range(1, nt):
            m[:, t] = np.clip(m[:, t], m[:, t - 1] - par.delta, m[:, t - 1] + par.delta)
        m = np.clip(m, par.m_min, par.m_max)
        ind[:] = m.ravel().tolist()

    def aptidao(ind):
        contador[0] += 1
        a = avaliar(inst, np.asarray(ind))
        return (a.objetivo - coef_r4 * a.violacao_suavizacao,)

    tb = base.Toolbox()
    tb.register("evaluate", aptidao)
    tb.register("select", tools.selTournament, tournsize=ga.torneio)
    lo, hi = par.m_min, par.m_max
    sigma_atual = [ga.sigma]

    def limitar(ind):
        for i, g in enumerate(ind):
            ind[i] = min(hi, max(lo, g))

    if ga.cruzamento == "sbx":
        tb.register("mate", tools.cxSimulatedBinaryBounded, eta=ga.eta_cruzamento, low=lo, up=hi)
    elif ga.cruzamento == "blend":
        def cx_blend(a, b):
            tools.cxBlend(a, b, ga.alfa_blend)
            limitar(a), limitar(b)
            return a, b
        tb.register("mate", cx_blend)
    elif ga.cruzamento == "uniforme":
        tb.register("mate", tools.cxUniform, indpb=ga.prob_troca_gene)
    else:
        def cx_zona(a, b):
            for z in range(nz):
                if random.random() < ga.prob_troca_gene:
                    sl = slice(z * nt, (z + 1) * nt)
                    a[sl], b[sl] = b[sl], a[sl]
            return a, b
        tb.register("mate", cx_zona)
    if ga.mutacao == "polinomial":
        tb.register("mutate", tools.mutPolynomialBounded, eta=ga.eta_mutacao, low=lo, up=hi, indpb=ga.prob_gene)
    else:
        def mut_gauss(ind):
            tools.mutGaussian(ind, 0.0, sigma_atual[0], ga.prob_gene)
            # mutação de bloco: desloca um trecho de horas de uma zona (não existe com uma hora só)
            if nt > 1 and random.random() < ga.prob_bloco:
                z = random.randrange(nz)
                tam = random.randint(2, min(ga.max_bloco, nt))
                ini = random.randrange(nt - tam + 1)
                desloc = random.gauss(0.0, 2.0 * sigma_atual[0])
                for i in range(z * nt + ini, z * nt + ini + tam):
                    ind[i] += desloc
            limitar(ind)
            return (ind,)
        tb.register("mutate", mut_gauss)

    t0 = time.perf_counter()
    pop = _populacao_inicial(rng, ga.populacao, inst, ga)
    for ind in pop:
        reparar(ind)
        ind.fitness.values = tb.evaluate(ind)
    hof = tools.HallOfFame(ga.elite)
    hof.update(pop)
    melhor, media = [hof[0].fitness.values[0]], [float(np.mean([i.fitness.values[0] for i in pop]))]

    for g in range(ga.geracoes):
        sigma_atual[0] = ga.sigma + (ga.sigma_final - ga.sigma) * g / max(1, ga.geracoes - 1)
        filhos = [tb.clone(i) for i in tb.select(pop, len(pop) - ga.elite)]
        for a, b in zip(filhos[::2], filhos[1::2]):
            if random.random() < ga.prob_cruzamento:
                tb.mate(a, b)
                del a.fitness.values, b.fitness.values
        for ind in filhos:
            if random.random() < ga.prob_mutacao:
                tb.mutate(ind)
                del ind.fitness.values
        for ind in filhos:
            if not ind.fitness.valid:
                reparar(ind)
                ind.fitness.values = tb.evaluate(ind)
        pop = filhos + [tb.clone(i) for i in hof]
        hof.update(pop)
        melhor.append(hof[0].fitness.values[0])
        media.append(float(np.mean([i.fitness.values[0] for i in pop])))
    tempo = time.perf_counter() - t0

    m = np.clip(np.asarray(hof[0]).reshape(inst.shape), par.m_min, par.m_max)
    av = avaliar(inst, m)
    return ResultadoGA(preco=m, atendidas=av.atendidas, objetivo=av.objetivo, tempo_s=tempo,
                       convergencia=np.array(melhor), media=np.array(media),
                       violacao_suavizacao=av.violacao_suavizacao, avaliacoes=contador[0], parametros=ga)
