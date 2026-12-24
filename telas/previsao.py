import math

import plotly.graph_objects as go
import streamlit as st

from painel.contas import SEMANA, numero, preve_clientes
from painel.dados import csv, tabelas
from painel.tela import AZUL, CLARO, TINTA, aviso_exemplo, grafico

st.title("Previsão de clientes")
aviso_exemplo()
cl = tabelas()["clientes"]
p = preve_clientes(cl)
if p is None:
    st.info("A previsão precisa de pelo menos 90 dias de clientes registrados.")
    st.stop()
f, erro = p
h = cl.groupby("data").clientes.sum().tail(28)
c = st.columns(3)
x = f.iloc[f.clientes.argmax()]
c[0].metric("Próximos 14 dias", f"{numero(f.clientes.sum())} clientes", border=True)
c[1].metric("Dia mais cheio", f"{SEMANA[x['data'].day_of_week]}, {x['data']:%d/%m}", border=True)
c[2].metric("Erro médio da conta", f"{erro * 100:.0f}%", help="Quanto a mesma conta errou nos últimos 56 dias, sempre com 14 dias de antecedência.", border=True)
g = go.Figure(go.Bar(x=h.index, y=h, marker_color=AZUL, name="Aconteceu", hovertemplate="%{x|%d/%m}: %{y} clientes<extra></extra>"))
g.add_bar(x=f["data"], y=f.clientes, marker_color=CLARO, name="Previsto", error_y=dict(type="data", symmetric=False, array=f["max"] - f.clientes, arrayminus=f.clientes - f["min"], color=TINTA, thickness=1.3), hovertemplate="%{x|%d/%m}: cerca de %{y:.0f}<extra></extra>")
grafico(g.update_xaxes(tickformat="%d/%m"), 360)

st.subheader("Quanta gente escalar")
a, b = st.columns(2)
por = a.number_input("Clientes que cada atendente dá conta por dia", 5, 200, 30, 5)
folga = b.toggle("Escalar pelo pior caso", help="Usa o topo da faixa em vez do valor previsto.")
f["atendentes"] = [max(1, math.ceil(v / por)) if v >= 1 else 0 for v in (f["max"] if folga else f.clientes)]
f["dia"] = [SEMANA[d.day_of_week] for d in f["data"]]
tab = f[["data", "dia", "clientes", "min", "max", "atendentes"]].copy()
tab[["clientes", "min", "max"]] = tab[["clientes", "min", "max"]].round(0)
st.dataframe(tab, hide_index=True, width="stretch", column_config={"data": st.column_config.DateColumn("Data", format="DD/MM"), "dia": "Dia", "clientes": st.column_config.NumberColumn("Clientes", format="%.0f"), "min": st.column_config.NumberColumn("De", format="%.0f"), "max": st.column_config.NumberColumn("Até", format="%.0f"), "atendentes": "Atendentes"})
st.download_button("Baixar escala", csv(tab), "previsao.csv", "text/csv", icon=":material/download:")
with st.expander("Como a conta é feita"):
    st.markdown("Para cada dia, a previsão é a média das últimas seis vezes que aquele dia da semana aconteceu, com mais peso nas recentes. Depois a mesma conta é refeita para os últimos 56 dias, usando só o que já se sabia 14 dias antes. A diferença entre o previsto e o que aconteceu vira a faixa. Feriado, chuva e festa na cidade não entram.")
