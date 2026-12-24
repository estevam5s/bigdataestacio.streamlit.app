import plotly.graph_objects as go
import streamlit as st

from painel.contas import com_valores, reais
from painel.dados import tabelas, troca
from painel.tela import AZUL, aviso_exemplo, grafico, periodo

st.title("Equipe")
aviso_exemplo()
t, _, texto = periodo()
q = t["equipe"]
v = com_valores(t["vendas"])
hora = q.salario.sum() / (q.horas_semana.sum() * 52 / 12) if q.horas_semana.sum() else 0
c = st.columns(3)
c[0].metric("Pessoas", len(q), border=True)
c[1].metric("Folha do mês, sem encargos", reais(q.salario.sum()), border=True)
c[2].metric("Custo médio da hora", reais(hora, True), border=True)
a, b = st.columns(2, gap="large")
with a:
    st.subheader("Folha por setor")
    s = q.groupby("setor").salario.sum().sort_values()
    grafico(go.Figure(go.Bar(x=s, y=s.index, orientation="h", marker_color=AZUL, hovertemplate="%{y}: R$ %{x:,.0f}<extra></extra>")).update_xaxes(tickprefix="R$ ", tickformat=",.0f", nticks=5), 280)
with b:
    st.subheader("Vendas por atendente")
    s = v.groupby("atendente").agg(receita=("receita", "sum"), dias=("data", "nunique"))
    s = (s.receita / s.dias).sort_values()
    grafico(go.Figure(go.Bar(x=s, y=s.index, orientation="h", marker_color=AZUL, hovertemplate="%{y}: R$ %{x:,.0f} por dia<extra></extra>")).update_xaxes(tickprefix="R$ ", tickformat=",.0f", nticks=5), 280)
    st.caption(f"Média por dia trabalhado, de {texto}. Turno e setor do salão mudam muito esse número: não use sozinho para avaliar ninguém.")
st.subheader("Cadastro")
novo = st.data_editor(q, hide_index=True, num_rows="dynamic", width="stretch", key="ed-equipe", column_config={
    "nome": st.column_config.TextColumn("Nome", required=True), "setor": st.column_config.SelectboxColumn("Setor", options=sorted({"Salão", "Cozinha", "Bar", "Caixa", "Limpeza", *q.setor}), required=True),
    "salario": st.column_config.NumberColumn("Salário (R$)", min_value=0, required=True, format="localized"), "horas_semana": st.column_config.NumberColumn("Horas por semana", min_value=0, max_value=60, required=True)})
if st.button("Salvar cadastro", type="primary"):
    if novo.isna().any().any() or novo.empty:
        st.error("Preencha todas as colunas e deixe pelo menos uma pessoa.")
    else:
        troca("equipe", novo.reset_index(drop=True))
        del st.session_state["ed-equipe"]
        st.rerun()
