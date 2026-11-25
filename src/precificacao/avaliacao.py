"""Avaliação de um vetor de multiplicadores no modelo P (seção 6 de docs/formulacao-matematica.md).

Usada pela metaheurística (aptidão) e para reavaliar, em pé de igualdade, a solução de qualquer solver.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .parametros import Instancia

TOL_INTEIRO = 1e-3


@dataclass
class Avaliacao:
    objetivo: float          # receita - λ·Σe  (função objetivo de P)
    receita: float           # Σ p·m·x
    penalidade_fila: float   # λ·Σe
    atendidas: np.ndarray    # x_zt
    fila: np.ndarray         # u_zt
    excesso_fila: np.ndarray  # e_zt
    violacao_suavizacao: float  # Σ max(0, |m_t − m_t-1| − Δ)  (R4)


def avaliar(inst: Instancia, m: np.ndarray, inteiro: bool = True) -> Avaliacao:
    """Dado m_zt, escolhe a melhor x_zt (o maior possível) e calcula o objetivo de P."""
    par = inst.par
    m = np.asarray(m, dtype=float).reshape(inst.shape)
    cap = inst.S * m ** par.eta                  # oferta ao preço m        (R1)
    dem = inst.D * m ** (-par.epsilon)           # demanda ao preço m       (R2)
    x = np.minimum(cap, dem)
    if inteiro:
        x = np.floor(x + TOL_INTEIRO)   # tolerância: um solver devolve m no limite da restrição, a ~1e-6
    u = dem - x
    e = np.maximum(0.0, u - par.rho * cap)       # fila acima do limite     (R3)
    receita = float((inst.p * m * x).sum())
    pen = inst.lam * float(e.sum())
    dm = np.abs(np.diff(m, axis=1))
    viol = float(np.maximum(0.0, dm - par.delta).sum()) if m.shape[1] > 1 else 0.0
    return Avaliacao(receita - pen, receita, pen, x, u, e, viol)
