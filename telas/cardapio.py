import plotly.graph_objects as go
import streamlit as st

from painel.contas import classe_do_cardapio, com_valores, numero, reais
from painel.dados import csv
from painel.tela import AZUL, OURO, VERDE, VERMELHO, aviso_exemplo, grafico, periodo

st.title("Cardápio")
aviso_exemplo()
t, _, texto = periodo()
g = classe_do_cardapio(t["vendas"])
st.markdown(f"**{texto}.** Cada item é comparado com os outros da mesma categoria.")
TOM = {"Carro-chefe": VERDE, "Vende, mas rende pouco": OURO, "Rende, mas vende pouco": AZUL, "Repensar": VERMELHO}
COR = {"Carro-chefe": "green", "Vende, mas rende pouco": "orange", "Rende, mas vende pouco": "blue", "Repensar": "red"}
FAZER = {"Carro-chefe": "Mantenha a receita e o lugar de destaque.", "Vende, mas rende pouco": "Revise o custo, a porção ou o preço.", "Rende, mas vende pouco": "Mude de lugar no cardápio e peça para o salão oferecer.", "Repensar": "Veja se compensa manter do jeito que está."}
cat = st.pills("Categoria", sorted(g.categoria.unique()), default=sorted(g.categoria.unique())[0], key="cat")
x = g[g.categoria == cat] if cat else g
f = go.Figure([go.Scatter(x=y.quantidade, y=y.margem, mode="markers+text", text=y["item"], textposition="top center", name=k, marker=dict(size=15, color=TOM[k]), cliponaxis=False, hovertemplate="%{text}<br>%{x} vendidos<br>R$ %{y:,.2f} de sobra em cada<extra></extra>") for k, y in x.groupby("classe")])
f.update_xaxes(title="Quantidade vendida", rangemode="tozero", showgrid=True, gridcolor="#eef1f7").update_yaxes(rangemode="tozero")
f.update_layout(showlegend=False)
grafico(f, 430)
st.caption("Para cima: sobra mais em cada venda. Para a direita: vende mais.")
for k in TOM:
    y = x[x.classe == k]
    if len(y):
        st.markdown(f":{COR[k]}[**{k}:**] {', '.join(y['item'])}. {FAZER[k]}")

st.subheader("Todos os itens")
st.dataframe(g[["item", "categoria", "quantidade", "receita", "margem", "margem_pct", "lucro", "classe"]].round({"receita": 0, "lucro": 0, "margem": 2}), hide_index=True, width="stretch", column_config={"item": "Item", "categoria": "Categoria", "quantidade": st.column_config.NumberColumn("Vendidos", format="localized"), "receita": st.column_config.NumberColumn("Vendas (R$)", format="localized"), "margem": st.column_config.NumberColumn("Sobra em cada (R$)", format="localized"), "margem_pct": st.column_config.NumberColumn("Margem", format="%.0f%%"), "lucro": st.column_config.NumberColumn("Lucro bruto (R$)", format="localized"), "classe": "Situação"})
st.download_button("Baixar planilha", csv(g), "cardapio.csv", "text/csv", icon=":material/download:")

st.subheader("E se eu mudar o preço?")
a, b, c = st.columns(3)
it = a.selectbox("Item", g["item"].sort_values())
ult = com_valores(t["vendas"][t["vendas"]["item"] == it]).sort_values("data")
preco, custo, q = float(ult.preco.iloc[-1]), float(ult.custo.iloc[-1]), int(ult.quantidade.sum())
novo = b.number_input("Preço novo", 0.0, 10000.0, preco, 1.0, format="%.2f", key=f"novo-{it}")
perde = c.slider("Quanto a venda muda", -50, 50, 0, 1, format="%d%%", help="Se você acha que vai vender 10% a menos com o preço novo, coloque -10.")
antes, depois = (preco - custo) * q, (novo - custo) * q * (1 + perde / 100)
st.markdown(f"Com {numero(q)} vendidos no período, o lucro bruto do item iria de **{reais(antes)}** para **{reais(depois)}** ({'+' if depois >= antes else ''}{reais(depois - antes)}).")
if novo > custo:
    st.caption(f"O lucro só cai se a venda diminuir mais de {max(0.0, 1 - (preco - custo) / (novo - custo)) * 100:.0f}%." if novo > preco else "Preço menor só compensa se a venda subir.")
else:
    st.error("Nesse preço o prato sai por menos do que custa.")
