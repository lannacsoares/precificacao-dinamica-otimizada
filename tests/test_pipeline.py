"""Testes da tarefa 2.2: o preço é decidido sem olhar o futuro e avaliado com a demanda real."""
import numpy as np
import pandas as pd
import pytest

from precificacao.pipeline import (CENARIOS, DEMANDA_REAL, PREVISAO_ML, PREVISAO_SIMPLES, SEM_OTIMIZACAO,
                                   executar_impacto, instancias_do_dia, referencias_ate_a_vespera,
                                   resumir_impacto, zonas_de_maior_volume)

DIA = pd.Timestamp("2026-08-12")


def _tabela(dias=14, semente=0):
    horas = pd.date_range("2026-08-01", periods=24 * dias, freq="h")
    rng = np.random.default_rng(semente)
    return pd.concat([pd.DataFrame({"zona": z, "hora": horas,
                                    "demanda": rng.poisson(40 * z, len(horas)).astype(float),
                                    "tarifa_media": rng.uniform(15, 25, len(horas))})
                      for z in (1, 2, 3)], ignore_index=True)


def _previsoes(t, fator=1.0):
    return t[["zona", "hora"]].assign(demanda_prevista=t["demanda"] * fator)


def test_referencias_e_zonas_nao_usam_o_dia_nem_o_futuro():
    t = _tabela()
    alterada = t.copy()
    futuro = alterada.hora >= DIA
    alterada.loc[futuro, "demanda"] += 5000
    alterada.loc[futuro, "tarifa_media"] *= 3
    for a, b in zip(referencias_ate_a_vespera(t, DIA, [3, 2]), referencias_ate_a_vespera(alterada, DIA, [3, 2])):
        np.testing.assert_array_equal(a, b)
    assert zonas_de_maior_volume(t, DIA, 2) == zonas_de_maior_volume(alterada, DIA, 2) == [3, 2]


def test_preco_de_referencia_conferido_a_mao():
    t = _tabela()
    t["tarifa_media"], t["demanda"] = 10.0, 5.0
    semana = (t.zona == 1) & (t.hora.dt.hour == 8) & (t.hora >= DIA - pd.Timedelta(days=7)) & (t.hora < DIA)
    t.loc[semana, "tarifa_media"] = 30.0
    p, S = referencias_ate_a_vespera(t, DIA, [1])
    assert p[0, 8] == pytest.approx(30.0) and p[0, 9] == pytest.approx(10.0)
    assert (S == 5.0).all()


def test_so_a_demanda_muda_entre_os_cenarios():
    t = _tabela()
    insts = instancias_do_dia(t, _previsoes(t, 2.0), DIA, [3, 2])
    np.testing.assert_allclose(insts[PREVISAO_ML].D, 2 * insts[DEMANDA_REAL].D)
    semana_antes = t[(t.zona == 3) & (t.hora == DIA - pd.Timedelta(days=7))].demanda.iloc[0]
    assert insts[PREVISAO_SIMPLES].D[0, 0] == semana_antes
    for nome in CENARIOS:
        np.testing.assert_array_equal(insts[nome].p, insts[DEMANDA_REAL].p)
        np.testing.assert_array_equal(insts[nome].S, insts[DEMANDA_REAL].S)


def test_previsao_perfeita_empata_com_o_melhor_caso():
    t = _tabela()
    r = executar_impacto(t, dias=[DIA], n_zonas=2, usar_ga=False, previsoes=_previsoes(t))
    s = resumir_impacto(r).set_index("cenario")
    assert list(s.index) == CENARIOS
    assert s.loc[PREVISAO_ML, "objetivo"] == pytest.approx(s.loc[DEMANDA_REAL, "objetivo"])
    assert s.loc[DEMANDA_REAL, "objetivo"] >= s.loc[SEM_OTIMIZACAO, "objetivo"]
    assert s.loc[SEM_OTIMIZACAO, "ganho_objetivo_pct"] == 0
