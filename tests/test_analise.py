"""Testes da tarefa 2.4: teto de referência, medição de recursos e variações."""
import numpy as np
import pytest

from precificacao import Instancia, ParametrosGA, resolver_exato
from precificacao.analise import (cenarios_de_sensibilidade, explorar_intensificar, ler_instancia, medir_recursos,
                                  salvar_instancia, teto_sem_suavizacao)
from precificacao.avaliacao import avaliar


def _instancia(semente=0):
    rng = np.random.default_rng(semente)
    return Instancia([1, 2], rng.uniform(15, 25, (2, 4)), rng.uniform(50, 300, (2, 4)),
                     rng.uniform(80, 150, (2, 4)))


def test_teto_nao_e_superado_por_nenhum_preco():
    inst = _instancia()
    teto = teto_sem_suavizacao(inst)
    rng = np.random.default_rng(1)
    for _ in range(300):
        assert avaliar(inst, rng.uniform(0.8, 3.0, inst.shape), inteiro=False).objetivo <= teto + 1e-6
    # busca fina, um preço comum a todas as células
    for m in np.linspace(0.8, 3.0, 500):
        assert avaliar(inst, np.full(inst.shape, m), inteiro=False).objetivo <= teto + 1e-6
    ex = resolver_exato(inst, "NL")
    assert avaliar(inst, ex.preco).objetivo <= teto + 1e-6


def test_instancia_salva_e_lida_e_a_mesma(tmp_path):
    inst = _instancia()
    salvar_instancia(inst, tmp_path / "i.npz")
    outra = ler_instancia(tmp_path / "i.npz")
    assert outra.zonas == inst.zonas and outra.par == inst.par
    np.testing.assert_array_equal(outra.D, inst.D)


def test_medicao_conta_o_processo_do_solver():
    r = medir_recursos(_instancia(), repeticoes=1, metodos=("exato",)).iloc[0]
    assert r.ok and r.tempo_s > 0 and r.cpu_s > 0 and r.memoria_pico_mb > 0
    assert r.processos >= 2  # o Python e o Ipopt


def test_sensibilidade_muda_um_parametro_por_vez():
    inst = _instancia()
    casos = {(p, v): i for p, v, i in cenarios_de_sensibilidade(inst)}
    np.testing.assert_allclose(casos[("demanda (fator)", 1.2)].D, 1.2 * inst.D)
    np.testing.assert_allclose(casos[("demanda (fator)", 1.2)].S, inst.S)
    assert casos[("elasticidade da demanda", 2.0)].par.epsilon == 2.0


def test_explorar_intensificar_roda_cada_configuracao_e_semente():
    inst = _instancia()
    resumo, curvas = explorar_intensificar(inst, teto_sem_suavizacao(inst), sementes=(1, 2),
                                           base=ParametrosGA(populacao=20, geracoes=5))
    assert len(resumo) == 6 and len(curvas) == 6 * 6
