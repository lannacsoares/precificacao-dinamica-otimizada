"""Simulador e dashboard (tarefa 2.3). Rodar na pasta do projeto: streamlit run app/simulador.py"""
from __future__ import annotations

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from precificacao.pipeline import CENARIOS, DIAS_TESTE
from precificacao.previsao import prever_demanda
from precificacao.simulador import curva_de_reacao, curva_do_dia, simular, valores_previstos

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "resultados"
COMPARACAO = RESULTADOS / "comparacao"

st.set_page_config(page_title="Precificação dinâmica", layout="wide")


@st.cache_data(show_spinner="Carregando os dados...")
def carregar_tabela() -> pd.DataFrame:
    return pd.read_parquet(RESULTADOS / "tabela_regiao_hora.parquet")


@st.cache_data(show_spinner="Treinando o modelo de previsão...")
def carregar_previsoes() -> pd.DataFrame:
    return prever_demanda(carregar_tabela())


@st.cache_data(show_spinner="Calculando o preço...")
def calcular(demanda: float, oferta: float, tarifa: float) -> dict:
    return simular(demanda, oferta, tarifa)


def ler(caminho: Path, notebook: str) -> pd.DataFrame | None:
    if not caminho.exists():
        st.info(f"Sem dados para esta parte. Rode o notebook `notebooks/{notebook}`.")
        return None
    return pd.read_csv(caminho)


def linhas(dados: pd.DataFrame, x: str, y: str, cor: str | None = None, titulo_x: str = "", titulo_y: str = "",
           zero: bool = False):
    codificacao = {"x": alt.X(x, title=titulo_x or None),
                   "y": alt.Y(y, title=titulo_y or None, scale=alt.Scale(zero=zero))}
    if cor:
        codificacao["color"] = alt.Color(cor, title=None, legend=alt.Legend(orient="bottom"))
    return alt.Chart(dados).mark_line().encode(**codificacao)


# ------------------------------------------------------------------ simulador

def aba_simulador(tabela: pd.DataFrame, previsoes: pd.DataFrame) -> None:
    zonas = tabela.drop_duplicates("zona").set_index("zona")
    volume = tabela.groupby("zona")["demanda"].sum().sort_values(ascending=False)
    controles, resultados = st.columns([1, 2.4], gap="large")

    with controles:
        st.subheader("Controles")
        zona = st.selectbox("Região", list(volume.index),
                            format_func=lambda z: f"{zonas.nome_zona[z]} ({zonas.bairro[z]})")
        dia = st.selectbox("Dia", list(DIAS_TESTE), format_func=lambda d: d.strftime("%d/%m/%Y"))
        hora = st.slider("Horário", 0, 23, 18, format="%d h")
        try:
            v = valores_previstos(tabela, previsoes, zona, dia, hora)
        except ValueError:
            v = None
        if v is None or not v.ha_corridas:
            with resultados:
                st.warning("Não há corridas registradas para essa região e esse horário.")
            return
        sufixo = f"{zona}_{dia:%d}_{hora}"
        chave_d, chave_s = f"demanda_{sufixo}", f"oferta_{sufixo}"
        prevista, oferta_ref = int(round(v.demanda)), max(1, int(round(v.oferta)))
        st.session_state.setdefault(chave_d, prevista)
        st.session_state.setdefault(chave_s, oferta_ref)

        def restaurar():
            st.session_state[chave_d], st.session_state[chave_s] = prevista, oferta_ref

        demanda = st.number_input("Demanda (corridas na hora)", min_value=0, step=10, key=chave_d)
        oferta = st.number_input("Oferta (corridas que os motoristas atendem)", min_value=1, step=10, key=chave_s)
        st.button("Restaurar previsão", on_click=restaurar)
        st.caption(f"Previsão do modelo: {prevista} corridas. Demanda que ocorreu: {v.observada:.0f}. "
                   f"Tarifa de referência: US$ {v.tarifa:.2f}.")

    r = calcular(float(demanda), float(oferta), v.tarifa)
    with resultados:
        st.subheader("Preço recomendado")
        colunas = st.columns(3)
        for coluna, chave, nome in ((colunas[0], "exato", "Solver exato (Ipopt)"),
                                    (colunas[1], "ga", "Metaheurística (AG)")):
            x = r[chave]
            if x["ok"]:
                coluna.metric(nome, f"US$ {x['preco']:.2f}")
                coluna.caption(f"multiplicador {x['multiplicador']:.2f} · {x['atendidas']:.0f} corridas atendidas · "
                               f"{x['tempo_s']:.2f} s")
            else:
                coluna.error(f"{nome} não chegou a uma solução: {x['motivo']}")
        if r["exato"]["ok"] and r["ga"]["ok"]:
            dif = 100 * (r["ga"]["preco"] - r["exato"]["preco"]) / r["exato"]["preco"]
            colunas[2].metric("Diferença de preço", f"{dif:+.2f} %")

        st.subheader("Como o preço reage")
        curva = curva_de_reacao(float(demanda), float(oferta))
        grafico = linhas(curva, "demanda:Q", "multiplicador:Q", "oferta:N", "demanda", "multiplicador ótimo")
        pontos = pd.DataFrame([{"demanda": demanda, "multiplicador": r[k]["multiplicador"], "método": n}
                               for k, n in (("exato", "solver exato"), ("ga", "metaheurística")) if r[k]["ok"]])
        if not pontos.empty:
            # cor que aparece tanto no tema claro quanto no escuro
            grafico += alt.Chart(pontos).mark_point(size=220, filled=False, color="#f59e0b", strokeWidth=3).encode(
                x="demanda:Q", y="multiplicador:Q", shape=alt.Shape("método:N", title=None))
        st.altair_chart(grafico, width="stretch")
        st.caption("Linhas: fórmula de equilíbrio, a mesma que o solver reproduz para uma zona e uma hora. "
                   "Marcas: o preço calculado por cada método com os valores escolhidos.")

        st.markdown("**Ao longo do dia**, com a demanda prevista")
        dia_todo = curva_do_dia(tabela, previsoes, zona, dia)
        st.altair_chart(linhas(dia_todo, "hora:Q", "multiplicador:Q", titulo_x="hora do dia",
                               titulo_y="multiplicador ótimo").properties(height=200), width="stretch")


# ------------------------------------------------------------------ dashboard

def aba_resultados(tabela: pd.DataFrame, previsoes: pd.DataFrame) -> None:
    st.caption("Uber em Nova York, agosto de 2026 (TLC, HVFHV). Semana de teste: 25 a 31/08. "
               "O impacto é simulado no modelo: a reação das pessoas ao preço é assumida, não medida.")

    # --- previsão
    st.header("1. Previsão de demanda")
    erro = ler(RESULTADOS / "erro_previsao_recorte.csv", "A2_precificacao_dinamica.ipynb")
    if erro is not None:
        erro = erro.rename(columns={erro.columns[0]: "recorte", erro.columns[1]: "método"})
        todas = erro[erro.recorte == "todas as zonas"].set_index("método")
        ml, simples = todas.loc["previsão ML"], todas.loc["previsão simples"]
        a, b = st.columns(2)
        a.metric("MAE do modelo de ML (corridas/hora)", f"{ml['MAE']:.2f}",
                 f"{100 * (ml['MAE'] / simples['MAE'] - 1):+.1f}% sobre a referência", delta_color="inverse")
        b.metric("WAPE do modelo de ML", f"{ml['WAPE (%)']:.1f}%",
                 f"{ml['WAPE (%)'] - simples['WAPE (%)']:+.1f} p.p. sobre a referência", delta_color="inverse")
        st.dataframe(erro.round(2), hide_index=True)
    zonas = tabela.drop_duplicates("zona").set_index("zona")
    volume = tabela.groupby("zona")["demanda"].sum().sort_values(ascending=False)
    zona = st.selectbox("Previsto e ocorrido na zona", list(volume.index),
                        format_func=lambda z: f"{zonas.nome_zona[z]} ({zonas.bairro[z]})")
    serie = previsoes[previsoes.zona == zona].rename(columns={"demanda": "ocorrida", "demanda_prevista": "prevista"})
    serie = serie.melt(id_vars="hora", value_vars=["ocorrida", "prevista"], var_name="série", value_name="corridas")
    st.altair_chart(linhas(serie, "hora:T", "corridas:Q", "série:N", titulo_y="corridas por hora"), width="stretch")

    # --- impacto
    st.header("2. Impacto da decisão de preço")
    resumo = ler(RESULTADOS / "impacto_resumo.csv", "A2_precificacao_dinamica.ipynb")
    detalhe = ler(RESULTADOS / "impacto_cenarios.csv", "A2_precificacao_dinamica.ipynb")
    if resumo is not None and detalhe is not None:
        exato = resumo[resumo.metodo != "algoritmo genético"].set_index("cenario").loc[CENARIOS].reset_index()
        ml = exato[exato.cenario == "previsão ML"].iloc[0]
        a, b, c = st.columns(3)
        a.metric("Objetivo com a previsão ML", f"US$ {ml.objetivo:,.0f}",
                 f"{ml.ganho_objetivo_pct:+.1f}% sobre não otimizar")
        b.metric("Receita", f"US$ {ml.receita:,.0f}", f"{ml.ganho_receita_pct:+.1f}%")
        c.metric("Corridas atendidas", f"{ml.atendidas:,.0f}", f"{ml.ganho_atendidas_pct:+.1f}%")
        simples = exato[exato.cenario == "previsão simples"].iloc[0]
        dias = detalhe[detalhe.metodo == "exato"].pivot(index="dia", columns="cenario", values="objetivo")
        melhor = "acima" if ml.objetivo > simples.objetivo else "abaixo"
        st.markdown(f"**ML contra previsão simples:** na semana, o objetivo com o ML ficou **{melhor}** "
                    f"({ml.ganho_objetivo_pct:+.1f}% contra {simples.ganho_objetivo_pct:+.1f}% sobre não otimizar); "
                    f"o ML decidiu melhor em {(dias['previsão ML'] > dias['previsão simples']).sum()} de "
                    f"{len(dias)} dias. Prever com menos erro não garante decidir melhor.")
        barras = alt.Chart(exato).mark_bar().encode(
            x=alt.X("ganho_objetivo_pct:Q", title="ganho do objetivo sobre não otimizar (%)"),
            y=alt.Y("cenario:N", sort=CENARIOS, title=None))
        st.altair_chart(barras, width="stretch")
        st.dataframe(resumo.round(2), hide_index=True)
        por_dia = detalhe[detalhe.metodo != "algoritmo genético"]
        st.altair_chart(linhas(por_dia, "dia:O", "objetivo:Q", "cenario:N", titulo_y="objetivo (US$)"),
                        width="stretch")

    # --- comparação
    st.header("3. Solver exato contra algoritmo genético")
    qualidade = ler(COMPARACAO / "qualidade.csv", "A2_comparacao.ipynb")
    if qualidade is None:
        return
    q = qualidade.iloc[0]
    a, b, c = st.columns(3)
    a.metric("Diferença do AG para o Ipopt", f"{q.gap_ga_exato_pct:.3f}%", "limite aceito: 1%", delta_color="off")
    b.metric("Ipopt abaixo do teto", f"{q.exato_abaixo_do_teto_pct:.3f}%")
    c.metric("Diferença média de preço", f"{q.dif_preco_media:.3f}", "no multiplicador", delta_color="off")

    recursos = ler(COMPARACAO / "recursos.csv", "A2_comparacao.ipynb")
    if recursos is not None:
        st.subheader("Tempo, CPU e memória (mediana de 3 execuções)")
        st.dataframe(recursos.groupby("metodo")[["tempo_s", "cpu_s", "memoria_pico_mb", "memoria_extra_mb"]]
                     .median().round(2))

    convergencia = ler(COMPARACAO / "convergencia.csv", "A2_comparacao.ipynb")
    if convergencia is not None:
        st.subheader("Convergência")
        longo = convergencia.rename(columns={"melhor": "AG (melhor)", "exato": "Ipopt", "teto": "teto"}).melt(
            id_vars="geracao", value_vars=["AG (melhor)", "Ipopt", "teto"], var_name="série", value_name="objetivo")
        st.altair_chart(linhas(longo, "geracao:Q", "objetivo:Q", "série:N", "geração", "objetivo (US$)"),
                        width="stretch")

    curvas = ler(COMPARACAO / "exploracao_curvas.csv", "A2_comparacao.ipynb")
    execucoes = ler(COMPARACAO / "exploracao_execucoes.csv", "A2_comparacao.ipynb")
    if curvas is not None and execucoes is not None:
        st.subheader("Exploração × intensificação")
        media = curvas.groupby(["configuracao", "geracao"], as_index=False)["melhor"].mean()
        media = media[media.geracao >= 20]
        st.altair_chart(linhas(media, "geracao:Q", "melhor:Q", "configuracao:N", "geração (a partir da 20ª)",
                               "melhor objetivo, média das sementes"), width="stretch")
        st.dataframe(execucoes.groupby("configuracao", sort=False)[["gap_pct", "geracao_em_1pct", "tempo_s"]]
                     .mean().round(3))

    sens = ler(COMPARACAO / "sensibilidade.csv", "A2_comparacao.ipynb")
    if sens is not None:
        st.subheader("Sensibilidade (um parâmetro por vez, 25/08)")
        st.dataframe(sens[["parametro", "valor", "objetivo_exato", "objetivo_ga", "gap_ga_exato_pct",
                           "preco_medio_exato", "atendidas_exato"]].round(3), hide_index=True)

    horas = ler(COMPARACAO / "preco_por_hora.csv", "A2_comparacao.ipynb")
    if horas is not None:
        longo = horas.rename(columns={"preco_exato": "Ipopt", "preco_ga": "AG"}).melt(
            id_vars="hora", value_vars=["Ipopt", "AG"], var_name="método", value_name="multiplicador")
        st.altair_chart(linhas(longo, "hora:Q", "multiplicador:Q", "método:N", "hora do dia",
                               "multiplicador médio"), width="stretch")

    elast = ler(COMPARACAO / "impacto_por_elasticidade.csv", "A2_comparacao.ipynb")
    if elast is not None:
        st.subheader("Quanto o ganho da semana depende da elasticidade assumida")
        st.dataframe(elast[["elasticidade", "cenario", "ganho_objetivo_pct", "ganho_receita_pct",
                            "ganho_atendidas_pct", "preco_medio"]].round(2), hide_index=True)


st.title("Precificação dinâmica")
simulador_tab, resultados_tab = st.tabs(["Simulador", "Resultados"])
dados, prev = carregar_tabela(), carregar_previsoes()
with simulador_tab:
    aba_simulador(dados, prev)
with resultados_tab:
    aba_resultados(dados, prev)
