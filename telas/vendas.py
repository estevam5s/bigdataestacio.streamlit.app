import plotly.graph_objects as go
import streamlit as st

from painel.contas import SEMANA, com_valores, numero, reais
from painel.dados import csv
from painel.tela import CORES, aviso_exemplo, grafico, meses_br, periodo

st.title("Vendas")
aviso_exemplo()
t, _, texto = periodo()
v = com_valores(t["vendas"])
with st.sidebar:
    cats = st.multiselect("Categorias", sorted(v.categoria.unique()), placeholder="Todas")
    itens = st.multiselect("Itens", sorted(v[v.categoria.isin(cats)]["item"].unique() if cats else v["item"].unique()), placeholder="Todos")
if cats:
    v = v[v.categoria.isin(cats)]
if itens:
    v = v[v["item"].isin(itens)]
if v.empty:
    st.info("Nenhuma venda com esses filtros.")
    st.stop()
st.markdown(f"**{texto}**")
c = st.columns(3)
c[0].metric("Vendas", reais(v.receita.sum()), border=True)
c[1].metric("Itens vendidos", numero(v.quantidade.sum()), border=True)
c[2].metric("Média por dia aberto", reais(v.receita.sum() / v["data"].nunique()), border=True)

aba1, aba2, aba3, aba4 = st.tabs(["Por categoria", "Dia e hora", "Itens", "Linhas"])
with aba1:
    longo = (v["data"].max() - v["data"].min()).days > 120
    g = v.groupby([v["data"].dt.to_period("M" if longo else "W").dt.start_time, "categoria"]).receita.sum().unstack(fill_value=0)
    g = g[g.sum().sort_values(ascending=False).index]
    f = go.Figure([go.Bar(x=g.index, y=g[k], name=k, marker_color=CORES[i % 6], hovertemplate=k + ": R$ %{y:,.0f}<extra></extra>") for i, k in enumerate(g)]).update_layout(barmode="stack", hovermode="x")
    st.caption("Total de cada mês" if longo else "Total de cada semana, pela segunda-feira em que ela começa")
    grafico(meses_br(f) if longo else f.update_xaxes(tickformat="%d/%m"), 380, moeda=True)
with aba2:
    st.caption("Venda média de cada hora, contando só os dias em que abriu. Quanto mais escuro, mais vende.")
    dias = v.groupby(v["data"].dt.day_of_week)["data"].nunique()
    m = v.groupby([v["data"].dt.day_of_week, "hora"]).receita.sum().unstack(fill_value=0)
    m = m.div(dias, axis=0).reindex(range(7)).fillna(0)
    f = go.Figure(go.Heatmap(z=m, x=[f"{h}h" for h in m.columns], y=SEMANA, colorscale=[[0, "#f3f5fa"], [1, "#142c66"]], xgap=3, ygap=3, colorbar=dict(tickprefix="R$ ", thickness=12), hovertemplate="%{y}, %{x}<br>R$ %{z:,.0f}<extra></extra>"))
    grafico(f.update_yaxes(autorange="reversed"), 380)
with aba3:
    g = v.groupby(["item", "categoria"], as_index=False)[["quantidade", "receita"]].sum().sort_values("receita", ascending=False)
    g["parte"] = g.receita / g.receita.sum()
    st.dataframe(g, hide_index=True, width="stretch", column_config={"item": "Item", "categoria": "Categoria", "quantidade": st.column_config.NumberColumn("Quantidade", format="localized"), "receita": st.column_config.NumberColumn("Vendas (R$)", format="localized"), "parte": st.column_config.ProgressColumn("Parte do total", format="percent", min_value=0, max_value=float(g.parte.max()))})
with aba4:
    x = v[["data", "hora", "item", "categoria", "quantidade", "preco", "receita", "atendente"]].sort_values(["data", "hora"], ascending=False)
    st.caption(f"{numero(len(x))} linhas. A tabela mostra as 1.000 mais recentes; o arquivo leva todas.")
    st.dataframe(x.head(1000), hide_index=True, width="stretch", column_config={"data": st.column_config.DateColumn("Data", format="DD/MM/YYYY"), "hora": "Hora", "item": "Item", "categoria": "Categoria", "quantidade": "Qtd.", "preco": st.column_config.NumberColumn("Preço (R$)", format="localized"), "receita": st.column_config.NumberColumn("Total (R$)", format="localized"), "atendente": "Atendente"})
    st.download_button("Baixar planilha", csv(x), "vendas.csv", "text/csv", icon=":material/download:")
