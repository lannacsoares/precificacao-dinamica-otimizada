"""Testes da tarefa 2.3: cálculos do simulador e o aplicativo sem navegador."""
from pathlib import Path

import pytest

from precificacao.modelo_exato import preco_equilibrio
from precificacao.simulador import curva_de_reacao, simular

RAIZ = Path(__file__).resolve().parents[1]
TABELA = RAIZ / "resultados" / "tabela_regiao_hora.parquet"


@pytest.mark.parametrize("D,S", [(0, 100), (60, 100), (100, 100), (300, 100), (4000, 100)])
def test_os_dois_metodos_chegam_ao_preco_de_equilibrio(D, S):
    r = simular(D, S, 20.0)
    assert r["exato"]["ok"] and r["ga"]["ok"]
    if D > 0:  # sem demanda qualquer preço dá o mesmo objetivo (zero)
        esperado = float(preco_equilibrio(D, S))
        assert r["exato"]["multiplicador"] == pytest.approx(esperado, abs=0.01)
        # até 1% (D-009); o objetivo pode ser negativo quando a fila é muito maior que a oferta
        assert r["ga"]["objetivo"] >= r["exato"]["objetivo"] - 0.01 * abs(r["exato"]["objetivo"])
        assert r["ga"]["multiplicador"] == pytest.approx(esperado, abs=0.05)


def test_preco_sobe_com_a_demanda_e_cai_com_a_oferta():
    c = curva_de_reacao(100, 100)
    for _, g in c.groupby("oferta"):
        assert (g.sort_values("demanda").multiplicador.diff().dropna() >= -1e-12).all()
    no_fim = c[c.demanda == c.demanda.max()].set_index("oferta").multiplicador
    assert no_fim["oferta −20%"] >= no_fim["oferta escolhida"] >= no_fim["oferta +20%"]


@pytest.mark.skipif(not TABELA.exists(), reason="tabela de região por hora ausente")
def test_aplicativo_abre_e_recalcula_quando_a_demanda_muda():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(RAIZ / "app" / "simulador.py"), default_timeout=180).run()
    assert not app.exception
    assert [m.label for m in app.metric][:2] == ["Solver exato (Ipopt)", "Metaheurística (AG)"]
    antes = app.metric[0].value
    previsto = app.number_input[0].value
    app.number_input[0].set_value(previsto * 3).run()
    assert not app.exception and app.metric[0].value != antes
    app.button[0].click().run()
    assert app.number_input[0].value == previsto and app.metric[0].value == antes


def test_se_um_metodo_falha_o_outro_continua(monkeypatch):
    import precificacao.simulador as sim

    def quebrado(*a, **k):
        raise RuntimeError("solver fora do ar")

    monkeypatch.setattr(sim, "resolver_exato", quebrado)
    r = sim.simular(300, 100, 20.0)
    assert not r["exato"]["ok"] and "solver fora do ar" in r["exato"]["motivo"]
    assert r["ga"]["ok"]


@pytest.mark.skipif(not TABELA.exists(), reason="tabela de região por hora ausente")
def test_aplicativo_avisa_quando_nao_ha_corridas():
    import pandas as pd
    from streamlit.testing.v1 import AppTest

    # uma zona e uma hora sem nenhuma corrida nos 7 dias anteriores a 25/08
    t = pd.read_parquet(TABELA)
    semana = t[(t.hora >= "2026-08-18") & (t.hora < "2026-08-25")]
    soma = semana.groupby(["zona", semana.hora.dt.hour]).demanda.sum()
    zona, hora = soma[soma == 0].index[0]

    app = AppTest.from_file(str(RAIZ / "app" / "simulador.py"), default_timeout=180).run()
    nomes = t.drop_duplicates("zona").set_index("zona")
    app.selectbox[0].select_index(app.selectbox[0].options.index(f"{nomes.nome_zona[zona]} ({nomes.bairro[zona]})"))
    app.slider[0].set_value(int(hora)).run()
    assert not app.exception
    assert [w.value for w in app.warning] == ["Não há corridas registradas para essa região e esse horário."]
