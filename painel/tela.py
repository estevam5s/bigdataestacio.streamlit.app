"""Peças de tela usadas em várias páginas."""

from __future__ import annotations

from datetime import timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from painel.contas import recorte
from painel.dados import tabelas

AZUL, CLARO, OURO, VERDE, VERMELHO, TINTA = "#1f4397", "#a9bae2", "#d9a900", "#1b7a48", "#b3301f", "#111c36"
CORES = [AZUL, OURO, "#1b8a78", "#b8402f", "#7a55b5", "#6d7a93"]


def grafico(fig: go.Figure, altura: int = 340, moeda: bool = False, chave: str | None = None) -> None:
    fig.update_layout(height=altura, margin=dict(l=8, r=8, t=12, b=8), separators=",.", colorway=CORES, plot_bgcolor="#fff", paper_bgcolor="#fff",
                      font=dict(color=TINTA, size=13), legend=dict(orientation="h", y=1.12, x=0, title=None), hoverlabel=dict(bgcolor=TINTA, font_color="#fff"), dragmode=False)
    fig.update_xaxes(showgrid=False, title=None)
    fig.update_yaxes(gridcolor="#dde3ef", zerolinecolor="#8f9bb5", title=None)
    if moeda:
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False, "locale": "pt-BR"}, key=chave)


def meses_br(fig: go.Figure) -> go.Figure:
    return fig.update_xaxes(tickformat="%m/%y", hoverformat="%d/%m/%Y")


def aviso_exemplo() -> None:
    p = st.session_state.get("proprias", set())
    if len(p) == 0:
        st.caption("Restaurante de exemplo: os números são inventados. Para usar os seus, envie as planilhas em **Meus dados**.")
    elif len(p) < 6:
        st.warning(f"Suas planilhas: {', '.join(sorted(p))}. As outras tabelas ainda são o exemplo inventado, então contas que juntam as duas não valem.")


def periodo() -> tuple[dict[str, pd.DataFrame], dict[str, pd.DataFrame], str]:
    """Escolha de período na barra lateral. Devolve o recorte, o mesmo recorte um período antes e o texto."""
    t = tabelas()
    ini, fim = t["vendas"]["data"].min().date(), t["vendas"]["data"].max().date()
    opcoes = {"Últimos 30 dias": 30, "Últimos 90 dias": 90, "Últimos 12 meses": 365, "Tudo": None, "Escolher datas": 0}
    with st.sidebar:
        op = st.selectbox("Período", list(opcoes), key="periodo")
        n = opcoes[op]
        if n is None:
            de, ate = ini, fim
        elif n:
            de, ate = max(ini, fim - timedelta(days=n - 1)), fim
        else:
            x = st.date_input("De e até", (max(ini, fim - timedelta(days=29)), fim), min_value=ini, max_value=fim, format="DD/MM/YYYY")
            if len(x) != 2:
                st.info("Escolha também a data final.")
                st.stop()
            de, ate = x
    dias = (ate - de).days + 1
    a, b = de - timedelta(days=dias), de - timedelta(days=1)
    corta = lambda i, f: {k: recorte(t[k], i, f) for k in ("vendas", "clientes", "despesas")} | {"equipe": t["equipe"]}
    antes = corta(a, b) if a >= ini else corta(ini - timedelta(days=2), ini - timedelta(days=1))
    if t["vendas"].empty or recorte(t["vendas"], de, ate).empty:
        st.info("Nenhuma venda neste período.")
        st.stop()
    return corta(de, ate), antes, f"{de:%d/%m/%Y} a {ate:%d/%m/%Y}"
