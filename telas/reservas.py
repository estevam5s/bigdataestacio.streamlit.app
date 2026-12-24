from datetime import date

import pandas as pd
import streamlit as st

from painel.contas import SEMANA
from painel.dados import tabelas, troca
from painel.tela import aviso_exemplo

st.title("Reservas")
aviso_exemplo()
r = tabelas()["reservas"]
lug = st.number_input("Lugares no salão", 1, 1000, 80, 5)
val = r[(r["data"] >= pd.Timestamp(date.today())) & (r.situacao != "Cancelada")]
c = st.columns(3)
c[0].metric("Reservas de hoje em diante", len(val), border=True)
c[1].metric("Pessoas", int(val.pessoas.sum()), border=True)
c[2].metric("Esperando resposta", int((val.situacao == "Aguardando").sum()), border=True)
with st.expander("Nova reserva", icon=":material/add:"):
    with st.form("nova", clear_on_submit=True, border=False):
        a, b = st.columns(2)
        nome = a.text_input("Nome", max_chars=60)
        pessoas = b.number_input("Pessoas", 1, 200, 2)
        dia = a.date_input("Dia", min_value=date.today(), format="DD/MM/YYYY")
        hora = b.selectbox("Hora", [f"{h}:{m}" for h in range(11, 23) for m in ("00", "30")], index=2)
        if st.form_submit_button("Reservar", type="primary"):
            mesmo = val[(val["data"] == pd.Timestamp(dia)) & (val.hora.str.split(":").str[0].astype(int).sub(int(hora.split(":")[0])).abs() <= 1)]
            if len(nome.strip()) < 2:
                st.error("Escreva o nome de quem reservou.")
            elif mesmo.pessoas.sum() + pessoas > lug:
                st.error(f"Não cabe: já há {int(mesmo.pessoas.sum())} pessoas por volta desse horário e o salão tem {lug} lugares.")
            else:
                linha = pd.DataFrame([{"data": pd.Timestamp(dia), "hora": hora, "nome": nome.strip(), "pessoas": int(pessoas), "situacao": "Confirmada"}])
                troca("reservas", pd.concat([r, linha]).astype({"data": "datetime64[ns]"}).sort_values(["data", "hora"], ignore_index=True))
                st.rerun()
if val.empty:
    st.info("Nenhuma reserva daqui para a frente.")
for d, g in val.groupby("data"):
    st.subheader(f"{SEMANA[d.day_of_week].capitalize()}, {d:%d/%m}")
    for i, x in g.iterrows():
        a, b, e = st.columns([5, 2, 2], vertical_alignment="center")
        a.markdown(f"**{x.hora}** {x.nome.replace('*', '').replace('[', '(')}, {x.pessoas} {'pessoa' if x.pessoas == 1 else 'pessoas'}" + ("  \n:orange[Aguardando resposta]" if x.situacao == "Aguardando" else ""))
        muda = lambda s, i=i: troca("reservas", r.assign(situacao=r.situacao.where(r.index != i, s)))
        if x.situacao == "Aguardando":
            b.button("Confirmar", key=f"ok-{i}", on_click=muda, args=("Confirmada",), width="stretch")
        e.button("Cancelar", key=f"no-{i}", on_click=muda, args=("Cancelada",), width="stretch", type="tertiary")
