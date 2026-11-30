"""Testes da tarefa 2.1: previsão de demanda sem olhar o futuro e melhor que a referência."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from precificacao.previsao import (REFERENCIA, TESTE_INICIO, VARIAVEIS, metricas, montar_variaveis,
                                   prever_demanda)

TABELA = Path(__file__).resolve().parents[1] / "resultados" / "tabela_regiao_hora.parquet"


def _tabela(dias=16, semente=0):
    horas = pd.date_range("2026-08-01", periods=24 * dias, freq="h")
    rng = np.random.default_rng(semente)
    return pd.concat([pd.DataFrame({"zona": z, "hora": horas, "demanda": rng.poisson(20 * z, len(horas)).astype(float)})
                      for z in (1, 2)], ignore_index=True)


def test_variaveis_de_um_dia_nao_usam_o_proprio_dia_nem_o_futuro():
    t = _tabela()
    dia = pd.Timestamp("2026-08-12")
    alterada = t.copy()
    alterada.loc[alterada.hora >= dia, "demanda"] += 1000
    do_dia = lambda v: v[(v.hora >= dia) & (v.hora < dia + pd.Timedelta(days=1))][VARIAVEIS].reset_index(drop=True)
    pd.testing.assert_frame_equal(do_dia(montar_variaveis(t)), do_dia(montar_variaveis(alterada)))


def test_defasagem_de_uma_semana_pega_a_mesma_zona_e_hora():
    v = montar_variaveis(_tabela())
    linha = v[(v.zona == 2) & (v.hora == pd.Timestamp("2026-08-10 15:00"))].iloc[0]
    antes = v[(v.zona == 2) & (v.hora == pd.Timestamp("2026-08-03 15:00"))].iloc[0]
    assert linha[REFERENCIA] == antes.demanda


def test_grade_com_hora_faltando_e_recusada():
    with pytest.raises(ValueError, match="todas as horas"):
        montar_variaveis(_tabela().drop(index=5))


def test_metricas_conferidas_a_mao():
    m = metricas([10, 30], [12, 24])
    assert m["MAE"] == 4 and m["WAPE (%)"] == pytest.approx(20.0)


@pytest.mark.skipif(not TABELA.exists(), reason="tabela de região por hora ausente")
def test_modelo_melhora_a_referencia_na_semana_de_teste_e_e_reproduzivel():
    t = pd.read_parquet(TABELA)
    p = prever_demanda(t)
    ref = montar_variaveis(t).query("hora >= @TESTE_INICIO")[REFERENCIA]
    modelo, referencia = metricas(p.demanda, p.demanda_prevista), metricas(p.demanda, ref)
    assert modelo["MAE"] < referencia["MAE"] and modelo["WAPE (%)"] < referencia["WAPE (%)"]
    assert (p.demanda_prevista >= 0).all()
    assert np.array_equal(p.demanda_prevista, prever_demanda(t).demanda_prevista)
