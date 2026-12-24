"""Painel de um restaurante: vendas, lucro, cardápio, estoque, equipe, reservas e previsão de clientes."""

import streamlit as st

st.set_page_config(page_title="Painel do restaurante", page_icon="imagens/icone.png", layout="wide")
st.logo("imagens/icone.png", size="large")

# Sem isto o Streamlit esquece estes filtros quando a pessoa passa por uma tela que não os mostra.
for k, padrao in {"periodo": "Últimos 90 dias", "encargos": 35}.items():
    st.session_state[k] = st.session_state.get(k, padrao)

T, I = "telas/", ":material/"
paginas = {
    "Resultado": [
        st.Page(T + "geral.py", title="Visão geral", icon=I + "dashboard:", default=True),
        st.Page(T + "vendas.py", title="Vendas", icon=I + "receipt_long:"),
        st.Page(T + "lucro.py", title="Lucro", icon=I + "account_balance_wallet:"),
        st.Page(T + "previsao.py", title="Previsão de clientes", icon=I + "query_stats:"),
    ],
    "Operação": [
        st.Page(T + "cardapio.py", title="Cardápio", icon=I + "menu_book:"),
        st.Page(T + "estoque.py", title="Estoque e compras", icon=I + "inventory_2:"),
        st.Page(T + "equipe.py", title="Equipe", icon=I + "groups:"),
        st.Page(T + "reservas.py", title="Reservas", icon=I + "event_available:"),
    ],
    "Projeto": [
        st.Page(T + "meus_dados.py", title="Meus dados", icon=I + "upload_file:"),
        st.Page(T + "sobre.py", title="Sobre", icon=I + "info:"),
    ],
}
st.navigation(paginas).run()
