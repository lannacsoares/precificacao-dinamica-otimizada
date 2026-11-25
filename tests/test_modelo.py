"""Testes das tarefas 1.4 e 1.5 (T-005 e reprodutibilidade, NFR-03)."""
import numpy as np
import pytest

from precificacao import (Parametros, Instancia, ParametrosGA, comparar, instancia_unica,
                          preco_equilibrio, resolver_exato, resolver_metaheuristica)
from precificacao.avaliacao import avaliar


def test_caso_pequeno_conferido_a_mao():
    """D=300, S=100, p=20: o equilíbrio é (300/100)^(1/2) = 1,732; com x inteiro o ótimo é x=131 e m=1,7366."""
    inst = instancia_unica(D=300, S=100, p=20)
    assert preco_equilibrio(300, 100) == pytest.approx(1.732, abs=1e-3)
    r = resolver_exato(inst, "MINLP", tempo_limite=60)
    assert r.ok and r.status == "optimal"
    # à mão: x=132 é inviável (precisa m>=1,7424 pela oferta e m<=1,7336 pela demanda); x=131 dá m<=1,7366
    assert r.atendidas[0, 0] == 131
    assert r.preco[0, 0] == pytest.approx(1.7366, abs=2e-3)
    assert r.objetivo == pytest.approx(20 * 1.7366 * 131, rel=2e-3)


@pytest.mark.parametrize("D,S", [(50, 100), (100, 100), (300, 100), (900, 100), (4000, 100)])
def test_T005_otimo_do_solver_bate_com_a_formula_de_equilibrio(D, S):
    """Uma zona e uma hora isoladas: o ótimo é m* = clip((D/S)^(1/(ε+η)), m_min, m_max)."""
    inst = instancia_unica(D=D, S=S, p=25)
    esperado = float(preco_equilibrio(D, S))
    for classe, tol in [("NL", 1e-3), ("MINLP", 0.01), ("L", 0.06)]:   # L usa faixas de 0,1
        r = resolver_exato(inst, classe, tempo_limite=60)
        assert r.ok, (classe, r.status)
        assert r.preco[0, 0] == pytest.approx(esperado, abs=max(tol, 0.0) * max(1.0, esperado)) or \
            abs(r.preco[0, 0] - esperado) <= tol * 2, (classe, r.preco[0, 0], esperado)


def test_resultado_exato_e_reproduzivel():
    inst = instancia_unica(D=250, S=120)
    a = resolver_exato(inst, "MINLP", tempo_limite=60)
    b = resolver_exato(inst, "MINLP", tempo_limite=60)
    assert np.array_equal(a.preco, b.preco) and a.objetivo == b.objetivo


def test_ga_mesma_semente_mesmo_resultado_e_semente_diferente_difere():
    rng = np.random.default_rng(0)
    inst = Instancia([1, 2], 20 + 5 * rng.random((2, 6)), 80 + 120 * rng.random((2, 6)),
                     np.full((2, 6), 100.0))
    ga = ParametrosGA(populacao=40, geracoes=30, semente=7)
    a, b = resolver_metaheuristica(inst, ga), resolver_metaheuristica(inst, ga)
    assert np.array_equal(a.preco, b.preco) and np.array_equal(a.convergencia, b.convergencia)
    c = resolver_metaheuristica(inst, ParametrosGA(populacao=40, geracoes=30, semente=8))
    assert not np.array_equal(a.preco, c.preco)


def test_ga_respeita_limites_e_convergencia_nao_piora():
    inst = Instancia([1], 25 * np.ones((1, 8)), 60 + 40 * np.arange(8)[None, :], np.full((1, 8), 100.0))
    r = resolver_metaheuristica(inst, ParametrosGA(populacao=40, geracoes=40))
    assert (r.preco >= inst.par.m_min - 1e-9).all() and (r.preco <= inst.par.m_max + 1e-9).all()
    assert (np.diff(r.convergencia) >= -1e-9).all()      # elitismo: a melhor aptidão nunca cai
    assert r.violacao_suavizacao == pytest.approx(0.0, abs=1e-6)


def test_ga_perto_do_exato_numa_janela_pequena():
    """Mesma instância (1 zona, 4 horas) para o Couenne (MINLP) e para o AG."""
    D = np.array([[90.0, 130.0, 210.0, 160.0]])
    inst = Instancia([1], np.full((1, 4), 24.0), D, np.full((1, 4), 100.0))
    ex = resolver_exato(inst, "MINLP", tempo_limite=120)
    ga = resolver_metaheuristica(inst, ParametrosGA(populacao=100, geracoes=300))
    comp = comparar(inst, ex, ga)
    assert ex.ok and comp["gap_objetivo_pct"] < 1.0


def test_suavizacao_r4_limita_o_salto_e_exato_ainda_viavel():
    par = Parametros(delta=0.05)
    inst = Instancia([1], np.full((1, 6), 25.0), np.array([[30, 60, 120, 300, 300, 100.0]]),
                     np.full((1, 6), 100.0), par)
    r = resolver_exato(inst, "NL")
    assert r.ok and np.abs(np.diff(r.preco)).max() <= par.delta + 1e-5
    livre = preco_equilibrio(inst.D, inst.S, par)
    assert np.abs(np.diff(livre)).max() > par.delta     # sem R4 o salto seria maior: a restrição está ativa


def test_parametros_invalidos():
    with pytest.raises(ValueError):
        Parametros(epsilon=0.9)


def test_avaliar_penaliza_fila_alem_do_limite():
    inst = instancia_unica(D=1000, S=100)
    barato = avaliar(inst, np.array([[0.8]]))
    assert barato.penalidade_fila > 0 and barato.excesso_fila[0, 0] > 0
