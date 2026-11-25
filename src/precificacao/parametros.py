"""Parâmetros fixos do modelo (seção 4 de docs/formulacao-matematica.md) e a instância."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Parametros:
    """Valores assumidos (a base não traz o multiplicador de preço); variados na sensibilidade."""
    epsilon: float = 1.5       # elasticidade-preço da demanda (> 1)
    eta: float = 0.5           # elasticidade-preço da oferta (>= 0)
    m_min: float = 0.8         # piso do multiplicador
    m_max: float = 3.0         # teto do multiplicador
    delta: float = 0.5         # variação máxima entre horas seguidas
    rho: float = 0.2           # fila máxima (fração da oferta)
    lambda_mult: float = 10.0  # λ = lambda_mult × preço de referência médio
    passo_faixa: float = 0.1   # passo das faixas μ_k (versão linear)

    def __post_init__(self):
        if self.epsilon <= 1:
            raise ValueError("epsilon deve ser > 1 (senão o ótimo vai ao teto).")
        if self.eta < 0:
            raise ValueError("eta deve ser >= 0.")
        if not 0 < self.m_min <= self.m_max:
            raise ValueError("é preciso 0 < m_min <= m_max.")

    @property
    def faixas(self) -> np.ndarray:
        n = int(round((self.m_max - self.m_min) / self.passo_faixa))
        return np.round(self.m_min + self.passo_faixa * np.arange(n + 1), 10)


@dataclass
class Instancia:
    """Uma instância do problema: Z zonas × T horas."""
    zonas: list
    p: np.ndarray   # (Z, T) preço de referência, US$ por corrida
    D: np.ndarray   # (Z, T) demanda de referência, corridas/hora
    S: np.ndarray   # (Z, T) oferta de referência, corridas/hora
    par: Parametros = field(default_factory=Parametros)
    rotulo: str = ""

    def __post_init__(self):
        self.p, self.D, self.S = (np.asarray(a, dtype=float) for a in (self.p, self.D, self.S))
        if not (self.p.shape == self.D.shape == self.S.shape and self.p.ndim == 2):
            raise ValueError("p, D e S devem ter o mesmo formato (zonas, horas).")
        if (self.p <= 0).any() or (self.D < 0).any() or (self.S <= 0).any():
            raise ValueError("Exige-se p > 0, D >= 0 e S > 0.")

    @property
    def lam(self) -> float:
        return self.par.lambda_mult * float(self.p.mean())

    @property
    def shape(self):
        return self.p.shape

    def subconjunto(self, zonas) -> "Instancia":
        idx = [self.zonas.index(z) for z in zonas]
        return Instancia(list(zonas), self.p[idx], self.D[idx], self.S[idx], self.par, self.rotulo)


def montar_instancia(tabela: pd.DataFrame, data, n_zonas: int | None = 10, zonas=None,
                     par: Parametros | None = None, fator_oferta: float = 1.0) -> Instancia:
    """Recorta a tabela de região por hora num dia (24 horas) e nas zonas de maior volume.

    `data` é um dia ('AAAA-MM-DD'); `fator_oferta` multiplica a oferta (cenários de sensibilidade).
    """
    par = par or Parametros()
    dia = pd.Timestamp(data).normalize()
    t = tabela[(tabela["hora"] >= dia) & (tabela["hora"] < dia + pd.Timedelta(days=1))]
    if t.empty:
        raise ValueError(f"Não há corridas registradas em {dia.date()}.")
    if zonas is None:
        volume = t.groupby("zona")["demanda"].sum().sort_values(ascending=False)
        zonas = list(volume.index[:n_zonas])
    zonas = list(zonas)
    horas = pd.date_range(dia, periods=24, freq="h")

    def matriz(col):
        return t.pivot(index="zona", columns="hora", values=col).reindex(index=zonas, columns=horas)

    D = matriz("demanda").fillna(0.0)
    S = matriz("oferta")
    p = matriz("tarifa_media")
    p = p.apply(lambda lin: lin.fillna(lin.mean()), axis=1)
    if p.isna().any().any() or S.isna().any().any():
        raise ValueError("Há zonas sem dados no dia escolhido.")
    return Instancia(zonas, p.to_numpy(), D.to_numpy(), S.to_numpy() * fator_oferta, par,
                     rotulo=f"{dia.date()} · {len(zonas)} zonas")


def instancia_unica(D: float, S: float, p: float = 25.0, par: Parametros | None = None) -> Instancia:
    """Instância de uma zona e uma hora (usada nas conferências e, na A2, no simulador)."""
    return Instancia([0], [[p]], [[D]], [[S]], par or Parametros(), rotulo="1 zona × 1 hora")
