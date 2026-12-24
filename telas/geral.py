import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from painel.contas import classe_do_cardapio, com_valores, lucro_por_mes, numero, reais, variacao
from painel.tela import AZUL, OURO, aviso_exemplo, grafico, meses_br, periodo

st.title("Visão geral")
aviso_exemplo()
t, a, texto = periodo()
v, va = com_valores(t["vendas"]), com_valores(a["vendas"])
gente, gente_a = t["clientes"].clientes.sum(), a["clientes"].clientes.sum()
rec, rec_a = v.receita.sum(), va.receita.sum()
st.markdown(f"**{texto}**" + (", comparado com o período anterior do mesmo tamanho" if rec_a else ""))
c = st.columns(4)
c[0].metric("Vendas", reais(rec), variacao(rec, rec_a), border=True)
c[1].metric("Clientes", numero(gente), variacao(gente, gente_a), border=True)
tk, tk_a = rec / gente if gente else 0, rec_a / gente_a if gente_a else 0
c[2].metric("Gasto por cliente", reais(tk, True), variacao(tk, tk_a), border=True)
liq = lucro_por_mes(t["vendas"], t["despesas"], t["equipe"], st.session_state.encargos / 100)
c[3].metric("Lucro líquido", reais(liq.liquido.sum()), f"{liq.liquido.sum() / rec * 100:.1f}% das vendas".replace(".", ","), delta_color="off", delta_arrow="off", border=True)

st.subheader("Vendas por dia")
d = v.groupby("data").receita.sum()
d = d.reindex(pd.date_range(d.index.min(), d.index.max()), fill_value=0)
f = go.Figure(go.Bar(x=d.index, y=d, marker_color=AZUL, name="Vendas do dia", hovertemplate="%{x|%d/%m/%Y}<br>R$ %{y:,.2f}<extra></extra>"))
if len(d) >= 14:
    f.add_scatter(x=d.index, y=d.rolling(7).mean(), line=dict(color=OURO, width=3), name="Média de 7 dias", hovertemplate="média R$ %{y:,.0f}<extra></extra>")
grafico(meses_br(f) if len(d) > 120 else f.update_xaxes(tickformat="%d/%m"), 320, moeda=True)

e, dr = st.columns(2, gap="large")
with e:
    st.subheader("O que mais deu lucro")
    m = classe_do_cardapio(t["vendas"]).head(8)[::-1]
    grafico(go.Figure(go.Bar(x=m.lucro, y=m["item"], orientation="h", marker_color=AZUL, hovertemplate="%{y}<br>R$ %{x:,.0f} de lucro bruto<extra></extra>")).update_xaxes(tickprefix="R$ ", tickformat=",.0f", nticks=5), 330)
with dr:
    st.subheader("Para olhar hoje")
    from painel.contas import compras, preve_clientes
    from painel.dados import tabelas
    falta = compras(tabelas()["estoque"], 3)
    falta = falta[falta.situacao != "Em dia"]
    st.markdown(f"**{len(falta)} produtos** no fim ou abaixo do mínimo" + (f": {', '.join(falta.produto.head(4))}." if len(falta) else "."))
    st.page_link("telas/estoque.py", label="Montar a lista de compras")
    p = preve_clientes(tabelas()["clientes"])
    if p:
        x = p[0].iloc[p[0].clientes.head(7).argmax()]
        st.markdown(f"O dia mais cheio da próxima semana deve ser **{x['data']:%d/%m}**, com cerca de **{numero(x.clientes)} clientes**.")
        st.page_link("telas/previsao.py", label="Ver a previsão")
    r = tabelas()["reservas"]
    ag = r[r.situacao == "Aguardando"]
    st.markdown(f"**{len(ag)} reservas** esperando confirmação, {int(ag.pessoas.sum())} pessoas ao todo.")
    st.page_link("telas/reservas.py", label="Responder às reservas")
