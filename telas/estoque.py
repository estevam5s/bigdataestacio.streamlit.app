import streamlit as st

from painel.contas import compras, reais
from painel.dados import csv, tabelas, troca
from painel.tela import aviso_exemplo

st.title("Estoque e compras")
aviso_exemplo()
dias = st.slider("Comprar para durar quantos dias?", 1, 30, 7)
e = compras(tabelas()["estoque"], dias)
c = st.columns(3)
c[0].metric("Abaixo do mínimo", f"{(e.situacao == 'Abaixo do mínimo').sum()} produtos", border=True)
c[1].metric("Lista de compras", f"{(e.comprar > 0).sum()} produtos", border=True)
c[2].metric("Valor da compra", reais(e.valor.sum()), border=True)
st.subheader("Lista de compras")
l = e[e.comprar > 0][["produto", "comprar", "unidade", "valor", "dura", "situacao"]]
if l.empty:
    st.success("O estoque dá conta desse prazo.")
else:
    st.dataframe(l.round({"dura": 1, "valor": 0}), hide_index=True, width="stretch", column_config={"produto": "Produto", "comprar": st.column_config.NumberColumn("Comprar", format="%.0f"), "unidade": "Unidade", "valor": st.column_config.NumberColumn("Valor (R$)", format="localized"), "dura": st.column_config.NumberColumn("Dura (dias)", format="localized"), "situacao": "Situação"})
    st.download_button("Baixar lista", csv(l), "compras.csv", "text/csv", icon=":material/download:")
st.subheader("Contagem")
st.caption("Clique na célula para corrigir. Dá para incluir e apagar linhas. As mudanças valem só para esta visita.")
novo = st.data_editor(tabelas()["estoque"], hide_index=True, num_rows="dynamic", width="stretch", key="ed-estoque", column_config={
    "produto": st.column_config.TextColumn("Produto", required=True), "unidade": st.column_config.TextColumn("Unidade", required=True, default="kg"),
    "quantidade": st.column_config.NumberColumn("Tem agora", min_value=0, required=True, default=0), "minimo": st.column_config.NumberColumn("Mínimo", min_value=0, required=True, default=0),
    "uso_por_dia": st.column_config.NumberColumn("Usa por dia", min_value=0, required=True, default=0), "custo": st.column_config.NumberColumn("Custo (R$)", min_value=0, required=True, default=0, format="localized")})
if st.button("Salvar contagem", type="primary"):
    if novo.isna().any().any():
        st.error("Preencha todas as colunas antes de salvar.")
    elif novo.produto.str.strip().str.lower().duplicated().any():
        st.error("Tem produto repetido na lista.")
    else:
        troca("estoque", novo.reset_index(drop=True))
        del st.session_state["ed-estoque"]
        st.rerun()
