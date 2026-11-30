"""Cálculos do simulador (tarefa 2.3): uma zona e uma hora, com os dois métodos lado a lado."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .avaliacao import avaliar
from .metaheuristica import ParametrosGA, resolver_metaheuristica
from .modelo_exato import preco_equilibrio, resolver_exato
from .parametros import Parametros, instancia_unica
from .pipeline import referencias_ate_a_vespera

# Com um preço só, o algoritmo genético precisa de muito menos que no dia inteiro.
GA_SIMULADOR = ParametrosGA(populacao=60, geracoes=80, prob_gene=1.0, prob_bloco=0.0, inicializacao="uniforme")


@dataclass
class ValoresPrevistos:
    demanda: float          # prevista pelo modelo de ML
    observada: float        # a que de fato ocorreu
    oferta: float           # referência até a véspera
    tarifa: float           # preço de referência, US$ por corrida
    ha_corridas: bool       # houve corridas nessa zona e hora do dia nos 7 dias anteriores


def valores_previstos(tabela: pd.DataFrame, previsoes: pd.DataFrame, zona: int, dia, hora: int) -> ValoresPrevistos:
    """O que preenche o simulador para uma zona, um dia e uma hora."""
    dia = pd.Timestamp(dia).normalize()
    momento = dia + pd.Timedelta(hours=int(hora))
    p, S = referencias_ate_a_vespera(tabela, dia, [zona])
    prev = previsoes[(previsoes.zona == zona) & (previsoes.hora == momento)]
    if prev.empty:
        raise ValueError(f"Não há previsão para a zona {zona} em {momento}.")
    da_zona = tabela[tabela.zona == zona]
    semana = da_zona[(da_zona.hora >= dia - pd.Timedelta(days=7)) & (da_zona.hora < dia)
                     & (da_zona.hora.dt.hour == int(hora))]
    return ValoresPrevistos(float(prev.demanda_prevista.iloc[0]), float(prev.demanda.iloc[0]), float(S[0, hora]),
                            float(p[0, hora]), bool(semana.demanda.sum() > 0))


def simular(demanda: float, oferta: float, tarifa: float, par: Parametros | None = None) -> dict:
    """Preço recomendado pelos dois métodos. Se um falhar, o outro continua (UC-01)."""
    inst = instancia_unica(D=demanda, S=oferta, p=tarifa, par=par)
    saida = {}
    for nome, resolver in (("exato", lambda: resolver_exato(inst, "NL", tempo_limite=30)),
                           ("ga", lambda: resolver_metaheuristica(inst, GA_SIMULADOR))):
        try:
            r = resolver()
            if not r.ok:
                saida[nome] = {"ok": False, "motivo": r.status}
                continue
            m = float(r.preco[0, 0])
            av = avaliar(inst, r.preco)
            saida[nome] = {"ok": True, "multiplicador": m, "preco": m * tarifa, "tempo_s": r.tempo_s,
                           "objetivo": av.objetivo, "receita": av.receita, "atendidas": float(av.atendidas[0, 0]),
                           "fila_excedente": float(av.excesso_fila[0, 0])}
        except Exception as exc:  # o simulador mostra qual método falhou em vez de cair
            saida[nome] = {"ok": False, "motivo": str(exc)}
    return saida


def curva_de_reacao(demanda: float, oferta: float, par: Parametros | None = None) -> pd.DataFrame:
    """Multiplicador ótimo quando a demanda varia, para três níveis de oferta (fórmula de equilíbrio, T-005)."""
    par = par or Parametros()
    demandas = np.linspace(0.0, max(2.0 * demanda, 2.0 * oferta, 10.0), 101)
    return pd.concat([pd.DataFrame({"demanda": demandas, "multiplicador": preco_equilibrio(demandas, oferta * f, par),
                                    "oferta": rotulo})
                      for f, rotulo in ((0.8, "oferta −20%"), (1.0, "oferta escolhida"), (1.2, "oferta +20%"))],
                     ignore_index=True)


def curva_do_dia(tabela, previsoes, zona: int, dia, par: Parametros | None = None) -> pd.DataFrame:
    """Multiplicador ótimo em cada hora do dia, com a demanda prevista."""
    dia = pd.Timestamp(dia).normalize()
    _, S = referencias_ate_a_vespera(tabela, dia, [zona])
    prev = previsoes[(previsoes.zona == zona) & (previsoes.hora >= dia)
                     & (previsoes.hora < dia + pd.Timedelta(days=1))].sort_values("hora")
    horas = prev.hora.dt.hour.to_numpy()
    return pd.DataFrame({"hora": horas, "demanda_prevista": prev.demanda_prevista.to_numpy(),
                         "multiplicador": preco_equilibrio(prev.demanda_prevista.to_numpy(), S[0, horas], par)})
