"""Etapa 2 do roteiro: modelo exato em Pyomo, nas três classes de problema (docs/formulacao-matematica.md).

| classe | modelo                                   | solver  |
|--------|------------------------------------------|---------|
| "L"    | P-L: faixas fixas + binárias (MILP)      | CBC     |
| "NL"   | P com x contínuo (NLP não convexo)       | Ipopt   |
| "MINLP"| P completo, x inteiro, m contínuo        | Couenne |
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pyomo.environ as pyo
from pyomo.opt import SolverStatus, TerminationCondition

from .avaliacao import avaliar
from .parametros import Instancia, Parametros

SOLVER_DA_CLASSE = {"L": "cbc", "NL": "ipopt", "MINLP": "couenne"}


def preparar_solvers() -> None:
    """Põe a pasta dos binários do `idaes get-extensions` no PATH (UC-02: avisa se faltar solver)."""
    candidatos = [os.environ.get("IDAES_BIN"),
                  Path.home() / "AppData" / "Local" / "idaes" / "bin",
                  Path.home() / ".idaes" / "bin"]
    for c in candidatos:
        if c and Path(c).exists() and str(c) not in os.environ.get("PATH", ""):
            os.environ["PATH"] = str(c) + os.pathsep + os.environ.get("PATH", "")


def _solver(nome: str):
    preparar_solvers()
    s = pyo.SolverFactory(nome)
    if not s.available(exception_flag=False):
        raise RuntimeError(f"Solver '{nome}' não encontrado. Rode `idaes get-extensions` "
                           f"(ver docs/specs/01-02-ambiente-e-solvers.md).")
    return s


def preco_equilibrio(D, S, par: Parametros | None = None):
    """Fórmula da seção 9: m* = min(m_max, max(m_min, (D/S)^(1/(ε+η)))) para uma zona e hora isoladas."""
    par = par or Parametros()
    r = np.asarray(D, dtype=float) / np.asarray(S, dtype=float)
    return np.clip(r ** (1.0 / (par.epsilon + par.eta)), par.m_min, par.m_max)


@dataclass
class ResultadoExato:
    preco: np.ndarray            # m_zt  (Z, T)
    atendidas: np.ndarray        # x_zt reavaliado de forma inteira
    objetivo: float              # objetivo de P reavaliado com avaliar() (comparável com a metaheurística)
    objetivo_solver: float       # valor que o solver reporta
    tempo_s: float               # só a chamada ao solver
    status: str                  # "optimal", "maxTimeLimit", "infeasible"...
    solver: str
    classe: str
    ok: bool
    violacao_suavizacao: float = 0.0
    n_variaveis: int = 0
    n_restricoes: int = 0
    detalhe: dict = field(default_factory=dict)


def construir_modelo(inst: Instancia, classe: str = "MINLP") -> pyo.ConcreteModel:
    if classe not in SOLVER_DA_CLASSE:
        raise ValueError(f"classe deve ser uma de {list(SOLVER_DA_CLASSE)}")
    return _modelo_linear(inst) if classe == "L" else _modelo_nao_linear(inst, inteiro=(classe == "MINLP"))


def _modelo_nao_linear(inst: Instancia, inteiro: bool) -> pyo.ConcreteModel:
    """Modelo P: (R1)–(R5)."""
    par, (nz, nt) = inst.par, inst.shape
    M = pyo.ConcreteModel("P" if inteiro else "P_NL")
    M.Z, M.T = pyo.RangeSet(0, nz - 1), pyo.RangeSet(0, nt - 1)
    def como_dict(a):
        return {(z, t): float(a[z, t]) for z in range(nz) for t in range(nt)}
    pr, De, Of = como_dict(inst.p), como_dict(inst.D), como_dict(inst.S)
    x_max = {k: float(np.ceil(Of[k] * par.m_max ** par.eta)) for k in Of}
    d_max = {k: De[k] * par.m_min ** (-par.epsilon) for k in De}

    M.m = pyo.Var(M.Z, M.T, bounds=(par.m_min, par.m_max), initialize=1.0)
    dom = pyo.NonNegativeIntegers if inteiro else pyo.NonNegativeReals
    M.x = pyo.Var(M.Z, M.T, domain=dom, bounds=lambda M, z, t: (0, x_max[z, t]),
                  initialize=lambda M, z, t: float(min(Of[z, t], De[z, t])) // 1)
    M.u = pyo.Var(M.Z, M.T, bounds=lambda M, z, t: (0, d_max[z, t]), initialize=0.0)
    M.e = pyo.Var(M.Z, M.T, bounds=lambda M, z, t: (0, d_max[z, t]), initialize=0.0)

    M.R1 = pyo.Constraint(M.Z, M.T, rule=lambda M, z, t: M.x[z, t] <= Of[z, t] * M.m[z, t] ** par.eta)
    M.R2 = pyo.Constraint(M.Z, M.T, rule=lambda M, z, t:
                          M.u[z, t] == De[z, t] * M.m[z, t] ** (-par.epsilon) - M.x[z, t])
    M.R3 = pyo.Constraint(M.Z, M.T, rule=lambda M, z, t:
                          M.u[z, t] <= par.rho * Of[z, t] * M.m[z, t] ** par.eta + M.e[z, t])
    if nt > 1:
        M.R4 = pyo.Constraint(M.Z, pyo.RangeSet(1, nt - 1), rule=lambda M, z, t:
                              pyo.inequality(-par.delta, M.m[z, t] - M.m[z, t - 1], par.delta))
    lam = inst.lam
    M.obj = pyo.Objective(
        expr=sum(pr[z, t] * M.m[z, t] * M.x[z, t] for z in M.Z for t in M.T)
        - lam * sum(M.e[z, t] for z in M.Z for t in M.T),
        sense=pyo.maximize)
    return M


def _modelo_linear(inst: Instancia) -> pyo.ConcreteModel:
    """Versão linear P-L: faixas fixas μ_k escolhidas por binárias (seção 8)."""
    par, (nz, nt) = inst.par, inst.shape
    mu = par.faixas
    K = len(mu)
    M = pyo.ConcreteModel("P_L")
    M.Z, M.T, M.K = pyo.RangeSet(0, nz - 1), pyo.RangeSet(0, nt - 1), pyo.RangeSet(0, K - 1)
    Dk = {(z, t, k): float(inst.D[z, t] * mu[k] ** (-par.epsilon)) for z in range(nz) for t in range(nt) for k in range(K)}
    Sk = {(z, t, k): float(inst.S[z, t] * mu[k] ** par.eta) for z in range(nz) for t in range(nt) for k in range(K)}

    M.y = pyo.Var(M.Z, M.T, M.K, domain=pyo.Binary)
    M.x = pyo.Var(M.Z, M.T, M.K, domain=pyo.NonNegativeIntegers,
                  bounds=lambda M, z, t, k: (0, float(np.floor(min(Dk[z, t, k], Sk[z, t, k])))))
    M.u = pyo.Var(M.Z, M.T, domain=pyo.NonNegativeReals)
    M.e = pyo.Var(M.Z, M.T, domain=pyo.NonNegativeReals)
    price = {(z, t): sum(mu[k] * M.y[z, t, k] for k in range(K)) for z in range(nz) for t in range(nt)}

    M.L1 = pyo.Constraint(M.Z, M.T, rule=lambda M, z, t: sum(M.y[z, t, k] for k in M.K) == 1)
    M.L2 = pyo.Constraint(M.Z, M.T, M.K, rule=lambda M, z, t, k: M.x[z, t, k] <= Sk[z, t, k] * M.y[z, t, k])
    M.L3 = pyo.Constraint(M.Z, M.T, M.K, rule=lambda M, z, t, k: M.x[z, t, k] <= Dk[z, t, k] * M.y[z, t, k])
    M.L4 = pyo.Constraint(M.Z, M.T, rule=lambda M, z, t: M.u[z, t] == sum(
        Dk[z, t, k] * M.y[z, t, k] - M.x[z, t, k] for k in M.K))
    M.L5 = pyo.Constraint(M.Z, M.T, rule=lambda M, z, t: M.u[z, t] <= par.rho * sum(
        Sk[z, t, k] * M.y[z, t, k] for k in M.K) + M.e[z, t])
    if nt > 1:
        M.L6 = pyo.Constraint(M.Z, pyo.RangeSet(1, nt - 1), rule=lambda M, z, t: pyo.inequality(
            -par.delta, price[z, t] - price[z, t - 1], par.delta))
    lam = inst.lam
    M.obj = pyo.Objective(
        expr=sum(float(inst.p[z, t] * mu[k]) * M.x[z, t, k] for z in M.Z for t in M.T for k in M.K)
        - lam * sum(M.e[z, t] for z in M.Z for t in M.T), sense=pyo.maximize)
    M._mu = mu
    return M


def _extrair_preco(M, inst: Instancia, classe: str) -> np.ndarray:
    nz, nt = inst.shape
    if classe == "L":
        mu = M._mu
        return np.array([[sum(mu[k] * round(pyo.value(M.y[z, t, k])) for k in M.K) for t in M.T] for z in M.Z])
    return np.array([[pyo.value(M.m[z, t]) for t in M.T] for z in M.Z])


def resolver_exato(inst: Instancia, classe: str = "MINLP", tempo_limite: float | None = 300.0,
                   solver: str | None = None, gap_relativo: float = 1e-4) -> ResultadoExato:
    """Resolve o problema de preço com Pyomo e o solver da classe e devolve preço, tempo e status.

    inst: Instancia (Z zonas × T horas; para uma zona e hora só, use Z = T = 1).
    classe: "MINLP" (Couenne, o modelo P completo), "NL" (Ipopt) ou "L" (CBC, faixas de preço).
    gap_relativo: o branch-and-bound (CBC e Couenne) para quando a diferença relativa entre o melhor
        limite e a melhor solução cai abaixo disso (padrão 0,01%).
    """
    nome = solver or SOLVER_DA_CLASSE[classe]
    opt = _solver(nome)
    M = construir_modelo(inst, classe)
    kw = {"timelimit": tempo_limite} if tempo_limite else {}
    if nome == "cbc":
        opt.options["ratioGap"] = gap_relativo
        if tempo_limite:
            opt.options["seconds"] = tempo_limite
    elif nome == "couenne":
        opt.options["bonmin.allowable_fraction_gap"] = gap_relativo
        if tempo_limite:
            opt.options["bonmin.time_limit"] = tempo_limite
    elif nome == "ipopt" and tempo_limite:
        opt.options["max_cpu_time"] = tempo_limite
    t0 = time.perf_counter()
    try:
        res = opt.solve(M, load_solutions=False, **kw)
        tempo = time.perf_counter() - t0
        status = str(res.solver.termination_condition)
        ok = res.solver.status in (SolverStatus.ok, SolverStatus.warning) and \
            res.solver.termination_condition in (TerminationCondition.optimal, TerminationCondition.locallyOptimal,
                                                 TerminationCondition.feasible, TerminationCondition.maxTimeLimit)
        if len(res.solution) > 0:
            M.solutions.load_from(res)
        else:
            ok = False
    except Exception as exc:  # solver falhou ou estourou o tempo: devolve o motivo em vez de derrubar o pipeline
        tempo = time.perf_counter() - t0
        motivo = "tempo esgotado" if tempo_limite and tempo >= tempo_limite * 0.95 else f"erro: {exc}"
        return ResultadoExato(np.full(inst.shape, np.nan), np.full(inst.shape, np.nan), float("nan"),
                              float("nan"), tempo, motivo, nome, classe, False)
    if not ok:
        return ResultadoExato(np.full(inst.shape, np.nan), np.full(inst.shape, np.nan), float("nan"),
                              float("nan"), tempo, status, nome, classe, False)
    m = np.clip(_extrair_preco(M, inst, classe), inst.par.m_min, inst.par.m_max)
    av = avaliar(inst, m, inteiro=(classe != "NL"))
    return ResultadoExato(
        preco=m, atendidas=av.atendidas, objetivo=av.objetivo, objetivo_solver=float(pyo.value(M.obj)),
        tempo_s=tempo, status=status, solver=nome, classe=classe, ok=True,
        violacao_suavizacao=av.violacao_suavizacao,
        n_variaveis=res.problem.number_of_variables if hasattr(res.problem, "number_of_variables") else 0,
        n_restricoes=res.problem.number_of_constraints if hasattr(res.problem, "number_of_constraints") else 0)
