import pandas as pd
import streamlit as st

st.title("Sobre")
a, b = st.columns([3, 2], gap="large")
with a:
    st.markdown("""
Este painel nasceu em 2023 como trabalho de Big Data da Estácio, com o **Bar e Restaurante Pedacinho do Céu**, no Pântano do Sul, em Florianópolis, como estudo de caso.

A primeira versão guardava tudo no Deta, um serviço que saiu do ar. Esta foi refeita do zero e não depende de banco nenhum.

##### O que é verdade e o que é exemplo
As vendas, os clientes, os custos e a equipe são **inventados** por um programa, com movimento parecido com o de um restaurante de praia: cheio no verão e no fim de semana, vazio na segunda. Nenhum número veio do caixa do Pedacinho do Céu.

##### Como as contas são feitas
- **Lucro bruto:** vendas menos o custo dos ingredientes.
- **Lucro líquido:** lucro bruto menos despesas e folha.
- **Cardápio:** cada item é comparado com a mediana da própria categoria.
- **Previsão:** média das últimas seis vezes que aquele dia da semana aconteceu, testada contra os últimos 56 dias.

##### Código
[github.com/sistemas-saas-restaurante](https://github.com/sistemas-saas-restaurante/bigdataestacio.streamlit.app), em Python, com Streamlit, pandas e Plotly.
""")
with b:
    st.markdown("**Praia do Pântano do Sul, 430**  \nPântano do Sul, Florianópolis")
    st.map(pd.DataFrame({"lat": [-27.7817], "lon": [-48.5092]}), zoom=13, color="#1f4397", size=60)
    st.caption("Posição aproximada.")
    st.link_button("Cardápio do restaurante", "https://cardapio.restpedacinhodoceu.com.br")
