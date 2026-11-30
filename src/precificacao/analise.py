"""Etapa 5 do roteiro (tarefa 2.4): solver exato contra algoritmo genético.

Recursos (tempo, CPU, memória), teto de referência, exploração contra intensificação e sensibilidade.
Para medir recursos, cada método roda num processo próprio: `python -m precificacao.analise <método> <arquivo>`.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pandas as pd

from .avaliacao import avaliar
from .metaheuristica import ParametrosGA, resolver_metaheuristica
from .modelo_exato import preco_equilibrio, resolver_exato
from .parametros import Instancia, Parametros

EXATO, GA = "exato", "algoritmo genético"

# Três pontos entre explorar (diversificar) e intensificar.
CONFIGURACOES = {
    "explora mais": dict(sigma=0.30, sigma_final=0.10, torneio=2, elite=1),
    "equilibrada (padrão)": {},
    "intensifica mais": dict(sigma=0.05, sigma_final=0.005, torneio=7, elite=20),
}
SEMENTES = (42, 1, 2)


# ---------------------------------------------------------------- referências

def teto_sem_suavizacao(inst: Instancia) -> float:
    """Limite superior do objetivo: sem a suavização (R4) e com corridas contínuas.

    Sem R4 cada zona e hora é independente, e o objetivo cresce até o preço de equilíbrio e decresce
    depois dele; logo o ótimo de cada uma é a fórmula de equilíbrio limitada a [m_min, m_max].
    """
    m = preco_equilibrio(inst.D, inst.S, inst.par)
    return avaliar(inst, m, inteiro=False).objetivo


def comparar_na_instancia(inst: Instancia, ga: ParametrosGA | None = None):
    """Roda os dois métodos e devolve (linha de resumo, resultado exato, resultado do AG)."""
    ex = resolver_exato(inst, "NL")
    if not ex.ok:
        raise RuntimeError(f"O solver exato não resolveu: {ex.status}")
    r = resolver_metaheuristica(inst, ga)
    obj_ex, obj_ga = avaliar(inst, ex.preco).objetivo, avaliar(inst, r.preco).objetivo
    teto = teto_sem_suavizacao(inst)
    linha = {"objetivo_exato": obj_ex, "objetivo_ga": obj_ga, "teto": teto,
             "gap_ga_exato_pct": 100 * (obj_ex - obj_ga) / abs(obj_ex),
             "exato_abaixo_do_teto_pct": 100 * (teto - obj_ex) / abs(teto),
             "ga_abaixo_do_teto_pct": 100 * (teto - obj_ga) / abs(teto),
             "dif_preco_media": float(np.abs(r.preco - ex.preco).mean()),
             "preco_medio_exato": float(ex.preco.mean()), "preco_medio_ga": float(r.preco.mean()),
             "atendidas_exato": float(avaliar(inst, ex.preco).atendidas.sum()),
             "atendidas_ga": float(avaliar(inst, r.preco).atendidas.sum())}
    return linha, ex, r


# ---------------------------------------------------------------- exploração x intensificação

def explorar_intensificar(inst: Instancia, referencia: float, sementes=SEMENTES, configuracoes=None,
                          base: ParametrosGA | None = None):
    """Roda cada configuração com cada semente. Devolve (resumo por execução, curvas por geração)."""
    configuracoes = CONFIGURACOES if configuracoes is None else configuracoes
    base = base or ParametrosGA()
    resumo, curvas = [], []
    for nome, mudancas in configuracoes.items():
        for semente in sementes:
            r = resolver_metaheuristica(inst, replace(base, semente=semente, **mudancas))
            perto = np.flatnonzero(r.convergencia >= referencia - 0.01 * abs(referencia))
            resumo.append({"configuracao": nome, "semente": semente, "objetivo": r.objetivo,
                           "gap_pct": 100 * (referencia - r.objetivo) / abs(referencia),
                           "geracao_em_1pct": int(perto[0]) if len(perto) else np.nan,
                           "tempo_s": r.tempo_s})
            curvas.append(pd.DataFrame({"configuracao": nome, "semente": semente,
                                        "geracao": np.arange(len(r.convergencia)),
                                        "melhor": r.convergencia, "media": r.media}))
    return pd.DataFrame(resumo), pd.concat(curvas, ignore_index=True)


# ---------------------------------------------------------------- sensibilidade

def cenarios_de_sensibilidade(inst: Instancia):
    """Um parâmetro por vez: (nome do parâmetro, valor, instância)."""
    def nova(D=1.0, S=1.0, **par):
        return Instancia(inst.zonas, inst.p, inst.D * D, inst.S * S, replace(inst.par, **par), inst.rotulo)
    yield "base", 1.0, inst
    for f in (0.8, 1.2):
        yield "demanda (fator)", f, nova(D=f)
    for f in (0.8, 1.2):
        yield "oferta (fator)", f, nova(S=f)
    for e in (1.2, 2.0):
        yield "elasticidade da demanda", e, nova(epsilon=e)


def sensibilidade(inst: Instancia, ga: ParametrosGA | None = None) -> pd.DataFrame:
    linhas = []
    for parametro, valor, i in cenarios_de_sensibilidade(inst):
        linha, _, _ = comparar_na_instancia(i, ga)
        linhas.append({"parametro": parametro, "valor": valor, **linha})
    return pd.DataFrame(linhas)


def preco_por_hora(inst: Instancia, preco_exato, preco_ga) -> pd.DataFrame:
    """Multiplicador médio das zonas em cada hora, com a razão demanda/oferta que o explica."""
    return pd.DataFrame({"hora": np.arange(inst.shape[1]),
                         "demanda_sobre_oferta": inst.D.sum(axis=0) / inst.S.sum(axis=0),
                         "preco_exato": np.asarray(preco_exato).mean(axis=0),
                         "preco_ga": np.asarray(preco_ga).mean(axis=0)})


def impacto_por_elasticidade(tabela, previsoes, valores=(1.2, 1.5, 2.0), dias=None) -> pd.DataFrame:
    """Quanto o ganho da semana (Etapa 4) depende da elasticidade assumida. Só o solver exato."""
    from .pipeline import DIAS_TESTE, executar_impacto, resumir_impacto
    saida = []
    for e in valores:
        r = executar_impacto(tabela, dias=DIAS_TESTE if dias is None else dias, par=Parametros(epsilon=e),
                             usar_ga=False, previsoes=previsoes)
        s = resumir_impacto(r)
        s.insert(0, "elasticidade", e)
        s["preco_medio"] = [r[r.cenario == c].preco_medio.mean() for c in s.cenario]
        saida.append(s)
    return pd.concat(saida, ignore_index=True)


# ---------------------------------------------------------------- tempo, CPU e memória

class _Contador:
    """CPU e pico de memória do processo e dos filhos (o Ipopt é um processo à parte).

    No Windows usa um Job Object, que também conta os filhos que já terminaram.
    """

    def __init__(self):
        if sys.platform != "win32":
            self._job = None
            return
        import ctypes
        from ctypes import wintypes as w

        class Contabil(ctypes.Structure):
            _fields_ = [(n, ctypes.c_longlong) for n in ("usuario", "kernel", "p_usuario", "p_kernel")] + \
                       [(n, w.DWORD) for n in ("falhas", "processos", "ativos", "terminados")]

        class Limite(ctypes.Structure):
            _fields_ = [("t_proc", ctypes.c_longlong), ("t_job", ctypes.c_longlong), ("flags", w.DWORD),
                        ("min_ws", ctypes.c_size_t), ("max_ws", ctypes.c_size_t), ("ativos", w.DWORD),
                        ("afinidade", ctypes.c_size_t), ("prioridade", w.DWORD), ("classe", w.DWORD)]

        class Estendido(ctypes.Structure):
            _fields_ = [("basico", Limite), ("io", ctypes.c_ulonglong * 6), ("lim_proc", ctypes.c_size_t),
                        ("lim_job", ctypes.c_size_t), ("pico_proc", ctypes.c_size_t),
                        ("pico_job", ctypes.c_size_t)]

        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateJobObjectW.restype = w.HANDLE
        k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
        k.GetCurrentProcess.restype = w.HANDLE
        k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
        k.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.c_void_p]
        self._ct, self._k, self._tipos = ctypes, k, (Contabil, Estendido)
        self._job = k.CreateJobObjectW(None, None)
        if not self._job or not k.AssignProcessToJobObject(self._job, k.GetCurrentProcess()):
            raise OSError(ctypes.get_last_error(), "não foi possível criar o Job Object")

    def _consultar(self, classe, tipo):
        info = tipo()
        if not self._k.QueryInformationJobObject(self._job, classe, self._ct.byref(info),
                                                 self._ct.sizeof(info), None):
            raise OSError(self._ct.get_last_error(), "QueryInformationJobObject falhou")
        return info

    def ler(self) -> dict:
        if self._job is None:
            import resource
            u = [resource.getrusage(q) for q in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
            return {"cpu_s": sum(x.ru_utime + x.ru_stime for x in u),
                    "pico_mb": sum(x.ru_maxrss for x in u) / 1024, "processos": np.nan}
        c = self._consultar(1, self._tipos[0])
        e = self._consultar(9, self._tipos[1])
        return {"cpu_s": (c.usuario + c.kernel) / 1e7, "pico_mb": e.pico_job / 2**20, "processos": c.processos}


def salvar_instancia(inst: Instancia, caminho) -> None:
    np.savez(caminho, p=inst.p, D=inst.D, S=inst.S, zonas=np.asarray(inst.zonas),
             par=json.dumps(asdict(inst.par)))


def ler_instancia(caminho) -> Instancia:
    with np.load(caminho, allow_pickle=False) as z:
        return Instancia(z["zonas"].tolist(), z["p"], z["D"], z["S"], Parametros(**json.loads(str(z["par"]))))


def _medir_neste_processo(metodo: str, inst: Instancia, ga: ParametrosGA | None = None) -> dict:
    from .modelo_exato import preparar_solvers
    preparar_solvers()
    contador = _Contador()
    antes = contador.ler()
    t0 = time.perf_counter()
    if metodo == "exato":
        ok = resolver_exato(inst, "NL").ok
    else:
        ok = resolver_metaheuristica(inst, ga).ok
    tempo = time.perf_counter() - t0
    depois = contador.ler()
    return {"tempo_s": tempo, "cpu_s": depois["cpu_s"] - antes["cpu_s"], "memoria_pico_mb": depois["pico_mb"],
            "memoria_extra_mb": depois["pico_mb"] - antes["pico_mb"], "processos": depois["processos"], "ok": ok}


def medir_recursos(inst: Instancia, repeticoes: int = 3, metodos=("exato", "ga")) -> pd.DataFrame:
    """Uma linha por método e repetição, cada uma num processo Python novo."""
    linhas = []
    with tempfile.TemporaryDirectory() as pasta:
        arquivo = Path(pasta) / "instancia.npz"
        salvar_instancia(inst, arquivo)
        for metodo in metodos:
            for i in range(repeticoes):
                s = subprocess.run([sys.executable, "-m", "precificacao.analise", metodo, str(arquivo)],
                                   capture_output=True, text=True)
                if s.returncode != 0:
                    raise RuntimeError(f"A medição de '{metodo}' falhou:\n{s.stderr[-2000:]}")
                linhas.append({"metodo": EXATO if metodo == "exato" else GA, "repeticao": i + 1,
                               **json.loads(s.stdout.strip().splitlines()[-1])})
    return pd.DataFrame(linhas)


if __name__ == "__main__":
    print(json.dumps(_medir_neste_processo(sys.argv[1], ler_instancia(sys.argv[2]))))
