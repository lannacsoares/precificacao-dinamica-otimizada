"""Previsão de demanda por zona e hora (tarefa 2.1, AI-01).

Horizonte de um dia: a previsão das 24 horas de um dia usa só a demanda observada até a véspera,
por isso toda variável de histórico tem defasagem de pelo menos 24 horas.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

REFERENCIA = "lag_168"  # mesma zona e hora da semana anterior (D-008)
VARIAVEIS = ["zona", "hora_dia", "dia_semana", "lag_24", "lag_48", "lag_168",
             "media_hora_7d", "media_zona_vespera"]
# Dias de agosto de 2026: os 7 primeiros só formam o histórico.
VALIDACAO_INICIO = pd.Timestamp("2026-08-18")
TESTE_INICIO = pd.Timestamp("2026-08-25")
MODELO_ESCOLHIDO = "floresta_aleatoria"  # menor MAE na validação (D-010)


def modelos(semente: int = 42) -> dict:
    """Candidatos comparados na validação (D-010)."""
    return {
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "floresta_aleatoria": RandomForestRegressor(
            n_estimators=100, min_samples_leaf=5, max_features=0.7, n_jobs=-1, random_state=semente),
        "gradient_boosting": HistGradientBoostingRegressor(
            loss="absolute_error", learning_rate=0.05, max_iter=600, max_leaf_nodes=63,
            min_samples_leaf=50, early_stopping=False, random_state=semente),
    }


def montar_variaveis(tabela: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por zona e hora com as variáveis do modelo. Exige a grade completa de horas."""
    t = tabela[["zona", "hora", "demanda"]].sort_values(["zona", "hora"]).reset_index(drop=True)
    passos = t.groupby("zona")["hora"].diff().dropna()
    if not (passos == pd.Timedelta(hours=1)).all():
        raise ValueError("A tabela precisa ter todas as horas de cada zona, sem repetição.")
    g = t.groupby("zona")["demanda"]
    for k in (24, 48, 168):
        t[f"lag_{k}"] = g.shift(k)
    t["media_hora_7d"] = sum(g.shift(24 * d) for d in range(1, 8)) / 7
    t["hora_dia"] = t["hora"].dt.hour
    t["dia_semana"] = t["hora"].dt.dayofweek
    dia = t["hora"].dt.normalize()
    diaria = t.groupby(["zona", dia])["demanda"].mean()
    vespera = pd.MultiIndex.from_arrays([t["zona"], dia - pd.Timedelta(days=1)])
    t["media_zona_vespera"] = diaria.reindex(vespera).to_numpy()
    return t


def metricas(real, previsto) -> dict:
    """MAE (corridas por hora) e WAPE (% do volume total), D-008."""
    real, previsto = np.asarray(real, float), np.asarray(previsto, float)
    erro = np.abs(real - previsto)
    return {"MAE": float(erro.mean()), "WAPE (%)": float(100 * erro.sum() / real.sum())}


def treinar(variaveis: pd.DataFrame, ate: pd.Timestamp, nome: str = MODELO_ESCOLHIDO, semente: int = 42):
    """Treina com as linhas anteriores a `ate` que têm histórico completo."""
    treino = variaveis[(variaveis["hora"] < ate)].dropna(subset=VARIAVEIS)
    if treino.empty:
        raise ValueError(f"Não há dados com histórico completo antes de {ate}.")
    return modelos(semente)[nome].fit(treino[VARIAVEIS], treino["demanda"])


def _prever(modelo, linhas: pd.DataFrame) -> np.ndarray:
    if "n_jobs" in modelo.get_params():
        modelo.set_params(n_jobs=1)  # somar as árvores em paralelo muda a 13ª casa a cada execução
    return np.clip(modelo.predict(linhas[VARIAVEIS]), 0, None)


def avaliar_periodo(variaveis, inicio, fim, nomes=None, semente: int = 42) -> pd.DataFrame:
    """Treina antes de `inicio` e mede em [inicio, fim), junto com as referências simples."""
    alvo = variaveis[(variaveis["hora"] >= inicio) & (variaveis["hora"] < fim)].dropna(subset=VARIAVEIS)
    linhas = {"referência: semana anterior": metricas(alvo["demanda"], alvo[REFERENCIA]),
              "referência extra: média da hora em 7 dias": metricas(alvo["demanda"], alvo["media_hora_7d"])}
    for nome in nomes or list(modelos()):
        linhas[nome] = metricas(alvo["demanda"], _prever(treinar(variaveis, inicio, nome, semente), alvo))
    return pd.DataFrame(linhas).T


def prever_demanda(tabela: pd.DataFrame, inicio=TESTE_INICIO, semente: int = 42) -> pd.DataFrame:
    """Demanda prevista por zona e hora a partir de `inicio`, com o modelo treinado só no que vem antes.

    Devolve zona, hora, demanda (observada) e demanda_prevista.
    """
    inicio = pd.Timestamp(inicio)
    v = montar_variaveis(tabela)
    alvo = v[v["hora"] >= inicio].dropna(subset=VARIAVEIS)
    if alvo.empty:
        raise ValueError(f"Não há dados para prever a partir de {inicio}.")
    saida = alvo[["zona", "hora", "demanda"]].copy()
    saida["demanda_prevista"] = _prever(treinar(v, inicio, semente=semente), alvo)
    return saida.reset_index(drop=True)
