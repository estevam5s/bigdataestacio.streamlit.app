import streamlit as st

from painel.contas import numero
from painel.dados import FORMATO, PlanilhaInvalida, csv, le_planilha, pacote, recomeca, tabelas, troca

NOMES = {"vendas": "Vendas", "clientes": "Clientes por dia", "despesas": "Despesas", "estoque": "Estoque", "equipe": "Equipe", "reservas": "Reservas"}
st.title("Meus dados")
st.markdown("Envie as suas planilhas e o painel inteiro passa a usar os seus números. Elas ficam na memória desta visita e somem quando você fecha a página. **O endereço é público: não envie CPF, telefone nem nome de cliente.**")
t = tabelas()
qual = st.selectbox("Qual tabela?", list(NOMES), format_func=NOMES.get)
a, b = st.columns(2, gap="large")
with a:
    st.subheader("1. Baixe o modelo")
    st.markdown("Colunas: " + ", ".join(f"`{c}`" for c in FORMATO[qual]) + ".")
    st.caption("Datas em 31/12/2026 ou 2026-12-31. Valores com vírgula ou ponto.")
    st.download_button("Baixar modelo", csv(t[qual].head(5)), f"modelo-{qual}.csv", "text/csv", icon=":material/download:")
with b:
    st.subheader("2. Envie a sua")
    arq = st.file_uploader("Arquivo CSV", type="csv", key=f"up-{qual}")
    if arq:
        try:
            d = le_planilha(arq.getvalue(), qual)
            st.success(f"{numero(len(d))} linhas lidas, sem erro.")
            st.dataframe(d.head(5), hide_index=True, width="stretch")
            if st.button("Usar esta planilha", type="primary"):
                troca(qual, d, propria=True)
                st.toast(f"{NOMES[qual]}: agora o painel usa a sua planilha.")
        except PlanilhaInvalida as e:
            st.error(str(e))
st.divider()
st.subheader("O que está em uso")
for k, n in NOMES.items():
    st.markdown(f"**{n}:** {numero(len(t[k]))} linhas, {'sua planilha' if k in st.session_state.proprias else 'exemplo inventado'}")
c, d = st.columns(2)
c.download_button("Baixar tudo em um arquivo", pacote(t), "painel-restaurante.zip", "application/zip", icon=":material/folder_zip:")
d.button("Voltar para o exemplo", on_click=recomeca, disabled=not st.session_state.proprias)
