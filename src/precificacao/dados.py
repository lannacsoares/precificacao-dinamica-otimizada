"""Etapa de dados: registros HVFHV da TLC de Nova York -> tabela de região por hora."""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

UBER = "HV0003"
COLUNAS = ["hvfhs_license_num", "request_datetime", "pickup_datetime", "PULocationID",
           "trip_miles", "trip_time", "base_passenger_fare"]
FONTE = ("NYC Taxi & Limousine Commission (TLC), TLC Trip Record Data, High Volume For-Hire "
         "Vehicle (HVFHV): https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page")


def carregar_dados(caminho, uber: str = UBER, percentil_oferta: float = 0.90,
                   zonas_csv=None) -> pd.DataFrame:
    """Lê o Parquet mensal (só as colunas necessárias, em lotes), filtra o Uber e agrupa por zona e hora.

    Devolve uma linha por zona e hora: demanda (corridas pedidas), oferta (percentil alto das corridas
    por hora da zona no período), tarifa_media (preço de referência), preco_milha, preco_minuto e
    espera_media (segundos entre pedido e embarque).
    """
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo de dados ausente: {caminho}. Baixe o mês da TLC para dados/.")
    pf = pq.ParquetFile(caminho)
    faltam = [c for c in COLUNAS if c not in pf.schema_arrow.names]
    if faltam:
        raise ValueError(f"O arquivo {caminho.name} não tem as colunas esperadas: {faltam}")

    parciais = []
    for lote in pf.iter_batches(batch_size=1_000_000, columns=COLUNAS):
        tb = pa.Table.from_batches([lote])
        tb = tb.filter(pc.equal(tb["hvfhs_license_num"], uber))
        df = tb.drop(["hvfhs_license_num"]).to_pandas()
        espera = (df["pickup_datetime"] - df["request_datetime"]).dt.total_seconds()
        ok = (df["base_passenger_fare"] > 0) & (df["trip_miles"] > 0) & (df["trip_time"] > 0) & (espera >= 0)
        df, espera = df[ok], espera[ok]
        g = pd.DataFrame({
            "zona": df["PULocationID"].to_numpy(),
            "hora": df["request_datetime"].dt.floor("h").to_numpy(),
            "tarifa": df["base_passenger_fare"].to_numpy(),
            "milhas": df["trip_miles"].to_numpy(),
            "minutos": (df["trip_time"] / 60.0).to_numpy(),
            "espera": espera.to_numpy(),
        })
        parciais.append(g.groupby(["zona", "hora"]).agg(
            n=("tarifa", "size"), tarifa=("tarifa", "sum"), milhas=("milhas", "sum"),
            minutos=("minutos", "sum"), espera=("espera", "sum")))
    if not parciais:
        raise ValueError("Nenhuma corrida do filtro foi encontrada no arquivo.")
    tot = pd.concat(parciais).groupby(level=["zona", "hora"]).sum().reset_index()

    # Mantém só o mês do arquivo (pedidos do fim do mês anterior ficam de fora).
    mes = tot["hora"].mode().iloc[0].to_period("M")
    tot = tot[tot["hora"].dt.to_period("M") == mes]

    # Grade completa zona x hora: horas sem corrida têm demanda 0.
    horas = pd.date_range(mes.start_time, mes.end_time.floor("h"), freq="h")
    zonas = np.sort(tot["zona"].unique())
    grade = pd.MultiIndex.from_product([zonas, horas], names=["zona", "hora"])
    t = tot.set_index(["zona", "hora"]).reindex(grade).reset_index()
    t["n"] = t["n"].fillna(0.0)

    t["demanda"] = t["n"]
    t["tarifa_media"] = t["tarifa"] / t["n"].where(t["n"] > 0)
    t["preco_milha"] = t["tarifa"] / t["milhas"].where(t["milhas"] > 0)
    t["preco_minuto"] = t["tarifa"] / t["minutos"].where(t["minutos"] > 0)
    t["espera_media"] = t["espera"] / t["n"].where(t["n"] > 0)
    t["oferta"] = t.groupby("zona")["demanda"].transform(lambda s: s.quantile(percentil_oferta))
    # Hora sem corrida: usa a tarifa média da zona (preço de referência sempre positivo).
    t["tarifa_media"] = t.groupby("zona")["tarifa_media"].transform(lambda s: s.fillna(s.mean()))
    t = t[t["oferta"] > 0]

    if zonas_csv is None:
        zonas_csv = caminho.parent / "taxi_zone_lookup.csv"
    if Path(zonas_csv).exists():
        z = pd.read_csv(zonas_csv).rename(
            columns={"LocationID": "zona", "Borough": "bairro", "Zone": "nome_zona"})
        t = t.merge(z[["zona", "bairro", "nome_zona"]], on="zona", how="left")
    cols = ["zona", "hora", "demanda", "oferta", "tarifa_media", "preco_milha", "preco_minuto",
            "espera_media"]
    extra = [c for c in ("bairro", "nome_zona") if c in t.columns]
    t = t[cols + extra].sort_values(["zona", "hora"]).reset_index(drop=True)
    t.attrs["fonte"] = FONTE
    t.attrs["arquivo"] = caminho.name
    return t


def memoria_pico_mb() -> float:
    """Memória de pico do processo (MB), para o item T-003."""
    import psutil
    mi = psutil.Process(os.getpid()).memory_info()
    return getattr(mi, "peak_wset", mi.rss) / 1e6
