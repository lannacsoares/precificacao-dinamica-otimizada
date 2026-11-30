"""Etapa 4 do roteiro (tarefa 2.2): dados reais -> previsão de demanda -> otimização -> impacto.

O preço de um dia é decidido só com o que se sabe até a véspera e depois avaliado com a demanda que
de fato ocorreu. O impacto é simulado dentro do modelo: a reação da demanda ao preço é assumida.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .avaliacao import avaliar
from .metaheuristica import ParametrosGA, resolver_metaheuristica
from .modelo_exato import resolver_exato
from .parametros import Instancia, Parametros
from .previsao import TESTE_INICIO, prever_demanda

SEM_OTIMIZACAO = "sem otimização"
PREVISAO_SIMPLES = "previsão simples"
PREVISAO_ML = "previsão ML"
DEMANDA_REAL = "demanda real (melhor caso)"
CENARIOS = [SEM_OTIMIZACAO, PREVISAO_SIMPLES, PREVISAO_ML, DEMANDA_REAL]
DIAS_TESTE = pd.date_range(TESTE_INICIO, periods=7, freq="D")


def zonas_de_maior_volume(tabela: pd.DataFrame, antes_de=TESTE_INICIO, n: int = 10) -> list:
    """As n zonas com mais corridas antes de `antes_de`."""
    volume = tabela[tabela["hora"] < antes_de].groupby("zona")["demanda"].sum()
    return list(volume.sort_values(ascending=False).index[:n])


def referencias_ate_a_vespera(tabela: pd.DataFrame, dia, zonas, percentil_oferta: float = 0.90,
                              dias_preco: int = 7):
    """Preço e oferta de referência (zonas × 24 h) usando só dados anteriores a `dia` (D-011).

    Oferta: percentil alto das corridas por hora da zona até a véspera. Preço: tarifa média por
    corrida da mesma zona e hora do dia nos `dias_preco` dias anteriores.
    """
    dia = pd.Timestamp(dia).normalize()
    passado = tabela[(tabela["hora"] < dia) & tabela["zona"].isin(zonas)]
    if passado.empty:
        raise ValueError(f"Não há dados antes de {dia.date()}.")
    oferta = passado.groupby("zona")["demanda"].quantile(percentil_oferta).reindex(zonas)

    # Pondera pelo número de corridas: horas sem corrida (tarifa preenchida na carga) pesam zero.
    passado = passado.assign(valor=passado["tarifa_media"] * passado["demanda"],
                             hora_dia=passado["hora"].dt.hour)
    recente = passado[passado["hora"] >= dia - pd.Timedelta(days=dias_preco)]
    soma = recente.groupby(["zona", "hora_dia"])[["valor", "demanda"]].sum()
    grade = pd.MultiIndex.from_product([zonas, range(24)], names=["zona", "hora_dia"])
    soma = soma.reindex(grade)
    preco = (soma["valor"] / soma["demanda"].where(soma["demanda"] > 0)).unstack("hora_dia").reindex(zonas)
    geral = passado.groupby("zona")[["valor", "demanda"]].sum()
    media_zona = (geral["valor"] / geral["demanda"]).reindex(zonas)
    preco = preco.apply(lambda coluna: coluna.fillna(media_zona))

    if preco.isna().any().any() or oferta.isna().any():
        raise ValueError(f"Há zonas sem dados antes de {dia.date()}.")
    return preco.to_numpy(float), np.repeat(oferta.to_numpy(float)[:, None], 24, axis=1)


def _matriz(tabela: pd.DataFrame, coluna: str, dia: pd.Timestamp, zonas) -> np.ndarray:
    horas = pd.date_range(dia, periods=24, freq="h")
    t = tabela[tabela["zona"].isin(zonas) & tabela["hora"].isin(horas)]
    m = t.pivot(index="zona", columns="hora", values=coluna).reindex(index=zonas, columns=horas)
    if m.isna().any().any():
        raise ValueError(f"Faltam valores de '{coluna}' em {dia.date()}.")
    return m.to_numpy(float)


def instancias_do_dia(tabela: pd.DataFrame, previsoes: pd.DataFrame, dia, zonas,
                      par: Parametros | None = None) -> dict:
    """Uma instância por cenário: mesma oferta e mesmo preço de referência, muda só a demanda."""
    dia, par = pd.Timestamp(dia).normalize(), par or Parametros()
    p, S = referencias_ate_a_vespera(tabela, dia, zonas)
    real = _matriz(tabela, "demanda", dia, zonas)
    demandas = {
        SEM_OTIMIZACAO: real,  # não decide nada: o multiplicador fica em 1
        PREVISAO_SIMPLES: _matriz(tabela, "demanda", dia - pd.Timedelta(days=7), zonas),
        PREVISAO_ML: _matriz(previsoes, "demanda_prevista", dia, zonas),
        DEMANDA_REAL: real,
    }
    return {nome: Instancia(list(zonas), p, D, S, par, rotulo=f"{dia.date()} · {nome}")
            for nome, D in demandas.items()}


def _linha(dia, cenario, metodo, inst_decisao: Instancia, inst_real: Instancia, preco, tempo_s: float,
           status: str) -> dict:
    """`objetivo_decisao` é o valor com a demanda usada para decidir; as demais colunas, com a real."""
    av = avaliar(inst_real, preco)
    return {"dia": dia.date().isoformat(), "cenario": cenario, "metodo": metodo,
            "objetivo_decisao": avaliar(inst_decisao, preco).objetivo,
            "objetivo": av.objetivo, "receita": av.receita, "atendidas": float(av.atendidas.sum()),
            "fila_excedente": float(av.excesso_fila.sum()), "preco_medio": float(np.mean(preco)),
            "tempo_s": tempo_s, "status": status}


def impacto_do_dia(tabela, previsoes, dia, zonas, par: Parametros | None = None,
                   ga: ParametrosGA | None = None, usar_ga: bool = True) -> list:
    """Decide o preço em cada cenário e avalia todos com a demanda real do dia."""
    dia = pd.Timestamp(dia).normalize()
    insts = instancias_do_dia(tabela, previsoes, dia, zonas, par)
    real = insts[DEMANDA_REAL]
    linhas = [_linha(dia, SEM_OTIMIZACAO, "nenhum", real, real, np.ones(real.shape), 0.0, "ok")]
    for cenario in CENARIOS[1:]:
        ex = resolver_exato(insts[cenario], "NL")
        if not ex.ok:
            raise RuntimeError(f"O solver exato não resolveu {dia.date()}, {cenario}: {ex.status}")
        linhas.append(_linha(dia, cenario, "exato", insts[cenario], real, ex.preco, ex.tempo_s, ex.status))
        if usar_ga:
            r = resolver_metaheuristica(insts[cenario], ga)
            linhas.append(_linha(dia, cenario, "algoritmo genético", insts[cenario], real, r.preco, r.tempo_s, r.status))
    return linhas


def executar_impacto(tabela: pd.DataFrame, dias=DIAS_TESTE, n_zonas: int = 10,
                     par: Parametros | None = None, ga: ParametrosGA | None = None,
                     usar_ga: bool = True, previsoes: pd.DataFrame | None = None) -> pd.DataFrame:
    """Pipeline completo: uma linha por dia, cenário e método."""
    dias = pd.DatetimeIndex(pd.to_datetime(list(dias)))
    zonas = zonas_de_maior_volume(tabela, dias.min(), n_zonas)
    if previsoes is None:
        previsoes = prever_demanda(tabela, inicio=dias.min())
    linhas = []
    for dia in dias:
        linhas += impacto_do_dia(tabela, previsoes, dia, zonas, par, ga, usar_ga)
    return pd.DataFrame(linhas)


def resumir_impacto(resultado: pd.DataFrame) -> pd.DataFrame:
    """Soma o período por cenário e método e mede o ganho sobre não otimizar."""
    s = resultado.groupby(["cenario", "metodo"], sort=False)[
        ["objetivo", "receita", "atendidas", "fila_excedente", "tempo_s"]].sum()
    base = s.xs(SEM_OTIMIZACAO, level="cenario").iloc[0]
    for col in ("objetivo", "receita", "atendidas"):
        s[f"ganho_{col}_pct"] = 100.0 * (s[col] - base[col]) / abs(base[col])
    return s.reset_index()
