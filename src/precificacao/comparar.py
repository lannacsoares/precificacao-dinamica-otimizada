"""Comparação simples entre a solução exata e a metaheurística na mesma instância (A1).

A comparação completa (memória, convergência, sensibilidade) é da tarefa 2.4.
"""
from __future__ import annotations

import numpy as np

from .parametros import Instancia


def comparar(inst: Instancia, exato, ga) -> dict:
    """Diferença de objetivo (gap), de preço e de tempo entre o resultado exato e o do AG."""
    gap = 100.0 * (exato.objetivo - ga.objetivo) / abs(exato.objetivo)
    dif = np.abs(ga.preco - exato.preco)
    return {
        "objetivo_exato": exato.objetivo,
        "objetivo_ga": ga.objetivo,
        "gap_objetivo_pct": gap,
        "dif_preco_media": float(dif.mean()),
        "dif_preco_max": float(dif.max()),
        "tempo_exato_s": exato.tempo_s,
        "tempo_ga_s": ga.tempo_s,
        "solver": exato.solver,
        "classe": exato.classe,
    }
