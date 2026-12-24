import plotly.graph_objects as go
import streamlit as st

from painel.contas import MESES, com_valores, lucro_por_mes, reais
from painel.dados import csv
from painel.tela import AZUL, CLARO, OURO, VERDE, VERMELHO, aviso_exemplo, grafico, periodo

st.title("Lucro")
aviso_exemplo()
t, _, texto = periodo()
with st.sidebar:
    enc = st.slider("Encargos sobre a folha", 0, 100, step=5, format="%d%%", key="encargos", help="Férias, 13º, FGTS e INSS. Pergunte ao contador qual é o seu.")
g = lucro_por_mes(t["vendas"], t["despesas"], t["equipe"], enc / 100)
s = g.sum()
st.markdown(f"**{texto}**")
c = st.columns(4)
pct = lambda x: f"{x / s.receita * 100:.0f}% das vendas"
for k, (n, x) in enumerate([("Vendas", s.receita), ("Custo dos pratos", s.gasto), ("Lucro bruto", s.bruto), ("Lucro líquido", s.liquido)]):
    c[k].metric(n, reais(x), pct(x) if k else None, delta_color="off", delta_arrow="off", border=True)

st.subheader("Para onde vai o dinheiro")
passos = [("Vendas", s.receita, "absolute"), ("Custo dos pratos", -s.gasto, "relative"), ("Folha", -s.folha, "relative")]
passos += [(k, -x, "relative") for k, x in t["despesas"].groupby("categoria").valor.sum().sort_values(ascending=False).items()] + [("Sobra", 0, "total")]
grafico(go.Figure(go.Waterfall(x=[p[0] for p in passos], y=[p[1] for p in passos], measure=[p[2] for p in passos], text=[reais(p[1] if p[2] != "total" else s.liquido) for p in passos], textposition="outside", cliponaxis=False, connector_line_color="#8f9bb5",
        decreasing_marker_color=VERMELHO, increasing_marker_color=AZUL, totals_marker_color=VERDE if s.liquido >= 0 else VERMELHO, hovertemplate="%{x}<br>%{text}<extra></extra>")), 400, moeda=True)

st.subheader("Mês a mês")
nome = [f"{MESES[m.month - 1]}/{str(m.year)[2:]}" for m in g.index]
f = go.Figure([go.Bar(x=nome, y=g.bruto, name="Lucro bruto", marker_color=CLARO, hovertemplate="bruto R$ %{y:,.0f}<extra></extra>"), go.Bar(x=nome, y=g.liquido, name="Lucro líquido", marker_color=AZUL, hovertemplate="líquido R$ %{y:,.0f}<extra></extra>")])
grafico(f.update_layout(barmode="group", hovermode="x").update_xaxes(type="category"), 340, moeda=True)
st.caption("Mês incompleto entra com a folha proporcional aos dias. Aluguel e impostos entram inteiros no mês em que foram pagos.")
tab = g.reset_index(drop=True)
tab = tab.round(0)
tab.insert(0, "mes", nome)
moeda = lambda n: st.column_config.NumberColumn(n, format="localized", step=1)
st.dataframe(tab, hide_index=True, height="content", width="stretch", column_config={"mes": "Mês", "receita": moeda("Vendas (R$)"), "gasto": moeda("Custo dos pratos"), "despesas": moeda("Despesas"), "folha": moeda("Folha"), "bruto": moeda("Lucro bruto"), "liquido": moeda("Lucro líquido")})
st.download_button("Baixar planilha", csv(tab), "lucro-por-mes.csv", "text/csv", icon=":material/download:")

st.subheader("Quanto precisa vender para empatar")
v = com_valores(t["vendas"])
margem = v.lucro.sum() / v.receita.sum()
fixo = (s.folha + s.despesas) / ((v["data"].max() - v["data"].min()).days + 1) * 30
if margem > 0:
    ab = v["data"].nunique() / ((v["data"].max() - v["data"].min()).days + 1) * 30
    st.markdown(f"De cada R$ 100 vendidos sobram **{reais(margem * 100, True)}** depois de pagar os ingredientes. Com cerca de {reais(fixo)} de folha e despesas em 30 dias, o restaurante empata vendendo **{reais(fixo / margem)}** no mês, ou **{reais(fixo / margem / ab)} por dia aberto**.")
