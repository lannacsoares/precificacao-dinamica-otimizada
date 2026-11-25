"""Testes da tarefa 1.3 (T-002 e T-003) sobre o arquivo mensal real, se existir em dados/."""
from pathlib import Path

import pandas as pd
import pytest
import pyarrow as pa
import pyarrow.parquet as pq

from precificacao import carregar_dados, montar_instancia
from precificacao.dados import COLUNAS

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVO = RAIZ / "dados" / "fhvhv_tripdata_2026-08.parquet"


def _mini_parquet(tmp_path):
    """Seis corridas: 5 do Uber (HV0003) em duas zonas e uma da Lyft (HV0005), que deve ser ignorada."""
    base = pd.Timestamp("2026-08-03 10:05")
    linhas = []
    for lic, zona, minutos, tarifa in [("HV0003", 7, 0, 20.0), ("HV0003", 7, 10, 30.0), ("HV0003", 7, 70, 10.0),
                                       ("HV0003", 8, 5, 15.0), ("HV0003", 8, 5, -3.0), ("HV0005", 7, 1, 99.0)]:
        pedido = base + pd.Timedelta(minutes=minutos)
        linhas.append(dict(hvfhs_license_num=lic, request_datetime=pedido,
                           pickup_datetime=pedido + pd.Timedelta(minutes=3), PULocationID=zona,
                           trip_miles=2.0, trip_time=600, base_passenger_fare=tarifa))
    df = pd.DataFrame(linhas)[COLUNAS]
    pq.write_table(pa.Table.from_pandas(df), tmp_path / "mini.parquet")
    return tmp_path / "mini.parquet"


def test_filtra_uber_e_agrupa_por_zona_e_hora(tmp_path):
    t = carregar_dados(_mini_parquet(tmp_path), percentil_oferta=1.0, zonas_csv=tmp_path / "nao_existe.csv")
    z7_10h = t[(t.zona == 7) & (t.hora == pd.Timestamp("2026-08-03 10:00"))].iloc[0]
    assert z7_10h.demanda == 2                      # só as duas do Uber nessa hora (a Lyft sai)
    assert z7_10h.tarifa_media == pytest.approx(25.0)
    assert z7_10h.espera_media == pytest.approx(180.0)
    z8 = t[(t.zona == 8) & (t.hora == pd.Timestamp("2026-08-03 10:00"))].iloc[0]
    assert z8.demanda == 1                          # a corrida de tarifa negativa é descartada
    assert not t.duplicated(["zona", "hora"]).any()


def test_arquivo_ausente_diz_qual_falta(tmp_path):
    with pytest.raises(FileNotFoundError, match="ausente"):
        carregar_dados(tmp_path / "nao_existe.parquet")


@pytest.mark.skipif(not ARQUIVO.exists(), reason="arquivo mensal da TLC não baixado")
def test_T002_colunas_do_arquivo_real_batem_com_o_dicionario():
    nomes = pq.ParquetFile(ARQUIVO).schema_arrow.names
    assert set(COLUNAS) <= set(nomes) and len(nomes) == 25


@pytest.mark.skipif(not ARQUIVO.exists(), reason="arquivo mensal da TLC não baixado")
def test_T003_tabela_real_unica_por_zona_e_hora_e_instancia():
    t = carregar_dados(ARQUIVO)
    assert not t.duplicated(["zona", "hora"]).any()
    assert (t.demanda >= 0).all() and (t.oferta > 0).all() and (t.tarifa_media > 0).all()
    inst = montar_instancia(t, "2026-08-15", n_zonas=5)
    assert inst.shape == (5, 24)
